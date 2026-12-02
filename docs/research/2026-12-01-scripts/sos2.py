"""Strength of schedule at MXMOQ for 37669, 37080, 37413 (rookies) vs 30311. Run from repo root with the venv python."""
import json, math, sys
import numpy as np

j = json.load(open(f"data/season-pull/2026/{sys.argv[1]}.json"))
FOCUS = [int(x) for x in sys.argv[3].split(",")]
rows = []  # one per match: red/blue alliances
for m in sorted([m for m in j["matches"] if m["tournamentLevel"] == "QUALIFICATION"], key=lambda m: m["matchNumber"]):
    s = next(s for s in j["scores"] if s["matchLevel"] == "QUALIFICATION" and s["matchNumber"] == m["matchNumber"])
    al = {}
    for c in ("Red", "Blue"):
        b = next(a for a in s["alliances"] if a["alliance"] == c)
        t = [x["teamNumber"] for x in sorted([x for x in m["teams"] if x["station"].startswith(c)], key=lambda x: x["station"])]
        al[c] = dict(teams=t, np=b["preFoulTotal"], tips=b["autoHiveTips"] + b["teleopHiveTips"], final=m["scoreRedFinal"] if c == "Red" else m["scoreBlueFinal"],
                     lp=[(b[f"autoRobot{k}Leave"], b[f"autoRobot{k}Park"], b[f"teleopRobot{k}Park"]) for k in (1, 2)], swarm=b["swarmRP"],
                     p1=b["pollinator1RP"], p2=b["pollinator2RP"])
    rows.append(dict(num=m["matchNumber"], **al))
teams = sorted({t for r in rows for c in ("Red", "Blue") for t in r[c]["teams"]})
idx = {t: i for i, t in enumerate(teams)}

def opr(rs, key, lam=1.0):
    n = len(teams); A = np.zeros((n, n)); b = np.zeros(n); vals = []
    for r in rs:
        for c in ("Red", "Blue"):
            a = r[c]; v = a[key]; vals.append(v)
            for t in a["teams"]:
                b[idx[t]] += v
                for u in a["teams"]: A[idx[t], idx[u]] += 1
    prior = np.mean(vals) / 2
    A += lam * np.eye(n); b += lam * prior
    return dict(zip(teams, np.linalg.solve(A, b)))

def lp_rates(rs):
    acc = {t: [0, 0, 0, 0] for t in teams}
    for r in rs:
        for c in ("Red", "Blue"):
            for t, (l, pa, pe) in zip(r[c]["teams"], r[c]["lp"]):
                x = acc[t]; x[0] += 1; x[1] += l; x[2] += pa; x[3] += pe
    return {t: ((x[1] + .5) / (x[0] + 1), (x[2] + .5) / (x[0] + 1), (x[3] + .5) / (x[0] + 1)) for t, x in acc.items()}  # mild shrink

full_np, full_tp, full_lp = opr(rows, "np"), opr(rows, "tips"), lp_rates(rows)

# σ of the score difference: fit by max likelihood of the observed winners with full-data OPR
def phi(x): return 0.5 * (1 + math.erf(x / math.sqrt(2)))

def p_swarm(rates_pair):
    # exact enumeration over 6 Bernoullis (L,PA,PE for each robot) → P(points >= 16)
    pts = [3, 5, 5]; tot = 0.0
    for mask in range(64):
        p = 1.0; s = 0
        for k in range(6):
            r = rates_pair[k // 3][k % 3]; on = (mask >> k) & 1
            p *= r if on else 1 - r; s += pts[k % 3] * on
        if s >= 16: tot += p
    return tot
def p_ge(lam, k): return 1 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k))
def exp_rp(my2, opp2, NP, TP, LP):
    d = sum(NP[t] for t in my2) - sum(NP[t] for t in opp2)
    pw = phi(d / SIG); lam = max(0.05, sum(TP[t] for t in my2))
    return 3 * pw + p_swarm([LP[t] for t in my2]) + p_ge(lam, 4) + p_ge(lam, 7), pw

# Leave-one-out strengths per match
loo = {}
for i, r in enumerate(rows):
    rest = rows[:i] + rows[i + 1:]
    loo[r["num"]] = (opr(rest, "np"), opr(rest, "tips"), lp_rates(rest))
# σ of the score difference: max likelihood of observed winners using LEAVE-ONE-OUT strengths (honest)
diffs = [(sum(loo[r["num"]][0][t] for t in r["Red"]["teams"]) - sum(loo[r["num"]][0][t] for t in r["Blue"]["teams"]), 1 if r["Red"]["final"] > r["Blue"]["final"] else 0) for r in rows]
SIG = float(max(range(10, 81), key=lambda s: sum(math.log(max(1e-9, phi(d / s) if w else 1 - phi(d / s))) for d, w in diffs)))

