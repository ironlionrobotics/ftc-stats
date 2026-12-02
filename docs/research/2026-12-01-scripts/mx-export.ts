import { readFileSync, writeFileSync } from "node:fs";
import { componentOpr } from "@/lib/component-opr";
const OUT = process.argv[2];
const hist = JSON.parse(readFileSync("lib/data/starting-history-2026.json", "utf8"));
const out: any = { robots: [], rows: [] };
for (const ev of ["MXMOQ", "MXTLQ"]) {
  const j = JSON.parse(readFileSync(`data/season-pull/2026/${ev}.json`, "utf8"));
  const R: any[] = [];
  for (const m of j.matches.filter((m: any) => m.tournamentLevel === "QUALIFICATION")) {
    const s = j.scores.find((s: any) => s.matchLevel === "QUALIFICATION" && s.matchNumber === m.matchNumber);
    const al: any = {};
    for (const c of ["Red", "Blue"]) {
      const b = s.alliances.find((a: any) => a.alliance === c);
      const t = m.teams.filter((x: any) => x.station.startsWith(c)).sort((a: any, z: any) => a.station.localeCompare(z.station)).map((x: any) => x.teamNumber);
      al[c] = { teams: t, np: b.preFoulTotal, tips: b.autoHiveTips + b.teleopHiveTips, autoTips: b.autoHiveTips, auto: b.autoPoints,
        lp: [1, 2].map(k => [+b[`autoRobot${k}Leave`], +b[`autoRobot${k}Park`], +b[`teleopRobot${k}Park`]]), fouls: b.minorFouls * 5 + b.majorFouls * 20, final: c === "Red" ? m.scoreRedFinal : m.scoreBlueFinal };
    }
    R.push({ ev, num: m.matchNumber, ...al });
  }
  out.rows.push(...R);
  const flat = R.flatMap(r => ["Red", "Blue"].map(c => r[c]));
  const np = componentOpr(flat.map(a => ({ teams: a.teams, value: a.np })));
  const tp = componentOpr(flat.map(a => ({ teams: a.teams, value: a.tips })));
  const at = componentOpr(flat.map(a => ({ teams: a.teams, value: a.autoTips })));
  const au = componentOpr(flat.map(a => ({ teams: a.teams, value: a.auto })));
  for (const t of np.keys()) {
    const mine = flat.filter(a => a.teams.includes(t)).map(a => a.lp[a.teams.indexOf(t)]);
    const fouls = flat.filter(a => a.teams.includes(t)).reduce((s, a) => s + a.fouls, 0);
    out.robots.push({ ev, team: t, n: mine.length, npOpr: np.get(t), tipsOpr: tp.get(t), autoTipsOpr: at.get(t), autoOpr: au.get(t),
      leave: mine.reduce((s, x) => s + x[0], 0) / mine.length, parkA: mine.reduce((s, x) => s + x[1], 0) / mine.length, parkE: mine.reduce((s, x) => s + x[2], 0) / mine.length,
      foulPtsAlliance: fouls / mine.length, z: hist.z[t] ?? null });
  }
}
writeFileSync(`${OUT}/mx-export.json`, JSON.stringify(out));
console.log(out.robots.length, out.rows.length);
