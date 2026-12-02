"""Charts + Monte Carlo of MXGUQ quals for the master report. Run with the venv python from the repo root."""
import json, glob, os, sys, random
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = sys.argv[1]
OUT = os.path.join(S, "report"); os.makedirs(OUT, exist_ok=True)
su = json.load(open(f"{S}/season-update.json"))
mx = json.load(open(f"{S}/mx-export.json"))
res = {}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e5e5e5", "grid.linewidth": 0.6, "axes.edgecolor": "#888", "axes.titlesize": 10, "axes.titleweight": "bold"})
GOLD, INK, BLUE, RED, GREY = "#B8860B", "#222222", "#2b6cb0", "#c53030", "#9a9a9a"

# ── 1. Global: win% by TIP difference + weekly trend (from the pull)
diff_w = {}; auto_rows = []
for f in glob.glob("data/season-pull/2026/*.json"):
    if os.path.basename(f).startswith("_"): continue
    j = json.load(open(f))
    sc = {(s["matchLevel"], s["matchNumber"]): s for s in j["scores"] if s["matchLevel"] == "QUALIFICATION"}
    for m in j["matches"]:
        if m["tournamentLevel"] != "QUALIFICATION" or not m.get("postResultTime"): continue
        if (m.get("actualStartTime") or "") < "2026-11-15": continue
        s = sc.get(("QUALIFICATION", m["matchNumber"]))
        if not s: continue
        a = {x["alliance"]: x for x in s["alliances"]}
        if "Red" not in a or "Blue" not in a: continue
        for c, o in (("Red", "Blue"), ("Blue", "Red")):
            fin, ofin = (m["scoreRedFinal"], m["scoreBlueFinal"]) if c == "Red" else (m["scoreBlueFinal"], m["scoreRedFinal"])
            d = (a[c]["autoHiveTips"] + a[c]["teleopHiveTips"]) - (a[o]["autoHiveTips"] + a[o]["teleopHiveTips"])
            d = max(-4, min(4, d)); w = 1 if fin > ofin else 0.5 if fin == ofin else 0
            diff_w.setdefault(d, []).append(w)
ds = sorted(diff_w)
res["tipDiff"] = {d: (round(100 * np.mean(diff_w[d]), 1), len(diff_w[d])) for d in ds}
fig, ax = plt.subplots(figsize=(6.2, 2.6))
ax.bar([str(d) if d not in (-4, 4) else ("≤−4" if d < 0 else "≥+4") for d in ds], [100 * np.mean(diff_w[d]) for d in ds], color=[GOLD if d > 0 else GREY if d == 0 else "#d6d6d6" for d in ds])
for i, d in enumerate(ds): ax.text(i, 100 * np.mean(diff_w[d]) + 2, f"{100*np.mean(diff_w[d]):.0f}%", ha="center", fontsize=8)
ax.set_ylim(0, 112); ax.set_ylabel("% de victorias"); ax.set_xlabel("TIPS propios − TIPS del rival (qualys desde el 15-nov)")
ax.set_title("Un TIP de diferencia decide el partido")
fig.tight_layout(); fig.savefig(f"{OUT}/c1_tipdiff.png", dpi=200); plt.close(fig)

