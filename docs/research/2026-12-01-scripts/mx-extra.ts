import { readFileSync } from "node:fs";
import { componentOpr } from "@/lib/component-opr";
const hist = JSON.parse(readFileSync("lib/data/starting-history-2026.json", "utf8"));
const corr = (a: number[], b: number[]) => { const n=a.length, ma=a.reduce((s,x)=>s+x,0)/n, mb=b.reduce((s,x)=>s+x,0)/n; let c=0,va=0,vb=0; for(let i=0;i<n;i++){c+=(a[i]-ma)*(b[i]-mb);va+=(a[i]-ma)**2;vb+=(b[i]-mb)**2;} return c/Math.sqrt(va*vb); };
for (const ev of ["MXMOQ","MXTLQ"]) {
  const j = JSON.parse(readFileSync(`data/season-pull/2026/${ev}.json`, "utf8"));
  const rows: {teams:number[];value:number}[] = []; const robotLP: number[] = [];
  let swarmIfWe13 = 0, n13 = 0;
  for (const m of j.matches.filter((m:any)=>m.tournamentLevel==="QUALIFICATION")) {
    const s = j.scores.find((s:any)=>s.matchLevel==="QUALIFICATION"&&s.matchNumber===m.matchNumber);
    for (const c of ["Red","Blue"]) {
      const b = s.alliances.find((a:any)=>a.alliance===c);
      const t = m.teams.filter((x:any)=>x.station.startsWith(c)).sort((a:any,z:any)=>a.station.localeCompare(z.station)).map((x:any)=>x.teamNumber);
      rows.push({ teams: t, value: b.preFoulTotal });
      for (const k of [1,2]) {
        const lp = (b[`autoRobot${k}Leave`]?3:0)+(b[`autoRobot${k}Park`]?5:0)+(b[`teleopRobot${k}Park`]?5:0);
        robotLP.push(lp);
        n13++; if (lp >= 3) swarmIfWe13++; // partner = this robot; we'd bring 13
      }
    }
  }
  const opr = componentOpr(rows);
  const teams = [...opr.keys()].filter(t => hist.z[t] !== undefined);
  console.log(ev, "r(historyZ, npOPR) =", corr(teams.map(t=>hist.z[t]), teams.map(t=>opr.get(t)!)).toFixed(2), "n", teams.length, "of", opr.size);
  const dist = [0,3,5,8,10,13].map(v => `${v}:${(100*robotLP.filter(x=>x===v).length/robotLP.length).toFixed(0)}%`).join(" ");
  console.log("  per-robot LEAVE+PARK pts dist", dist, "| mean", (robotLP.reduce((s,x)=>s+x,0)/robotLP.length).toFixed(1));
  console.log("  P(SWARM | we bring 13) = P(partner >= 3) =", (100*swarmIfWe13/n13).toFixed(0)+"%", " P(partner>=8) =", (100*robotLP.filter(x=>x>=8).length/robotLP.length).toFixed(0)+"%");
}
