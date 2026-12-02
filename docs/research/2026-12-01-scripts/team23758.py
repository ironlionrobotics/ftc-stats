"""Scouting report data for 23758 LamBot (internal, for 30311). venv python, repo root. arg: scratchpad."""
import json, os, sys, glob
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = sys.argv[1]; OUT = os.path.join(S, "t23758"); os.makedirs(OUT, exist_ok=True)
T, US, CAP = 23758, 30311, 23660
# reuse the MXGUQ setup of analysis.py (strength model, noise, profiles) without re-running its sims
src = open(f"{S}/analysis.py").read().replace('OUT = os.path.join(S, "report")', 'OUT = os.path.join(S, "t23758", "_tmp")')
src = src.split('res["sim"] = {k: simulate(v)')[0]
g = {"__name__": "x"}; sys.argv = ["x", S]; exec(compile(src, "analysis", "exec"), g)
base, teams, profiles, foul_emp, sig_other, t1 = g["base"], g["teams"], g["profiles"], g["foul_emp"], g["sig_other"], g["t1"]

rb = json.load(open(f"{S}/mxw/robots.json")); mxw = json.load(open(f"{S}/mxw/mxw.json")); sos = json.load(open(f"{OUT}/sos.json"))
WREF, MXR = rb["WREF"], rb["MXR"]
rows = json.load(open(f"{OUT}/rows.json")); rows_us = json.load(open(f"{OUT}/rows30311.json")); rows_cap = json.load(open(f"{OUT}/rows23660.json"))
me = next(r for r in MXR if r["team"] == T); us = next(r for r in MXR if r["team"] == US)
K = ("np", "tips", "atips", "auto", "leave", "parkA", "parkE", "full13", "lpPts")
res = {"me": me, "us": us, "nMX": len(MXR)}
res["mxRank"] = {k: 1 + sum(1 for r in MXR if r[k] > me[k]) for k in K}
res["usRank"] = {k: 1 + sum(1 for r in MXR if r[k] > us[k]) for k in K}
res["worldTop"] = {k: 100 * float(np.mean(np.array([r[k] for r in WREF]) > me[k])) for k in ("np", "tips", "atips", "lpPts", "full13")}
def bench(rs): return {k: float(np.mean([r[k] for r in rs])) for k in K}
mxs = sorted(MXR, key=lambda r: -r["np"]); ws = sorted(WREF, key=lambda r: -r["np"])
res["bench"] = {"23758": {k: me[k] for k in K}, "30311": {k: us[k] for k in K}, "México · mediana": bench(mxs[int(.4 * len(mxs)): int(.6 * len(mxs)) + 1]),
                "México · top 10": bench(mxs[:10]), "México · top 4": bench(mxs[:4]), "Mundo · top 25 %": bench(ws[: len(ws) // 4])}
res["sos"] = sos["teams"][str(T)]; res["sosAll"] = sos["all"]; res["sigma"] = sos["sigma"]

# quals vs playoffs splits
Q = [r for r in rows if r["level"] == "Q"]; P = [r for r in rows if r["level"] == "P"]
def split(rs):
    n = len(rs)
    return dict(n=n, L=sum(r["L"] for r in rs) / n, PA=sum(r["PA"] for r in rs) / n, PE=sum(r["PE"] for r in rs) / n,
                full=sum(r["L"] and r["PA"] and r["PE"] for r in rs) / n, np=float(np.mean([r["np"] for r in rs])),
                atips=float(np.mean([r["atips"] for r in rs])), ttips=float(np.mean([r["ttips"] for r in rs])),
                swarm=sum(r["swarm"] for r in rs) / n, maj=sum(r["maj"] for r in rs), mino=sum(r["mino"] for r in rs))
res["splitQ"], res["splitP"] = split(Q), split(P)
# playoff over-performance vs quals OPR (all MXTLQ playoff alliances)
j = json.load(open("data/season-pull/2026/MXTLQ.json")); op = {r["team"]: r["npOpr"] for r in g["mx"]["robots"] if r["ev"] == "MXTLQ"}
sc = {(s["matchLevel"], s["matchSeries"], s["matchNumber"]): s for s in j["scores"]}
over_us, over_oth = [], []
for m in j["matches"]:
    if m["tournamentLevel"] != "PLAYOFF": continue
    s = sc[("PLAYOFF", m["series"], m["matchNumber"])]
    for a in s["alliances"]:
        ts = [t["teamNumber"] for t in m["teams"] if t["station"].startswith(a["alliance"])]
        d = a["preFoulTotal"] - sum(op.get(t, 0) for t in ts)
        (over_us if T in ts else over_oth).append(d)
res["playoffOver"] = dict(lam=float(np.mean(over_us)), others=float(np.mean(over_oth)), capNp=op[CAP], meNp=op[T])
# OPR without Q16 (robot failure match?)
def opr_without(skip):
    rr = []
    for m in j["matches"]:
        if m["tournamentLevel"] != "QUALIFICATION" or m["matchNumber"] == skip: continue
        s = sc[("QUALIFICATION", 0, m["matchNumber"])]
        for a in s["alliances"]: rr.append(([t["teamNumber"] for t in m["teams"] if t["station"].startswith(a["alliance"])], a["preFoulTotal"]))
    tt = sorted({t for x, _ in rr for t in x}); ix = {t: i for i, t in enumerate(tt)}; n = len(tt)
    A = np.eye(n); b = np.full(n, np.mean([v for _, v in rr]) / 2)
    for x, v in rr:
        for t in x:
            b[ix[t]] += v
            for u in x: A[ix[t], ix[u]] += 1
    return float(np.linalg.solve(A, b)[ix[T]])
res["npNoQ16"] = opr_without(16)
res["cap"] = next(r for r in MXR if r["team"] == CAP)

# ── MXGUQ simulation tracking both teams
rng = np.random.default_rng(23758); N = 5000; ROUNDS = 6
LAM_Q = dict(np=me["np"], tips=me["tips"], lp=(me["leave"], me["parkA"], me["parkE"]))
LAM_P = dict(np=48.0, tips=1.9, lp=(1.0, 0.95, 0.8))
US_B = dict(np=36.4, tips=1.0, lp=(0.95, 0.9, 0.95)); US_D = dict(np=56.4, tips=2.0, lp=(0.95, 0.9, 0.95))
def simulate(over):
    rk = {t: [] for t in (T, US)}; both4 = 0
    for _ in range(N):
        st = {}
        for t in teams:
            m = base[t]
            if t in over: st[t] = dict(over[t]); continue
            npv = m["np"] + rng.normal(0, m["sd"] if m["src"] in ("historial", "novato") else 4)
            st[t] = dict(np=npv, tips=max(0.05, m["tips"] + (npv - m["np"]) * t1), lp=m["lp"] or profiles[rng.integers(len(profiles))])
        rp = dict.fromkeys(teams, 0.0); nps = dict.fromkeys(teams, 0.0); cnt = dict.fromkeys(teams, 0)
        for _r in range(ROUNDS):
            order = list(rng.permutation(teams))
            while len(order) % 4: order.append(int(rng.choice([t for t in teams if t not in order[-3:]])))
            for i in range(0, len(order), 4):
                al = [order[i:i + 2], order[i + 2:i + 4]]; out = []
                for a in al:
                    lam = max(0.05, sum(st[t]["tips"] for t in a)); tips = rng.poisson(lam)
                    npv = max(0, 20 * tips + sum(st[t]["np"] for t in a) - 20 * lam + rng.normal(0, sig_other))
                    lp = sum(3 * (rng.random() < st[t]["lp"][0]) + 5 * (rng.random() < st[t]["lp"][1]) + 5 * (rng.random() < st[t]["lp"][2]) for t in a)
                    out.append(dict(np=npv, tips=tips, swarm=lp >= 16, fouls=foul_emp[rng.integers(len(foul_emp))]))
                for k_, a in enumerate(al):
                    a_, b_ = out[k_], out[1 - k_]; f1, f2 = a_["np"] + b_["fouls"], b_["np"] + a_["fouls"]
                    r = (3 if f1 > f2 else 1 if f1 == f2 else 0) + a_["swarm"] + (a_["tips"] >= 4) + (a_["tips"] >= 7)
                    seen = set()
                    for t in a:
                        if t in seen or cnt[t] >= ROUNDS: continue
                        seen.add(t); rp[t] += r; nps[t] += a_["np"]; cnt[t] += 1
        rs = {t: rp[t] / max(cnt[t], 1) for t in teams}
        order = sorted(teams, key=lambda t: (-rs[t], -nps[t] / max(cnt[t], 1)))
        for t in (T, US): rk[t].append(order.index(t) + 1)
        both4 += order.index(T) < 4 and order.index(US) < 4
    o = {}
    for t in (T, US):
        r = np.array(rk[t]); o[t] = dict(p50=int(np.median(r)), top1=100 * float(np.mean(r == 1)), top4=100 * float(np.mean(r <= 4)), top8=100 * float(np.mean(r <= 8)),
                                         hist=np.bincount(r, minlength=len(teams) + 1)[1:].tolist())
    o["both4"] = 100 * both4 / N
    return o
res["sim"] = {
    "LamBot como en qualys · 30311 escenario B": simulate({T: LAM_Q, US: US_B}),
    "LamBot como en playoffs · 30311 escenario B": simulate({T: LAM_P, US: US_B}),
    "LamBot como en playoffs · 30311 escenario D": simulate({T: LAM_P, US: US_D}),
}
# playoff pairing value: alliance npOPR sums (30311 at B and D) with the realistic candidates
cand = {37669: 42.6, 16255: 49.4, T: me["np"], "LamBot (nivel playoffs)": 48.0, 30813: 28.7}
res["pairs"] = {str(k): dict(B=36.4 + v, D=56.4 + v) for k, v in cand.items()}

# ── charts
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e5e5e5", "grid.linewidth": 0.6, "axes.edgecolor": "#888", "axes.titlesize": 10, "axes.titleweight": "bold"})
GOLD, INK, GREY, LG, DK, PURP = "#B8860B", "#222", "#9a9a9a", "#d0d0d0", "#4a4a4a", "#6b3fa0"
lab = [f"Q{r['num']}" if r["level"] == "Q" else f"P{r['series']}" for r in rows]
fig, ax = plt.subplots(figsize=(7.4, 2.7)); xx = np.arange(len(rows))
ax.bar(xx - .2, [r["np"] for r in rows], .4, color=[PURP if r["level"] == "Q" else "#3d1f66" for r in rows], label="Alianza de 23758")
ax.bar(xx + .2, [r["onp"] for r in rows], .4, color=GREY, label="Rival")
for i, r in enumerate(rows): ax.text(i, max(r["np"], r["onp"]) + 3, f"{r['res']} · {r['atips']}+{r['ttips']}", ha="center", fontsize=7)
ax.axvline(len(Q) - .5, color="#999", ls="--", lw=.8); ax.text(len(Q) - .4, 140, "playoffs (con 23660) →", fontsize=7.5, color="#555")
ax.set_xticks(xx, lab); ax.set_ylabel("Puntaje sin fouls"); ax.set_ylim(0, 150); ax.legend(frameon=False, fontsize=8, loc="upper left")
ax.set_title("23758 en MXTLQ: puntaje por partido (etiqueta = resultado · TIPS auto+teleop)")
fig.tight_layout(); fig.savefig(f"{OUT}/l1_matches.png", dpi=200); plt.close(fig)

B = res["bench"]; nb = ["23758", "30311", "México · mediana", "México · top 10", "México · top 4", "Mundo · top 25 %"]
cols = [PURP, GOLD, LG, GREY, DK, "#7a7a7a"]
fig, axs = plt.subplots(1, 4, figsize=(7.8, 2.7))
for ax, (kk, t) in zip(axs, (("np", "npOPR"), ("tips", "TIPS por partido"), ("atips", "TIPS en AUTO"), ("lpPts", "Pts LEAVE + PARK"))):
    v = [max(0, B[n][kk]) for n in nb]; ax.bar(range(6), v, color=cols)
    for i, vi in enumerate(v): ax.text(i, vi * 1.02 + .01, f"{vi:.1f}" if vi < 10 else f"{vi:.0f}", ha="center", fontsize=6)
    ax.set_xticks(range(6), ["23758", "30311", "MX\nmed.", "MX\ntop10", "MX\ntop4", "Mundo\ntop25%"], fontsize=5.6); ax.set_title(t, fontsize=9)
fig.suptitle("23758 y 30311 contra los referentes (qualys, por robot)", fontsize=9); fig.tight_layout(); fig.savefig(f"{OUT}/l2_bench.png", dpi=200); plt.close(fig)

TT = mxw["TABLE"]; G = mxw["groups"]; sq, sp = res["splitQ"], res["splitP"]
labs = ["LEAVE", "PARK en AUTO", "PARK final", "Los 3 juntos"]
vals = {"23758 qualys": [sq["L"], sq["PA"], sq["PE"], sq["full"]], "23758 playoffs": [sp["L"], sp["PA"], sp["PE"], sp["full"]],
        "30311 (MXMOQ)": [us["leave"], us["parkA"], us["parkE"], us["full13"]],
        "Promedio México": [TT[G[0]][k] / 100 for k in ("% robots con LEAVE", "% robots con PARK en AUTO", "% robots con PARK final", "% robots con los 3 (13 pts)")]}
fig, ax = plt.subplots(figsize=(7.2, 2.6)); w = .2
for i, (n, c) in enumerate(zip(vals, (PURP, "#3d1f66", GOLD, LG))):
    ax.bar(np.arange(4) + (i - 1.5) * w, [100 * v for v in vals[n]], w, color=c, label=n)
    for jj, v in enumerate(vals[n]): ax.text(jj + (i - 1.5) * w, 100 * v + 1.5, f"{100*v:.0f}", ha="center", fontsize=6.5)
ax.set_xticks(range(4), labs); ax.set_ylim(0, 118); ax.set_ylabel("% de partidos"); ax.legend(frameon=False, fontsize=7, ncol=4, loc="upper right")
ax.set_title("LEAVE y PARK por robot"); fig.tight_layout(); fig.savefig(f"{OUT}/l3_rel.png", dpi=200); plt.close(fig)

# history chart: percentile rank per event
H = res["history"] = json.load(open(f"{OUT}/history.json"))
fig, ax = plt.subplots(figsize=(7.2, 2.5)); xs = np.arange(len(H))
pct = [100 * (1 - (h["rank"] - 1) / h["n"]) for h in H]
ax.bar(xs, pct, color=[PURP if h["type"] == "Q" else DK for h in H])
for i, h in enumerate(H): ax.text(i, pct[i] + 2, f"{h['rank']}/{h['n']}" + ("\n" + h["tag"] if h["tag"] else ""), ha="center", fontsize=6.3)
ax.set_xticks(xs, [f"{h['season']}\n{h['code']}" for h in H], fontsize=6.5); ax.set_ylim(0, 125); ax.set_ylabel("Percentil de ranking")
ax.set_title("Historial de 23758 (morado = regional, gris = Nacional)"); fig.tight_layout(); fig.savefig(f"{OUT}/l4_history.png", dpi=200); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.2, 2.7)); cs = ["#b9a3d6", PURP, "#3d1f66"]
for (kk, v), c in zip(res["sim"].items(), cs):
    h = np.array(v[T]["hist"]) / N * 100; ax.plot(range(1, len(teams) + 1), h, "o-", ms=3, color=c, label=f"{kk}  (top 4 LamBot {v[T]['top4']:.0f} % · 30311 {v[US]['top4']:.0f} %)")
ax.axvspan(0.5, 4.5, color=PURP, alpha=0.06); ax.set_xticks(range(1, len(teams) + 1)); ax.set_xlabel(f"Lugar final de 23758 en qualys de Guadalajara ({len(teams)} inscritos)")
ax.set_ylabel("% de simulaciones"); ax.legend(frameon=False, fontsize=6.5); ax.set_title("Guadalajara: dónde puede terminar LamBot")
fig.tight_layout(); fig.savefig(f"{OUT}/l5_sim.png", dpi=200); plt.close(fig)

json.dump(res, open(f"{OUT}/t.json", "w"), indent=1, default=float)
print("mxRank", res["mxRank"], "usRank", res["usRank"], "of", res["nMX"]); print("worldTop", {a: round(b) for a, b in res["worldTop"].items()})
print("splitQ", res["splitQ"]); print("splitP", res["splitP"]); print("playoffOver", res["playoffOver"], "npNoQ16", res["npNoQ16"])
for n, v in res["sim"].items(): print(n, {t: {a: round(b, 1) for a, b in v[t].items() if a != "hist"} for t in (T, US)}, "both4", v["both4"])
print("cap", res["cap"]); print("pairs", res["pairs"]); print("sos", res["sos"]["summary"])
