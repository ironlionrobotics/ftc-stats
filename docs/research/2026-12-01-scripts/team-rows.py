import json, sys
T = int(sys.argv[2]); j = json.load(open(f"data/season-pull/2026/{sys.argv[1]}.json"))
sc = {(s["matchLevel"], s["matchSeries"], s["matchNumber"]): s for s in j["scores"]}
out = []
for m in sorted(j["matches"], key=lambda m: (m["tournamentLevel"] != "QUALIFICATION", m.get("series", 0), m["matchNumber"])):
    st = {t["teamNumber"]: t["station"] for t in m["teams"]}
    if T not in st: continue
    c = st[T][:-1]; o = "Blue" if c == "Red" else "Red"; k = int(st[T][-1])
    s = sc.get((m["tournamentLevel"], m.get("series", 0), m["matchNumber"]))
    if not s: print("noscore", m["matchNumber"]); continue
    a = {x["alliance"]: x for x in s["alliances"]}; me, op = a[c], a[o]
    partner = [t for t, v in st.items() if v.startswith(c) and t != T]
    pk = 3 - k
    fin = m["scoreRedFinal"] if c == "Red" else m["scoreBlueFinal"]; ofin = m["scoreBlueFinal"] if c == "Red" else m["scoreRedFinal"]
    out.append(dict(level=m["tournamentLevel"][0], series=m.get("series", 0), num=m["matchNumber"], color=c, partner=partner[0] if partner else None,
        opp=[t for t, v in st.items() if v.startswith(o)], res="W" if fin > ofin else "L" if fin < ofin else "T", final=fin, ofinal=ofin,
        np=me["preFoulTotal"], onp=op["preFoulTotal"], atips=me["autoHiveTips"], ttips=me["teleopHiveTips"], oatips=op["autoHiveTips"], ottips=op["teleopHiveTips"],
        L=me[f"autoRobot{k}Leave"], PA=me[f"autoRobot{k}Park"], PE=me[f"teleopRobot{k}Park"],
        pL=me[f"autoRobot{pk}Leave"], pPA=me[f"autoRobot{pk}Park"], pPE=me[f"teleopRobot{pk}Park"],
        auto=me["autoPoints"], tele=me["teleopPoints"], garden=me["teleopGardenPoints"], flower=me["teleopFlowerPoints"], hivePN=me["teleopHivePollenNectar"],
        teleHive=me["teleopHivePoints"], autoHive=me["autoHivePoints"], swarm=me["swarmRP"], p1=me["pollinator1RP"], p2=me["pollinator2RP"],
        maj=me["majorFouls"], mino=me["minorFouls"], omaj=op["majorFouls"], omino=op["minorFouls"]))
json.dump(out, open(sys.argv[3], "w"), indent=1)
for r in out:
    print(f"{r['level']}{r['series']}-{r['num']:>2} {r['color']:4} {r['res']} {r['final']}-{r['ofinal']} np {r['np']}-{r['onp']} tips {r['atips']}+{r['ttips']} vs {r['oatips']}+{r['ottips']} me L{int(r['L'])}PA{int(r['PA'])}PE{int(r['PE'])} p L{int(r['pL'])}PA{int(r['pPA'])}PE{int(r['pPE'])} partner {r['partner']} auto {r['auto']} autoHive {r['autoHive']} teleHive {r['teleHive']} hivePN {r['hivePN']} garden {r['garden']} flower {r['flower']} fouls our {r['maj']}M{r['mino']}m opp {r['omaj']}M{r['omino']}m swarm {r['swarm']} p1 {r['p1']}")
