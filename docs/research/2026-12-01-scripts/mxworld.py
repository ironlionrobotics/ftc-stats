"""México (MXMOQ + MXTLQ) vs mundo: estadística comparativa completa. venv python, repo root. arg: scratchpad."""
import json, glob, os, sys, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = sys.argv[1]; OUT = os.path.join(S, "mxw"); os.makedirs(OUT, exist_ok=True)
US = 30311; MX = {"MXMOQ", "MXTLQ"}

# ── load: alliance rows (quals + playoffs) and per-event OPR per robot
A = []          # alliance-match rows
R = []          # robot-event rows
def ridge(rows, key, teams, lam=1.0):
    idx = {t: i for i, t in enumerate(teams)}; n = len(teams); M = np.zeros((n, n)); b = np.zeros(n)
    vals = [r[key] for r in rows]; prior = np.mean(vals) / 2
    for r in rows:
        for t in r["teams"]:
            b[idx[t]] += r[key]
            for u in r["teams"]: M[idx[t], idx[u]] += 1
    M += lam * np.eye(n); b += lam * prior
    return dict(zip(teams, np.linalg.solve(M, b)))
def isoweek(d): return int(np.datetime64(d[:10], "D").astype("datetime64[W]").astype(int))  # monotonic week id
for f in glob.glob("data/season-pull/2026/*.json"):
    if os.path.basename(f).startswith("_"): continue
    j = json.load(open(f)); ev = j["event"]
    if not j["matches"]: continue
    sc = {(s["matchLevel"], s["matchSeries"], s["matchNumber"]): s for s in j["scores"]}
    evrows = []
    for m in j["matches"]:
        if not m.get("postResultTime"): continue
        lvl = "QUALIFICATION" if m["tournamentLevel"] == "QUALIFICATION" else "PLAYOFF"
        s = sc.get((lvl, m["series"], m["matchNumber"]))
        if not s: continue
        al = {a["alliance"]: a for a in s["alliances"]}
        if "Red" not in al or "Blue" not in al: continue
        date = (m.get("actualStartTime") or ev["dateStart"])[:10]
        for c, o in (("Red", "Blue"), ("Blue", "Red")):
            b, ob = al[c], al[o]
            fin, ofin = (m["scoreRedFinal"], m["scoreBlueFinal"]) if c == "Red" else (m["scoreBlueFinal"], m["scoreRedFinal"])
            teams = [x["teamNumber"] for x in sorted([x for x in m["teams"] if x["station"].startswith(c)], key=lambda x: x["station"])]
            if len(teams) != 2: continue
            row = dict(ev=ev["code"], type=ev["typeName"], lvl=lvl, date=date, teams=teams, np=b["preFoulTotal"], onp=ob["preFoulTotal"],
                       win=1 if fin > ofin else 0.5 if fin == ofin else 0, auto=b["autoPoints"], tele=b["teleopPoints"],
                       atips=b["autoHiveTips"], ttips=b["teleopHiveTips"], tips=b["autoHiveTips"] + b["teleopHiveTips"], otips=ob["autoHiveTips"] + ob["teleopHiveTips"],
                       leaveP=b["autoLeavePoints"], parkA=b["autoParkPoints"], parkE=b["teleopParkPoints"], cell=b["teleopHivePoints"] - 20 * b["teleopHiveTips"],
                       garden=b["teleopGardenPoints"], flower=b["teleopFlowerPoints"], swarm=int(b["swarmRP"]), p1=int(b["pollinator1RP"]), p2=int(b["pollinator2RP"]),
                       minor=b["minorFouls"], major=b["majorFouls"], foulPts=5 * b["minorFouls"] + 20 * b["majorFouls"],
                       lp=[(int(b[f"autoRobot{k}Leave"]), int(b[f"autoRobot{k}Park"]), int(b[f"teleopRobot{k}Park"])) for k in (1, 2)],
                       decidedByFoul=int((fin > ofin) != (b["preFoulTotal"] > ob["preFoulTotal"]) and b["preFoulTotal"] != ob["preFoulTotal"] and fin != ofin))
            A.append(row)
            if lvl == "QUALIFICATION": evrows.append(row)
    if len(evrows) >= 20:
        teams = sorted({t for r in evrows for t in r["teams"]})
        o_np, o_t, o_at, o_au = ridge(evrows, "np", teams), ridge(evrows, "tips", teams), ridge(evrows, "atips", teams), ridge(evrows, "auto", teams)
        for t in teams:
            mine = [(r, r["teams"].index(t)) for r in evrows if t in r["teams"]]
            n = len(mine)
            lpv = [r["lp"][k] for r, k in mine]
            R.append(dict(ev=ev["code"], type=ev["typeName"], date=evrows[0]["date"], team=t, n=n, np=o_np[t], tips=o_t[t], atips=o_at[t], auto=o_au[t],
                          leave=np.mean([x[0] for x in lpv]), parkA=np.mean([x[1] for x in lpv]), parkE=np.mean([x[2] for x in lpv]),
                          full13=np.mean([x[0] and x[1] and x[2] for x in lpv]), lpPts=np.mean([3 * x[0] + 5 * x[1] + 5 * x[2] for x in lpv])))