AVG = "AVG"
def sched(team):
    out = []
    for r in rows:
        for c, o in (("Red", "Blue"), ("Blue", "Red")):
            if team in r[c]["teams"]:
                NP, TP, LP = loo[r["num"]]
                partner = next(t for t in r[c]["teams"] if t != team) if r[c]["teams"].count(team) == 1 else team
                opp = r[o]["teams"]
                erp, pw = exp_rp([team, partner], opp, NP, TP, LP)
                rp = (3 if r[c]["final"] > r[o]["final"] else 1 if r[c]["final"] == r[o]["final"] else 0) + r[c]["swarm"] + r[c]["p1"] + r[c]["p2"]
                out.append(dict(m=r["num"], color=c, partner=partner, opp=opp, NPp=NP[partner], NPo=[NP[t] for t in opp], NPme=NP[team], pw=pw, erp=erp, rp=rp,
                                res="W" if r[c]["final"] > r[o]["final"] else "T" if r[c]["final"] == r[o]["final"] else "L", np=r[c]["np"], onp=r[o]["np"],
                                partnerLP=LP[partner], tipsP=TP[partner]))
    return out

# "Average robot" in someone's schedule, and swap test: robot X in team Y's schedule
mean_np = float(np.mean(list(full_np.values()))); mean_tp = float(np.mean(list(full_tp.values())))
mean_lp = tuple(float(np.mean([full_lp[t][k] for t in teams])) for k in range(3))
def robot_in_schedule(owner, robot):
    """Expected RS of `robot` (full-data strengths) playing `owner`'s 6 matches with owner's partners/opponents (LOO strengths)."""
    tot = 0
    for x in sched(owner):
        NP, TP, LP = dict(loo[x["m"]][0]), dict(loo[x["m"]][1]), dict(loo[x["m"]][2])
        if robot == AVG: NP["X"], TP["X"], LP["X"] = mean_np, mean_tp, mean_lp
        else: NP["X"], TP["X"], LP["X"] = full_np[robot], full_tp[robot], full_lp[robot]
        tot += exp_rp(["X", x["partner"]], x["opp"], NP, TP, LP)[0]
    return tot / len(sched(owner))

# Neutral schedule: robot with random partner/opponents from the event (exact-ish via sampling)
rng = np.random.default_rng(7)
def neutral_rs(robot, n=20000):
    others = [t for t in teams if t != robot]; s = 0
    for _ in range(n):
        p, o1, o2 = rng.choice(others, 3, replace=False)
        s += exp_rp([robot, p], [o1, o2], full_np, full_tp, full_lp)[0]
    return s / n

res = {"sigma": SIG, "meanNp": mean_np, "teams": {}}
allrows = []
for t in teams:
    sc = sched(t)
    allrows.append(dict(team=t, actualRS=sum(x["rp"] for x in sc) / len(sc), expRS=sum(x["erp"] for x in sc) / len(sc), avgInSched=robot_in_schedule(t, AVG),
                        neutral=neutral_rs(t, 4000), partnerNp=float(np.mean([x["NPp"] for x in sc])), oppNp=float(np.mean([sum(x["NPo"]) for x in sc])), np=full_np[t]))
ar = {x["team"]: x for x in allrows}
order_actual = sorted(teams, key=lambda t: -ar[t]["actualRS"])
order_neutral = sorted(teams, key=lambda t: -ar[t]["neutral"])
order_sched = sorted(teams, key=lambda t: -ar[t]["avgInSched"])  # 1 = easiest schedule
order_np = sorted(teams, key=lambda t: -full_np[t])
for t in teams:
    ar[t].update(neutralRank=order_neutral.index(t) + 1, schedEaseRank=order_sched.index(t) + 1, npRank=order_np.index(t) + 1)
res["all"] = sorted(allrows, key=lambda x: -x["actualRS"])
for t in FOCUS:
    res["teams"][t] = dict(summary=ar[t], matches=sched(t), swap={u: robot_in_schedule(t, u) for u in FOCUS})
json.dump(res, open(sys.argv[2] if len(sys.argv) > 2 else "/dev/stdout", "w"), indent=1, default=float)

print(f"σ(diferencia de puntaje) = {SIG}; npOPR promedio del evento = {mean_np:.1f}")
print("\nTodos (orden oficial por RS): equipo | RS real | RS esperado | RS de un robot promedio con ese calendario (facilidad, rango 1=más fácil) | RS neutral (rango) | npOPR (rango) | aliados npOPR | rivales npOPR")
for x in res["all"]:
    t = x["team"]
    print(f"{t:>6} RS {x['actualRS']:.2f}  esp {x['expRS']:.2f}  cal.prom {x['avgInSched']:.2f} (#{x['schedEaseRank']:>2})  neutral {x['neutral']:.2f} (#{x['neutralRank']:>2})  npOPR {x['np']:.1f} (#{x['npRank']:>2})  aliado {x['partnerNp']:.1f}  rivales {x['oppNp']:.1f}")
for t in FOCUS:
    print(f"\n=== {t}")
    for x in res["teams"][t]["matches"]:
        print(f" Q{x['m']:>2} {x['res']} {x['np']}-{x['onp']} aliado {x['partner']} ({x['NPp']:.0f}, LP {'/'.join(f'{v:.0%}' for v in x['partnerLP'])}) vs {x['opp'][0]} ({x['NPo'][0]:.0f}) + {x['opp'][1]} ({x['NPo'][1]:.0f})  yo {x['NPme']:.0f}  P(win) {x['pw']:.0%}  RP esp {x['erp']:.2f} real {x['rp']}")
    print(" swap (RS esperado de cada robot en ESTE calendario):", {u: round(v, 2) for u, v in res["teams"][t]["swap"].items()})
