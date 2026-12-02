"""Data + charts + Torreón simulation for team 37413's report. venv python, repo root. arg: scratchpad."""
import json, os, sys, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = sys.argv[1]; OUT = os.path.join(S, "t37413"); os.makedirs(OUT, exist_ok=True)
T = 37413
mx = json.load(open(f"{S}/mx-export.json")); rb = json.load(open(f"{S}/mxw/robots.json")); mxw = json.load(open(f"{S}/mxw/mxw.json"))
sos = json.load(open(f"{S}/sos.json")); an = json.load(open(f"{S}/report/analysis.json")); su = json.load(open(f"{S}/season-update.json"))
WREF, MXR = rb["WREF"], rb["MXR"]
me = next(r for r in MXR if r["team"] == T)
res = {"me": me}
def top_pct(arr, v): arr = np.array(arr); return 100 * float(np.mean(arr > v))
res["mxRank"] = {k: 1 + sum(1 for r in MXR if r[k] > me[k]) for k in ("np", "tips", "atips", "auto", "leave", "parkA", "parkE", "full13", "lpPts")}
res["nMX"] = len(MXR)
res["worldTop"] = {k: top_pct([r[k] for r in WREF], me[k]) for k in ("np", "tips", "atips", "auto", "lpPts", "full13")}
def bench(rs): return {k: float(np.mean([r[k] for r in rs])) for k in ("np", "tips", "atips", "auto", "leave", "parkA", "parkE", "full13", "lpPts")}
mxs = sorted(MXR, key=lambda r: -r["np"]); ws = sorted(WREF, key=lambda r: -r["np"])
res["bench"] = {"37413": {k: me[k] for k in ("np", "tips", "atips", "auto", "leave", "parkA", "parkE", "full13", "lpPts")},
                "México · mediana": bench(mxs[int(.4 * len(mxs)): int(.6 * len(mxs)) + 1]), "México · top 10": bench(mxs[:10]), "México · top 4": bench(mxs[:4]),
                "Mundo · mediana": bench(ws[int(.4 * len(ws)): int(.6 * len(ws))]), "Mundo · top 25 %": bench(ws[: len(ws) // 4])}
res["sos"] = sos["teams"][str(T)]

# ── Torreón roster + strength model (same calibration as the 30311 master report)
roster = [l.split("\t") for l in open(f"{S}/mxcoq-roster.tsv").read().strip().split("\n")]
teams = [int(x[0]) for x in roster]; names = {int(x[0]): x[1].strip() for x in roster}
hist = json.load(open("lib/data/starting-history-2026.json"))["z"]
known = {r["team"]: r for r in mx["robots"]}
pr = an["prior"]; b0, b1, rsd, rook, t0, t1 = pr["b0"], pr["b1"], pr["resid_sd"], pr["rookie_mu"], pr["tips_int"], pr["tips_slope"]
def model(t):
    if t in known:
        k = known[t]; return dict(np=k["npOpr"], tips=k["tipsOpr"], sd=6.0, lp=(k["leave"], k["parkA"], k["parkE"]), src=k["ev"], z=hist.get(str(t)))
    z = hist.get(str(t)); mu = b0 + b1 * z if z is not None else rook
    return dict(np=mu, tips=max(0.05, t0 + t1 * mu), sd=rsd, lp=None, src="historial" if z is not None else "novato", z=z)
base = {t: model(t) for t in teams}
res["torreon"] = sorted([dict(team=t, name=names[t], np=base[t]["np"], tips=base[t]["tips"], src=base[t]["src"], z=base[t]["z"],
                              lp=base[t]["lp"]) for t in teams], key=lambda x: -x["np"])
profiles = [(r["leave"], r["parkA"], r["parkE"]) for r in mx["robots"]]
foul_emp = np.array([r[c]["fouls"] for r in mx["rows"] for c in ("Red", "Blue")])
SIG_OTHER = an["sim_noise"]["sd_other"]
k = known[T]
SCEN = {
    "A · Como en San Pedro": dict(np=k["npOpr"], tips=k["tipsOpr"], lp=(k["leave"], k["parkA"], k["parkE"])),
    "B · LEAVE + PARK en todos los partidos": dict(np=k["npOpr"] + 1.5, tips=k["tipsOpr"], lp=(0.97, 0.97, 0.98)),
    "C · B + 0.5 TIPS más por partido": dict(np=k["npOpr"] + 1.5 + 10, tips=k["tipsOpr"] + 0.5, lp=(0.97, 0.97, 0.98)),
    "D · B + 1 TIP más por partido": dict(np=k["npOpr"] + 1.5 + 20, tips=k["tipsOpr"] + 1.0, lp=(0.97, 0.97, 0.98)),
}
rng = np.random.default_rng(37413); N = 6000; ROUNDS = 6
def simulate(sc):
    ranks, rss, sw_all = [], [], []
    for _ in range(N):
        st = {}
        for t in teams:
            m = base[t]
            if t == T: st[t] = dict(np=sc["np"], tips=sc["tips"], lp=sc["lp"]); continue
            npv = m["np"] + rng.normal(0, m["sd"] if m["src"] in ("historial", "novato") else 4)
            st[t] = dict(np=npv, tips=max(0.05, m["tips"] + (npv - m["np"]) * t1), lp=m["lp"] or profiles[rng.integers(len(profiles))])
        rp = dict.fromkeys(teams, 0.0); nps = dict.fromkeys(teams, 0.0); cnt = dict.fromkeys(teams, 0); sw = []
        for _r in range(ROUNDS):
            order = list(rng.permutation(teams))
            while len(order) % 4: order.append(int(rng.choice([t for t in teams if t not in order[-3:]])))
            for i in range(0, len(order), 4):
                al = [order[i:i + 2], order[i + 2:i + 4]]; out = []
                for a in al:
                    lam = max(0.05, sum(st[t]["tips"] for t in a)); tips = rng.poisson(lam)
                    npv = max(0, 20 * tips + sum(st[t]["np"] for t in a) - 20 * lam + rng.normal(0, SIG_OTHER))
                    lp = sum(3 * (rng.random() < st[t]["lp"][0]) + 5 * (rng.random() < st[t]["lp"][1]) + 5 * (rng.random() < st[t]["lp"][2]) for t in a)
                    out.append(dict(np=npv, tips=tips, swarm=lp >= 16, fouls=foul_emp[rng.integers(len(foul_emp))]))
                for j_, a in enumerate(al):
                    a_, b_ = out[j_], out[1 - j_]; f1, f2 = a_["np"] + b_["fouls"], b_["np"] + a_["fouls"]
                    r = (3 if f1 > f2 else 1 if f1 == f2 else 0) + a_["swarm"] + (a_["tips"] >= 4) + (a_["tips"] >= 7)
                    seen = set()
                    for t in a:
                        if t in seen or cnt[t] >= ROUNDS: continue
                        seen.add(t); rp[t] += r; nps[t] += a_["np"]; cnt[t] += 1
                        if t == T: sw.append(a_["swarm"])
        rs = {t: rp[t] / max(cnt[t], 1) for t in teams}
        order = sorted(teams, key=lambda t: (-rs[t], -nps[t] / max(cnt[t], 1)))
        ranks.append(order.index(T) + 1); rss.append(rs[T]); sw_all.append(np.mean(sw) if sw else 0)
    r = np.array(ranks)
    return dict(p50=int(np.median(r)), top1=100 * float(np.mean(r == 1)), top4=100 * float(np.mean(r <= 4)), top8=100 * float(np.mean(r <= 8)),
                rs=float(np.mean(rss)), swarm=100 * float(np.mean(sw_all)), hist=np.bincount(r, minlength=len(teams) + 1)[1:].tolist())
res["sim"] = {kk: simulate(v) for kk, v in SCEN.items()}

# ── charts
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e5e5e5", "grid.linewidth": 0.6, "axes.edgecolor": "#888", "axes.titlesize": 10, "axes.titleweight": "bold"})
TEAL, GREY, INK, LG, DK = "#0f7b8a", "#9a9a9a", "#222", "#d0d0d0", "#4a4a4a"
q = [x for x in res["sos"]["matches"]]
fig, ax = plt.subplots(figsize=(7, 2.5)); xx = np.arange(len(q))
ax.bar(xx - .2, [x["np"] for x in q], .4, color=TEAL, label="Alianza de 37413"); ax.bar(xx + .2, [x["onp"] for x in q], .4, color=GREY, label="Rival")
for i, x in enumerate(q): ax.text(i, max(x["np"], x["onp"]) + 3, f"{x['res']} · {x['rp']} RP", ha="center", fontsize=7.5)
ax.set_xticks(xx, [f"Q{x['m']}" for x in q]); ax.set_ylabel("Puntaje sin fouls"); ax.set_ylim(0, 125); ax.legend(frameon=False, fontsize=8, loc="upper left")
ax.set_title("37413 en San Pedro: puntaje por partido"); fig.tight_layout(); fig.savefig(f"{OUT}/t1_matches.png", dpi=200); plt.close(fig)

B = res["bench"]; names_b = ["37413", "México · mediana", "México · top 10", "México · top 4", "Mundo · top 25 %"]
cols = [TEAL, LG, GREY, DK, "#7a7a7a"]
fig, axs = plt.subplots(1, 4, figsize=(7.6, 2.6))
for ax, (kk, t) in zip(axs, (("np", "npOPR"), ("tips", "TIPS por partido"), ("atips", "TIPS en AUTO"), ("lpPts", "Pts LEAVE + PARK"))):
    v = [B[n][kk] for n in names_b]; ax.bar(range(5), v, color=cols)
    for i, vi in enumerate(v): ax.text(i, vi * 1.02, f"{vi:.1f}" if vi < 10 else f"{vi:.0f}", ha="center", fontsize=6.5)
    ax.set_xticks(range(5), ["37413", "MX\nmed.", "MX\ntop 10", "MX\ntop 4", "Mundo\ntop 25 %"], fontsize=6); ax.set_title(t, fontsize=9)
fig.suptitle("37413 contra los referentes (por robot)", fontsize=9); fig.tight_layout(); fig.savefig(f"{OUT}/t2_bench.png", dpi=200); plt.close(fig)

TT = mxw["TABLE"]; G = mxw["groups"]
fig, ax = plt.subplots(figsize=(7, 2.5)); labs = ["LEAVE", "PARK en AUTO", "PARK final", "Los 3 en el\nmismo partido"]
vals = {"37413": [me["leave"], me["parkA"], me["parkE"], me["full13"]],
        "Promedio México": [TT[G[0]]["% robots con LEAVE"] / 100, TT[G[0]]["% robots con PARK en AUTO"] / 100, TT[G[0]]["% robots con PARK final"] / 100, TT[G[0]]["% robots con los 3 (13 pts)"] / 100],
        "Promedio mundo": [TT[G[1]]["% robots con LEAVE"] / 100, TT[G[1]]["% robots con PARK en AUTO"] / 100, TT[G[1]]["% robots con PARK final"] / 100, TT[G[1]]["% robots con los 3 (13 pts)"] / 100]}
for i, (n, c) in enumerate(zip(vals, (TEAL, LG, GREY))):
    ax.bar(np.arange(4) + (i - 1) * .27, [100 * v for v in vals[n]], .27, color=c, label=n)
    for j, v in enumerate(vals[n]): ax.text(j + (i - 1) * .27, 100 * v + 1.5, f"{100*v:.0f}", ha="center", fontsize=7)
ax.set_xticks(range(4), labs); ax.set_ylim(0, 112); ax.set_ylabel("% de partidos"); ax.legend(frameon=False, fontsize=7.5, ncol=3, loc="upper right")
ax.set_title("Fiabilidad de LEAVE y PARK: 37413 está muy por encima"); fig.tight_layout(); fig.savefig(f"{OUT}/t3_rel.png", dpi=200); plt.close(fig)

tor = res["torreon"]; fig, ax = plt.subplots(figsize=(7, 3.4)); y = np.arange(len(tor))[::-1]
ax.barh(y, [t_["np"] for t_ in tor], color=[TEAL if t_["team"] == T else (INK if t_["src"] in ("MXMOQ", "MXTLQ") else GREY) for t_ in tor],
        xerr=[6 if t_["src"] in ("MXMOQ", "MXTLQ") else rsd for t_ in tor], error_kw=dict(ecolor="#bbb", lw=0.8))
ax.set_yticks(y, [f"{t_['team']} {t_['name'][:22]}" for t_ in tor], fontsize=7); ax.set_xlabel("npOPR estimado (puntos por partido que aporta el robot)")
ax.set_title("Torreón: fuerza estimada por equipo", pad=16)
ax.text(0.5, 1.01, "negro = jugó en México esta temporada · turquesa = 37413 · gris = estimado por historial (barra = ±1 error típico)", transform=ax.transAxes, ha="center", va="bottom", fontsize=6.5, color="#666")
fig.tight_layout(); fig.savefig(f"{OUT}/t4_torreon.png", dpi=200); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 2.7)); cs = [GREY, "#7fc4cc", TEAL, "#0a5560"]
for (kk, v), c in zip(res["sim"].items(), cs):
    h = np.array(v["hist"]) / N * 100; ax.plot(range(1, len(teams) + 1), h, "o-", ms=3, color=c, label=f"{kk}  (top 4: {v['top4']:.0f} %)")
ax.axvspan(0.5, 4.5, color=TEAL, alpha=0.07); ax.set_xticks(range(1, len(teams) + 1)); ax.set_xlabel(f"Lugar final en qualys de Torreón ({len(teams)} equipos inscritos)")
ax.set_ylabel("% de simulaciones"); ax.legend(frameon=False, fontsize=7); ax.set_title("Simulación de Torreón: lugar esperado de 37413 por escenario")
fig.tight_layout(); fig.savefig(f"{OUT}/t5_sim.png", dpi=200); plt.close(fig)

# P(SWARM) by own contribution, teal version
robot_lp = np.array([3 * l + 5 * pa + 5 * pe for r in mx["rows"] for c in ("Red", "Blue") for l, pa, pe in r[c]["lp"]])
bring = [0, 3, 5, 8, 10, 13]; ps = {b: 100 * float(np.mean(robot_lp + b >= 16)) for b in bring}; res["pswarm"] = ps
fig, ax = plt.subplots(figsize=(6.4, 2.4)); lbl = {0: "nada", 3: "solo L", 5: "un PARK", 8: "L + PE", 10: "PA + PE", 13: "L + PA + PE"}
ax.bar([f"{b}\n{lbl[b]}" for b in bring], [ps[b] for b in bring], color=[TEAL if b == 13 else GREY for b in bring])
for i, b in enumerate(bring): ax.text(i, ps[b] + 2, f"{ps[b]:.0f}%", ha="center", fontsize=8)
ax.set_ylim(0, 105); ax.set_ylabel("P(SWARM)"); ax.set_xlabel("Puntos de LEAVE + PARK de TU robot (aliado = robot mexicano típico)")
ax.set_title("Con 13 puntos propios el SWARM casi no depende del aliado"); fig.tight_layout(); fig.savefig(f"{OUT}/t6_pswarm.png", dpi=200); plt.close(fig)

json.dump(res, open(f"{OUT}/t.json", "w"), indent=1, default=float)
print("mxRank", res["mxRank"], "of", res["nMX"]); print("worldTop", {a: round(b) for a, b in res["worldTop"].items()})
for n, b_ in res["bench"].items(): print(f"{n:20s}", {a: round(v, 2) for a, v in b_.items()})
for n, v in res["sim"].items(): print(n, {a: (round(b_, 1) if isinstance(b_, float) else b_) for a, b_ in v.items() if a != "hist"})
print([(t_["team"], round(t_["np"], 1), t_["src"]) for t_ in tor]); print("pswarm", ps)