Q = [r for r in A if r["lvl"] == "QUALIFICATION"]; P = [r for r in A if r["lvl"] == "PLAYOFF"]
wk = lambda d: "S" + str((np.datetime64(d, "D") - np.datetime64("2026-09-28", "D")).astype(int) // 7 + 1)  # S1 = week of 28-sep → S9 = 23-29 nov? (aligned below)
def week_of(d):  # Mon-Sun weeks, label by Monday
    dd = np.datetime64(d, "D"); mon = dd - ((dd.astype("datetime64[D]").view("int64") - 4) % 7)  # 1970-01-01 was Thursday
    return str(mon)
W48 = "2026-11-23"
groups = {
    "México (MXMOQ+MXTLQ)": lambda r: r["ev"] in MX,
    "Mundo · qualifiers del mismo fin de semana": lambda r: r["ev"] not in MX and r["type"] == "Qualifier" and week_of(r["date"]) == W48,
    "Mundo · todos los eventos de esa semana": lambda r: r["ev"] not in MX and week_of(r["date"]) == W48,
    "Mundo · qualifiers desde el 15-nov": lambda r: r["ev"] not in MX and r["type"] == "Qualifier" and r["date"] >= "2026-11-15",
    "Mundo · temporada completa": lambda r: r["ev"] not in MX,
}
G = list(groups)

def amet(rows):
    n = len(rows)
    if not n: return {}
    m = lambda f: float(np.mean([f(r) for r in rows]))
    robots = [x for r in rows for x in r["lp"]]
    dec = [r for r in rows if r["win"] != 0.5]
    return {
        "Partidos (alianza-partido)": n,
        "Puntaje sin fouls · promedio": m(lambda r: r["np"]),
        "Puntaje sin fouls · mediana": float(np.median([r["np"] for r in rows])),
        "Puntaje sin fouls · p90": float(np.percentile([r["np"] for r in rows], 90)),
        "Puntos de AUTO": m(lambda r: r["auto"]),
        "Puntos de TELEOP": m(lambda r: r["tele"]),
        "TIPS por alianza": m(lambda r: r["tips"]),
        "TIPS en AUTO por alianza": m(lambda r: r["atips"]),
        "TIPS en TELEOP por alianza": m(lambda r: r["ttips"]),
        "% con ≥ 1 TIP en AUTO": 100 * m(lambda r: r["atips"] >= 1),
        "% con 2 TIPS en AUTO": 100 * m(lambda r: r["atips"] >= 2),
        "% con 0 TIPS": 100 * m(lambda r: r["tips"] == 0),
        "% con ≥ 2 TIPS": 100 * m(lambda r: r["tips"] >= 2),
        "% con ≥ 3 TIPS": 100 * m(lambda r: r["tips"] >= 3),
        "% con ≥ 4 TIPS (POLLINATOR 1)": 100 * m(lambda r: r["p1"]),
        "% con ≥ 7 TIPS (POLLINATOR 2)": 100 * m(lambda r: r["p2"]),
        "% SWARM": 100 * m(lambda r: r["swarm"]),
        "Puntos LEAVE + PARK por alianza": m(lambda r: r["leaveP"] + r["parkA"] + r["parkE"]),
        "% robots con LEAVE": 100 * float(np.mean([x[0] for x in robots])),
        "% robots con PARK en AUTO": 100 * float(np.mean([x[1] for x in robots])),
        "% robots con PARK final": 100 * float(np.mean([x[2] for x in robots])),
        "% robots con los 3 (13 pts)": 100 * float(np.mean([x[0] and x[1] and x[2] for x in robots])),
        "% robots sin ninguno (0 pts)": 100 * float(np.mean([not (x[0] or x[1] or x[2]) for x in robots])),
        "Puntos en la CELL al final": m(lambda r: r["cell"]),
        "Puntos de GARDEN": m(lambda r: r["garden"]),
        "% que usa FLOWERS": 100 * m(lambda r: r["flower"] > 0),
        "Fouls menores por alianza": m(lambda r: r["minor"]),
        "Fouls mayores por alianza": m(lambda r: r["major"]),
        "Puntos de foul regalados por alianza": m(lambda r: r["foulPts"]),
        "% partidos decididos por fouls": 100 * float(np.mean([r["decidedByFoul"] for r in dec])) if dec else float("nan"),
        "RP promedio por alianza-partido": m(lambda r: (3 if r["win"] == 1 else 1 if r["win"] == 0.5 else 0) + r["swarm"] + r["p1"] + r["p2"]),
        "% victorias con 1 TIP más que el rival": 100 * float(np.mean([r["win"] for r in rows if r["tips"] - r["otips"] == 1])) if any(r["tips"] - r["otips"] == 1 for r in rows) else float("nan"),
        "% partidos empatados en TIPS": 100 * m(lambda r: r["tips"] == r["otips"]),
        "% victorias con TIP en AUTO": 100 * float(np.mean([r["win"] for r in rows if r["atips"] >= 1])) if any(r["atips"] >= 1 for r in rows) else float("nan"),
        "% victorias sin TIP en AUTO": 100 * float(np.mean([r["win"] for r in rows if r["atips"] == 0])),
    }
TABLE = {g: amet([r for r in Q if groups[g](r)]) for g in G}
PTABLE = {g: amet([r for r in P if groups[g](r)]) for g in G[:2] + [G[3]]}

# robots (≥ 5 quals)
def rgroup(g): return [r for r in R if r["n"] >= 5 and groups[g](r)]
def rmet(rs):
    a = lambda k: np.array([r[k] for r in rs])
    return {"Robots": len(rs), "npOPR p25": np.percentile(a("np"), 25), "npOPR mediana": np.median(a("np")), "npOPR p75": np.percentile(a("np"), 75),
            "npOPR p90": np.percentile(a("np"), 90), "npOPR máximo": a("np").max(), "TIPS (OPR) mediana": np.median(a("tips")), "TIPS (OPR) p90": np.percentile(a("tips"), 90),
            "TIPS en AUTO (OPR) p90": np.percentile(a("atips"), 90), "% robots con LEAVE ≥ 90 %": 100 * np.mean(a("leave") >= 0.9),
            "% robots con LEAVE < 50 %": 100 * np.mean(a("leave") < 0.5), "% robots con los 3 (13 pts) ≥ 80 % de las veces": 100 * np.mean(a("full13") >= 0.8),
            "Puntos LEAVE + PARK por robot": a("lpPts").mean()}
RT = {g: rmet(rgroup(g)) for g in G}

# world reference distribution for percentiles: world qualifiers since 15-nov (latest event of each team)
wref = {}
for r in rgroup(G[3]):
    if r["team"] not in wref or r["date"] > wref[r["team"]]["date"]: wref[r["team"]] = r
WREF = list(wref.values())
def wpct(key, v): arr = np.array([r[key] for r in WREF]); return 100 * float(np.mean(arr > v))  # % of world robots ABOVE (top x %)
mxr = sorted(rgroup(G[0]), key=lambda r: -r["np"])
us = next(r for r in mxr if r["team"] == US)
mx_rank = {k: 1 + sum(1 for r in mxr if r[k] > us[k]) for k in ("np", "tips", "atips", "auto", "leave", "parkA", "parkE", "lpPts")}
POS = {"us": us, "mxRank": mx_rank, "nMX": len(mxr), "worldTop": {k: wpct(k, us[k]) for k in ("np", "tips", "atips", "auto", "lpPts")},
       "mxBest": [dict(team=r["team"], ev=r["ev"], np=r["np"], tips=r["tips"], worldTop=wpct("np", r["np"])) for r in mxr[:8]],
       "mxMedianWorldTop": wpct("np", float(np.median([r["np"] for r in mxr])))}
# benchmarks: MX top-4 robots by npOPR, world top 10% / top 25%
def bench(rs):
    a = lambda k: float(np.mean([r[k] for r in rs]))
    return {k: a(k) for k in ("np", "tips", "atips", "auto", "leave", "parkA", "parkE", "full13", "lpPts")}
wsorted = sorted(WREF, key=lambda r: -r["np"])
BENCH = {"30311 (MXMOQ)": {k: us[k] for k in ("np", "tips", "atips", "auto", "leave", "parkA", "parkE", "full13", "lpPts")},
         "Top 4 de México": bench(mxr[:4]), "Top 10 de México": bench(mxr[:10]),
         "Mundo top 10 %": bench(wsorted[: max(1, len(wsorted) // 10)]), "Mundo top 25 %": bench(wsorted[: max(1, len(wsorted) // 4)]),
         "Mundo mediana (p40–60)": bench(wsorted[int(.4 * len(wsorted)): int(.6 * len(wsorted))])}

# weeks behind: world quals per week (all types) → when did world match MX level?
weeks = sorted({week_of(r["date"]) for r in Q if r["ev"] not in MX})
WS = []
for w in weeks:
    rows = [r for r in Q if r["ev"] not in MX and week_of(r["date"]) == w]
    if len(rows) < 100: continue
    WS.append(dict(week=w, n=len(rows) // 2, np=float(np.median([r["np"] for r in rows])), tips=float(np.mean([r["tips"] for r in rows])),
                   atip=100 * float(np.mean([r["atips"] >= 1 for r in rows])), swarm=100 * float(np.mean([r["swarm"] for r in rows])),
                   leave=100 * float(np.mean([x[0] for r in rows for x in r["lp"]])), p1=100 * float(np.mean([r["p1"] for r in rows]))))
mxv = TABLE[G[0]]
def match_week(key, mxval):
    best = min(WS, key=lambda w: abs(w[key] - mxval)); return best["week"]
BEHIND = {k: match_week(k, v) for k, v in (("np", mxv["Puntaje sin fouls · mediana"]), ("tips", mxv["TIPS por alianza"]), ("atip", mxv["% con ≥ 1 TIP en AUTO"]),
                                            ("swarm", mxv["% SWARM"]), ("leave", mxv["% robots con LEAVE"]), ("p1", mxv["% con ≥ 4 TIPS (POLLINATOR 1)"]))}
# per-event Mexico split
EVT = {e: amet([r for r in Q if r["ev"] == e]) for e in sorted(MX)}

KEYS=("team","ev","n","np","tips","atips","auto","leave","parkA","parkE","full13","lpPts")
json.dump(dict(WREF=[{k:r[k] for k in KEYS} for r in WREF], MXR=[{k:r[k] for k in KEYS} for r in mxr]), open(f"{OUT}/robots.json","w"), default=float)
json.dump(dict(TABLE=TABLE, PTABLE=PTABLE, RT=RT, POS=POS, BENCH=BENCH, WS=WS, BEHIND=BEHIND, EVT=EVT, groups=G), open(f"{OUT}/mxw.json", "w"), indent=1, default=float)

# ── charts
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e5e5e5", "grid.linewidth": 0.6, "axes.edgecolor": "#888", "axes.titlesize": 10, "axes.titleweight": "bold"})
GOLD, GREY, INK, LG = "#B8860B", "#9a9a9a", "#222", "#d0d0d0"
mx, w1 = TABLE[G[0]], TABLE[G[1]]
keys = ["% con ≥ 1 TIP en AUTO", "% con ≥ 2 TIPS", "% con ≥ 4 TIPS (POLLINATOR 1)", "% SWARM", "% robots con LEAVE", "% robots con PARK en AUTO", "% robots con PARK final", "% robots con los 3 (13 pts)"]
lbl = ["≥1 TIP\nen AUTO", "≥2 TIPS", "POLLINATOR 1\n(≥4 TIPS)", "SWARM", "Robots con\nLEAVE", "Robots con\nPARK auto", "Robots con\nPARK final", "Robots con\nlos 3 (13 pts)"]
x = np.arange(len(keys)); fig, ax = plt.subplots(figsize=(7.4, 3.0))
ax.bar(x - .2, [mx[k] for k in keys], .4, color=GOLD, label="México"); ax.bar(x + .2, [w1[k] for k in keys], .4, color=GREY, label="Mundo (qualifiers del mismo fin de semana)")
for i, k in enumerate(keys):
    ax.text(i - .2, mx[k] + 1.5, f"{mx[k]:.0f}", ha="center", fontsize=7); ax.text(i + .2, w1[k] + 1.5, f"{w1[k]:.0f}", ha="center", fontsize=7)
ax.set_xticks(x, lbl, fontsize=7.5); ax.set_ylabel("%"); ax.set_ylim(0, 100); ax.legend(frameon=False, fontsize=8, loc="upper left")
ax.set_title("México contra el mundo: tasas clave"); fig.tight_layout(); fig.savefig(f"{OUT}/m1_rates.png", dpi=200); plt.close(fig)

comp = [("TIPS en AUTO", lambda t: t["TIPS en AUTO por alianza"] * 20), ("TIPS en TELEOP", lambda t: t["TIPS en TELEOP por alianza"] * 20),
        ("LEAVE + PARK", lambda t: t["Puntos LEAVE + PARK por alianza"]), ("CELL al final", lambda t: t["Puntos en la CELL al final"]), ("GARDEN", lambda t: t["Puntos de GARDEN"])]
cols = ["#8a6408", GOLD, "#4a4a4a", "#9a9a9a", LG]
fig, ax = plt.subplots(figsize=(7.4, 2.3)); names = ["México", "Mundo · mismo fin de semana", "Mundo · desde 15-nov"]
for i, t in enumerate([TABLE[G[0]], TABLE[G[1]], TABLE[G[3]]]):
    left = 0
    for (n_, f), c in zip(comp, cols):
        v = f(t); ax.barh(i, v, left=left, color=c, label=n_ if i == 0 else None)
        if v > 4: ax.text(left + v / 2, i, f"{v:.0f}", ha="center", va="center", fontsize=7, color="white" if c in ("#8a6408", "#4a4a4a", GOLD) else INK)
        left += v
    ax.text(left + 1, i, f"{left:.0f}", va="center", fontsize=8, fontweight="bold")
ax.set_yticks(range(3), names); ax.invert_yaxis(); ax.set_xlabel("Puntos por alianza-partido (qualys, sin fouls)"); ax.grid(axis="y", visible=False)
ax.legend(frameon=False, fontsize=7, ncol=5, loc="lower center", bbox_to_anchor=(0.5, 1.0)); fig.tight_layout(); fig.savefig(f"{OUT}/m2_comp.png", dpi=200); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.4, 2.5))
def tdist(rows): return [100 * np.mean([min(r["tips"], 5) == k for r in rows]) for k in range(6)]
for i, (g, c) in enumerate(((G[0], GOLD), (G[1], GREY))):
    d = tdist([r for r in Q if groups[g](r)]); ax.bar(np.arange(6) + (i - .5) * .4, d, .4, color=c, label="México" if i == 0 else "Mundo (mismo fin de semana)")
    for k, v in enumerate(d): ax.text(k + (i - .5) * .4, v + 1, f"{v:.0f}", ha="center", fontsize=7)
ax.set_xticks(range(6), ["0", "1", "2", "3", "4", "5+"]); ax.set_xlabel("TIPS de la alianza en el partido"); ax.set_ylabel("% de alianzas"); ax.legend(frameon=False, fontsize=8)
ax.set_title("Distribución de TIPS por alianza"); fig.tight_layout(); fig.savefig(f"{OUT}/m3_tips.png", dpi=200); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.4, 2.8))
wv = np.sort([r["np"] for r in WREF]); mv = np.sort([r["np"] for r in mxr])
ax.plot(wv, 100 * (1 - np.arange(len(wv)) / len(wv)), color=GREY, lw=2, label=f"Mundo · qualifiers desde 15-nov ({len(wv)} robots)")
ax.plot(mv, 100 * (1 - np.arange(len(mv)) / len(mv)), color=GOLD, lw=2, label=f"México ({len(mv)} robots)")
ax.axvline(us["np"], color=INK, ls="--", lw=1); ax.text(us["np"] + 1, 92, f"30311 = {us['np']:.0f}", fontsize=8)
for v, l in ((np.percentile(wv, 90), "top 10 % mundo"),):
    ax.axvline(v, color="#8a6408", ls=":", lw=1); ax.text(v + 1, 70, f"{l} = {v:.0f}", fontsize=8, color="#8a6408")