wk = [w for w in su["weekly"] if 43 <= w["week"] <= 48]
lab = [f"S{w['week']-37}" for w in wk]
fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.6))
ax[0].plot(lab, [w["np50"] for w in wk], "o-", color=INK, label="mediana")
ax[0].plot(lab, [w["np90"] for w in wk], "o--", color=GOLD, label="p90")
ax[0].set_title("Puntaje sin fouls por alianza"); ax[0].legend(frameon=False, fontsize=8)
ax[1].plot(lab, [w["tips"] for w in wk], "o-", color=INK, label="TIPS por alianza")
ax2 = ax[1].twinx(); ax2.spines["top"].set_visible(False)
ax2.plot(lab, [w["autoTip"] for w in wk], "s--", color=GOLD, label="% TIP en auto")
ax2.plot(lab, [w["p1"] for w in wk], "^:", color=BLUE, label="% POLLINATOR 1")
ax[1].set_title("TIPS y RP de TIPS"); ax[1].set_ylabel("TIPS"); ax2.set_ylabel("%"); ax2.grid(False)
h1, l1 = ax[1].get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels(); ax[1].legend(h1 + h2, l1 + l2, frameon=False, fontsize=7, loc="upper left")
fig.suptitle("Evolución semanal de la temporada (qualys, semanas de competencia S6–S11)", fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/c2_trend.png", dpi=200); plt.close(fig)

# ── 2. Mexico vs world
m1, m2, w = su["mexico"]["MXMOQ"], su["mexico"]["MXTLQ"], su["sameWeekWorld"]
keys = [("leave", "LEAVE por robot"), ("parkE", "PARK final por robot"), ("swarm", "SWARM"), ("autoTip", "TIP en auto"), ("p1", "POLLINATOR 1")]
x = np.arange(len(keys)); bw = 0.27
fig, ax = plt.subplots(figsize=(7, 2.7))
for i, (src, name, col) in enumerate(((m1, "MXMOQ", GOLD), (m2, "MXTLQ", "#e0b85a"), (w, "Mundo (mismo fin de semana)", GREY))):
    v = [src[k] for k, _ in keys]; ax.bar(x + (i - 1) * bw, v, bw, label=name, color=col)
    for xi, vi in zip(x + (i - 1) * bw, v): ax.text(xi, vi + 1.5, f"{vi:.0f}", ha="center", fontsize=7)
ax.set_xticks(x, [k[1] for k in keys]); ax.set_ylabel("%"); ax.set_ylim(0, 100); ax.legend(frameon=False, fontsize=8, ncol=3, loc="upper right")
ax.set_title("México contra el mundo: el LEAVE es el hueco")
fig.tight_layout(); fig.savefig(f"{OUT}/c3_mx_world.png", dpi=200); plt.close(fig)

# ── 3. P(SWARM) vs what we bring, using MX robot LP distribution
robot_lp = []
for r in mx["rows"]:
    for c in ("Red", "Blue"):
        for l, pa, pe in r[c]["lp"]: robot_lp.append(3 * l + 5 * pa + 5 * pe)
robot_lp = np.array(robot_lp)
bring = [0, 3, 5, 8, 10, 13]
pswarm = {b: round(100 * float(np.mean(robot_lp + b >= 16)), 1) for b in bring}
res["pswarm"] = pswarm
fig, ax = plt.subplots(figsize=(6.2, 2.5))
lbl = {0: "nada", 3: "solo L", 5: "un PARK", 8: "L + PE", 10: "PA + PE", 13: "L + PA + PE"}
ax.bar([f"{b}\n{lbl[b]}" for b in bring], [pswarm[b] for b in bring], color=[GOLD if b == 13 else GREY for b in bring])
for i, b in enumerate(bring): ax.text(i, pswarm[b] + 2, f"{pswarm[b]:.0f}%", ha="center", fontsize=8)
ax.set_ylim(0, 105); ax.set_ylabel("P(SWARM)"); ax.set_xlabel("Puntos de LEAVE + PARK que aporta NUESTRO robot (aliado = robot mexicano típico)")
ax.set_title("Con 13 puntos propios el SWARM casi no depende del aliado")
fig.tight_layout(); fig.savefig(f"{OUT}/c4_pswarm.png", dpi=200); plt.close(fig)

# ── 4. MXGUQ strength model + Monte Carlo
rob = mx["robots"]
known = {r["team"]: r for r in rob if r["ev"] in ("MXMOQ", "MXTLQ")}
zr = [r for r in rob if r["z"] is not None]
Z = np.array([r["z"] for r in zr]); Y = np.array([r["npOpr"] for r in zr])
b1, b0 = np.polyfit(Z, Y, 1); resid_sd = float(np.std(Y - (b0 + b1 * Z)))
rook = [r["npOpr"] for r in rob if r["z"] is None]; rook_mu = float(np.mean(rook)) if rook else b0
NP = np.array([r["npOpr"] for r in rob]); TP = np.array([r["tipsOpr"] for r in rob])
t1, t0 = np.polyfit(NP, TP, 1)
res["prior"] = {"b0": b0, "b1": b1, "resid_sd": resid_sd, "rookie_mu": rook_mu, "n_z": len(zr), "tips_slope": t1, "tips_int": t0}
# score noise: resid of alliance np vs sum npOPR, minus Poisson tips part
oprs = {(r["ev"], r["team"]): r for r in rob}
resid, lam = [], []
for r in mx["rows"]:
    for c in ("Red", "Blue"):
        a = r[c]; pred = sum(oprs[(r["ev"], t)]["npOpr"] for t in a["teams"]); resid.append(a["np"] - pred)
        lam.append(max(0.05, sum(oprs[(r["ev"], t)]["tipsOpr"] for t in a["teams"])))
sig_other = float(np.sqrt(max(np.var(resid) - 400 * np.mean(lam), 50)))
foul_emp = np.array([r[c]["fouls"] for r in mx["rows"] for c in ("Red", "Blue")])
res["sim_noise"] = {"sd_resid_total": float(np.std(resid)), "sd_other": sig_other, "foul_mean": float(foul_emp.mean())}
profiles = [(r["leave"], r["parkA"], r["parkE"]) for r in rob]

roster = [l.split("\t") for l in open(f"{S}/mxguq-roster.tsv").read().strip().split("\n")]
teams = [int(t[0]) for t in roster]; names = {int(t[0]): t[1] for t in roster}
hz = {x["team"]: x["historyZ"] for x in su["mxguq"]}
US = 30311
def team_model(t):
    if t in known:
        k = known[t]; return dict(np=k["npOpr"], tips=k["tipsOpr"], sd=6.0, lp=(k["leave"], k["parkA"], k["parkE"]), src=k["ev"])
    z = hz.get(t)
    mu = b0 + b1 * z if z is not None else rook_mu
    return dict(np=mu, tips=max(0.05, t0 + t1 * mu), sd=resid_sd, lp=None, src="historial" if z is not None else "novato")
base = {t: team_model(t) for t in teams}
res["strength"] = sorted([(t, names[t], round(base[t]["np"], 1), round(base[t]["tips"], 2), base[t]["src"]) for t in teams], key=lambda x: -x[2])

k_us = known[US]
SCEN = {
    "A · Como en MXMOQ": dict(np=k_us["npOpr"], tips=k_us["tipsOpr"], lp=(k_us["leave"], k_us["parkA"], k_us["parkE"]), majors=0.5, minors=0.33),
    "B · LEAVE+PARK fiables, sin fouls mayores": dict(np=k_us["npOpr"] + 3.1, tips=k_us["tipsOpr"], lp=(0.95, 0.9, 0.95), majors=0.08, minors=0.2),
    "C · B + 1.5 TIPS/partido": dict(np=k_us["npOpr"] + 3.1 + 10, tips=1.5, lp=(0.95, 0.9, 0.95), majors=0.08, minors=0.2),
    "D · B + 2 TIPS/partido": dict(np=k_us["npOpr"] + 3.1 + 20, tips=2.0, lp=(0.95, 0.9, 0.95), majors=0.08, minors=0.2),
}
rng = np.random.default_rng(311)
N = 6000; ROUNDS = 6
def simulate(sc):
    ranks, rss, swarm_rate = [], [], []
    for _ in range(N):
        st = {}
        for t in teams:
            m = base[t]
            if t == US:
                st[t] = dict(np=sc["np"], tips=sc["tips"], lp=sc["lp"], majors=sc["majors"], minors=sc["minors"])
            else:
                npv = m["np"] + rng.normal(0, m["sd"]) if m["src"] in ("historial", "novato") else m["np"] + rng.normal(0, 4)
                st[t] = dict(np=npv, tips=max(0.05, m["tips"] + (npv - m["np"]) * t1), lp=m["lp"] or profiles[rng.integers(len(profiles))], majors=None, minors=None)
        rp = {t: 0.0 for t in teams}; npsum = {t: 0.0 for t in teams}; cnt = {t: 0 for t in teams}; sw = []
        for _r in range(ROUNDS):
            order = list(rng.permutation(teams))
            while len(order) % 4: order.append(int(rng.choice([t for t in teams if t not in order[-3:]])))  # surrogates
            for i in range(0, len(order), 4):
                al = [order[i:i + 2], order[i + 2:i + 4]]
                out = []
                for a in al:
                    lam = max(0.05, sum(st[t]["tips"] for t in a)); tips = rng.poisson(lam)
                    other = sum(st[t]["np"] for t in a) - 20 * lam + rng.normal(0, sig_other)
                    npv = max(0, 20 * tips + other)
                    lp = sum(3 * (rng.random() < st[t]["lp"][0]) + 5 * (rng.random() < st[t]["lp"][1]) + 5 * (rng.random() < st[t]["lp"][2]) for t in a)
                    if US in a:
                        sc_ = st[US]; partner = foul_emp[rng.integers(len(foul_emp))] / 2
                        fouls = 20 * rng.poisson(sc_["majors"]) + 5 * rng.poisson(sc_["minors"]) + partner
                    else:
                        fouls = foul_emp[rng.integers(len(foul_emp))]
                    out.append(dict(np=npv, tips=tips, swarm=lp >= 16, fouls=fouls))
                for k, a in enumerate(al):
                    me, op = out[k], out[1 - k]
                    f1, f2 = me["np"] + op["fouls"], op["np"] + me["fouls"]
                    r = (3 if f1 > f2 else 1 if f1 == f2 else 0) + me["swarm"] + (me["tips"] >= 4) + (me["tips"] >= 7)
                    seen = set()
                    for t in a:
                        if t in seen or cnt[t] >= ROUNDS: continue  # surrogate appearance doesn't count
                        seen.add(t); rp[t] += r; npsum[t] += me["np"]; cnt[t] += 1
                        if t == US: sw.append(me["swarm"])
        rs = {t: rp[t] / max(cnt[t], 1) for t in teams}
        order = sorted(teams, key=lambda t: (-rs[t], -npsum[t] / max(cnt[t], 1)))
        ranks.append(order.index(US) + 1); rss.append(rs[US]); swarm_rate.append(np.mean(sw) if sw else 0)
    r = np.array(ranks)
    return dict(meanRank=round(float(r.mean()), 1), p50Rank=int(np.median(r)), top1=round(100 * float(np.mean(r == 1)), 1), top4=round(100 * float(np.mean(r <= 4)), 1),
                top8=round(100 * float(np.mean(r <= 8)), 1), rs=round(float(np.mean(rss)), 2), swarm=round(100 * float(np.mean(swarm_rate)), 1), hist=np.bincount(r, minlength=24)[1:].tolist())
res["sim"] = {k: simulate(v) for k, v in SCEN.items()}

fig, ax = plt.subplots(figsize=(7, 2.8))
cols = [GREY, "#e0b85a", GOLD, "#8a6408"]
for (k, v), c in zip(res["sim"].items(), cols):
    h = np.array(v["hist"]) / N * 100
    ax.plot(range(1, 24), h, "o-", ms=3, color=c, label=f"{k}  (top 4: {v['top4']:.0f} %)")
ax.axvspan(0.5, 4.5, color=GOLD, alpha=0.08)
ax.set_xlabel("Lugar final en qualys de MXGUQ (23 equipos)"); ax.set_ylabel("% de simulaciones"); ax.set_xticks(range(1, 24))
ax.legend(frameon=False, fontsize=7); ax.set_title("Simulación de Guadalajara: lugar esperado de 30311 por escenario")
fig.tight_layout(); fig.savefig(f"{OUT}/c5_sim.png", dpi=200); plt.close(fig)

# strength chart
st_sorted = res["strength"]
fig, ax = plt.subplots(figsize=(7, 3.6))
y = np.arange(len(st_sorted))[::-1]
ax.barh(y, [s[2] for s in st_sorted], color=[GOLD if s[0] == US else (INK if s[4] in ("MXMOQ", "MXTLQ") else GREY) for s in st_sorted],
        xerr=[6 if s[4] in ("MXMOQ", "MXTLQ") else resid_sd for s in st_sorted], error_kw=dict(ecolor="#bbb", lw=0.8))
ax.set_yticks(y, [f"{s[0]} {s[1][:20]}" for s in st_sorted], fontsize=7)
ax.set_xlabel("npOPR estimado (puntos por partido que aporta el robot)")
ax.set_title("Guadalajara: fuerza estimada por equipo")
ax.set_title("Guadalajara: fuerza estimada por equipo", pad=16); ax.text(0.5, 1.01, "negro = jugó en México · dorado = 30311 · gris = estimado por historial (barra = ±1 error típico)", transform=ax.transAxes, ha="center", va="bottom", fontsize=7, color="#666")
fig.tight_layout(); fig.savefig(f"{OUT}/c6_strength.png", dpi=200); plt.close(fig)

# 30311 per-match chart
us_q = su["us"]["quals"]
fig, ax = plt.subplots(figsize=(7, 2.4))
ms = [q["m"] for q in us_q]; xx = np.arange(len(ms))
ax.bar(xx - 0.2, [q["np"] for q in us_q], 0.4, color=GOLD, label="Nuestra alianza")
ax.bar(xx + 0.2, [q["onp"] for q in us_q], 0.4, color=GREY, label="Rival")
for i, q in enumerate(us_q):
    ax.text(i, max(q["np"], q["onp"]) + 4, f"{q['res']} · {q['rp']} RP", ha="center", fontsize=7.5)
ax.set_xticks(xx, ms); ax.set_ylabel("Puntaje sin fouls"); ax.set_ylim(0, 125); ax.legend(frameon=False, fontsize=8, loc="upper left")
ax.set_title("30311 en MXMOQ: puntaje por partido")
fig.tight_layout(); fig.savefig(f"{OUT}/c7_us.png", dpi=200); plt.close(fig)

json.dump(res, open(f"{OUT}/analysis.json", "w"), indent=1, default=float)
for k, v in res["sim"].items(): print(k, {a: b for a, b in v.items() if a != "hist"})
print("prior", res["prior"]); print("noise", res["sim_noise"]); print("pswarm", pswarm); print("tipDiff", res["tipDiff"])
print(res["strength"])