ax.set_xlabel("npOPR del robot (puntos por partido que aporta)"); ax.set_ylabel("% de robots con npOPR mayor o igual"); ax.set_xlim(0, 110)
ax.legend(frameon=False, fontsize=8, loc="upper right"); ax.set_title("¿Qué tan fuertes son los robots mexicanos?")
fig.tight_layout(); fig.savefig(f"{OUT}/m4_opr.png", dpi=200); plt.close(fig)

fig, axs = plt.subplots(1, 3, figsize=(7.6, 2.4))
lab = [w["week"][5:] for w in WS]
for ax, (k, t, mval) in zip(axs, (("tips", "TIPS por alianza", mx["TIPS por alianza"]), ("atip", "% TIP en AUTO", mx["% con ≥ 1 TIP en AUTO"]), ("leave", "% robots con LEAVE", mx["% robots con LEAVE"]))):
    ax.plot(range(len(WS)), [w[k] for w in WS], "o-", color=GREY, ms=3, label="Mundo por semana"); ax.axhline(mval, color=GOLD, lw=2, label="México (27–28 nov)")
    ax.set_xticks(range(len(WS)), lab, rotation=60, fontsize=6.5); ax.set_title(t, fontsize=9)
axs[0].legend(frameon=False, fontsize=6.5); fig.suptitle("¿A qué semana del mundo equivale México? (semana = lunes de inicio)", fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/m5_weeks.png", dpi=200); plt.close(fig)

bk = BENCH; mets = [("np", "npOPR", 1), ("tips", "TIPS por partido", 1), ("atips", "TIPS en AUTO", 1), ("lpPts", "Pts LEAVE+PARK", 1)]
fig, axs = plt.subplots(1, 4, figsize=(7.6, 2.5)); names = ["30311 (MXMOQ)", "Top 4 de México", "Mundo top 25 %", "Mundo top 10 %"]
for ax, (k, t, _) in zip(axs, mets):
    v = [bk[n][k] for n in names]; ax.bar(range(4), v, color=[GOLD, "#4a4a4a", GREY, LG])
    for i, vi in enumerate(v): ax.text(i, vi * 1.02, f"{vi:.1f}" if vi < 10 else f"{vi:.0f}", ha="center", fontsize=7)
    ax.set_xticks(range(4), ["30311", "Top 4\nMX", "Mundo\ntop 25 %", "Mundo\ntop 10 %"], fontsize=6.5); ax.set_title(t, fontsize=9)
fig.suptitle("La brecha de 30311 contra los referentes", fontsize=9); fig.tight_layout(); fig.savefig(f"{OUT}/m6_gap.png", dpi=200); plt.close(fig)

# console summary
print("GRUPOS", {g: TABLE[g].get("Partidos (alianza-partido)") for g in G})
for k in TABLE[G[0]]:
    print(f"{k:45s}", " | ".join(f"{TABLE[g].get(k, float('nan')):7.2f}" for g in G))
print("\nPLAYOFFS"); [print(f"{k:45s}", " | ".join(f"{PTABLE[g].get(k, float('nan')):7.2f}" for g in PTABLE)) for k in ("Partidos (alianza-partido)", "Puntaje sin fouls · mediana", "TIPS por alianza", "% con ≥ 1 TIP en AUTO", "% robots con LEAVE", "Fouls mayores por alianza")]
print("\nROBOTS"); [print(f"{k:45s}", " | ".join(f"{RT[g][k]:7.2f}" for g in G)) for k in RT[G[0]]]
print("\nPOS", json.dumps({k: (v if k != "us" else {a: round(b, 2) if isinstance(b, float) else b for a, b in v.items() if a not in ("ev", "type", "date")}) for k, v in POS.items()}, default=float))
print("\nBENCH"); [print(f"{n:25s}", {k: round(v, 2) for k, v in b.items()}) for n, b in BENCH.items()]
print("\nWEEKS", [(w["week"], w["n"], round(w["tips"], 2), round(w["atip"]), round(w["leave"]), round(w["swarm"])) for w in WS]); print("BEHIND", BEHIND)
print("\nEVT"); [print(e, {k: round(v, 2) for k, v in EVT[e].items() if k in ("Puntaje sin fouls · mediana", "TIPS por alianza", "% con ≥ 1 TIP en AUTO", "% SWARM", "% robots con LEAVE", "Fouls mayores por alianza")}) for e in EVT]
