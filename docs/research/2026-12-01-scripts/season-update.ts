/**
 * BIOBUZZ season update (2026-12-01): same metrics as docs/research/2026-11-14-biobuzz-temporada.md
 * plus Mexico (MXMOQ, MXTLQ), 30311 at MXMOQ and the MXGUQ roster.
 * Run from repo root: node scripts/run-ts.mjs <this file> <scratchpad>
 */
import { readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { componentOpr, type OprRow } from "@/lib/component-opr";

const OUT = process.argv[2];
const DIR = join(process.cwd(), "data", "season-pull", "2026");
const hist = JSON.parse(readFileSync(join(process.cwd(), "lib/data/starting-history-2026.json"), "utf8"));
const roster = readFileSync(join(OUT, "mxguq-roster.tsv"), "utf8").trim().split("\n").map(l => { const [n, name, note] = l.split("\t"); return { team: +n, name, note }; });

type Al = Record<string, any>;
interface Row {
    ev: string; evType: string; level: "Q" | "P"; num: number; series: number; date: string; week: number;
    color: "Red" | "Blue"; teams: number[]; opp: number[]; b: Al; ob: Al; np: number; onp: number; win: number; rp?: number;
}

function isoWeek(d: Date) {
    const t = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()));
    const day = t.getUTCDay() || 7; t.setUTCDate(t.getUTCDate() + 4 - day);
    const y0 = new Date(Date.UTC(t.getUTCFullYear(), 0, 1));
    return Math.ceil(((+t - +y0) / 86400000 + 1) / 7);
}

const rows: Row[] = [];
const events: Record<string, any> = {};
for (const f of readdirSync(DIR)) {
    if (f.startsWith("_")) continue;
    const j = JSON.parse(readFileSync(join(DIR, f), "utf8"));
    if (!j.matches.length) continue;
    events[j.event.code] = j.event;
    const sc = new Map<string, any>();
    for (const s of j.scores) sc.set(`${s.matchLevel === "QUALIFICATION" ? "Q" : "P"}-${s.matchSeries}-${s.matchNumber}`, s);
    for (const m of j.matches) {
        if (!m.postResultTime) continue;
        const level = m.tournamentLevel === "QUALIFICATION" ? "Q" : "P";
        const s = sc.get(`${level}-${m.series}-${m.matchNumber}`);
        if (!s) continue;
        const date = m.actualStartTime ?? j.event.dateStart;
        for (const color of ["Red", "Blue"] as const) {
            const oc = color === "Red" ? "Blue" : "Red";
            const b = s.alliances.find((a: Al) => a.alliance === color), ob = s.alliances.find((a: Al) => a.alliance === oc);
            if (!b || !ob) continue;
            const st = (c: string) => m.teams.filter((t: any) => t.station?.startsWith(c)).sort((a: any, z: any) => a.station.localeCompare(z.station)).map((t: any) => t.teamNumber);
            const fin = color === "Red" ? m.scoreRedFinal : m.scoreBlueFinal, ofin = color === "Red" ? m.scoreBlueFinal : m.scoreRedFinal;
            rows.push({
                ev: j.event.code, evType: j.event.typeName, level, num: m.matchNumber, series: m.series, date, week: isoWeek(new Date(date)),
                color, teams: st(color), opp: st(oc), b, ob, np: b.preFoulTotal, onp: ob.preFoulTotal, win: fin > ofin ? 1 : fin === ofin ? 0.5 : 0,
            });
        }
    }
}
const Q = rows.filter(r => r.level === "Q"), P = rows.filter(r => r.level === "P");
const tips = (b: Al) => b.autoHiveTips + b.teleopHiveTips;
const pct = (a: number[], p: number) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.min(s.length - 1, Math.floor(p * s.length))] : NaN; };
const mean = (a: number[]) => a.reduce((s, x) => s + x, 0) / (a.length || 1);
const r1 = (x: number) => Math.round(x * 10) / 10, r0 = (x: number) => Math.round(x), pc = (x: number) => r1(100 * x);
const flowerEls = (b: Al) => b.teleopFlowerPoints > 0 ? 1 : 0;
const out: Record<string, any> = {};

// ── 1. Volume & weekly trend
out.volume = { events: new Set(rows.map(r => r.ev)).size, quals: Q.length / 2, playoffs: P.length / 2, rows: rows.length };
const weeks = [...new Set(Q.map(r => r.week))].sort((a, b) => a - b);
out.weekly = weeks.map(w => {
    const W = Q.filter(r => r.week === w);
    return { week: w, n: W.length / 2, np50: pct(W.map(r => r.np), .5), np90: pct(W.map(r => r.np), .9), tips: r1(mean(W.map(r => tips(r.b))) * 100) / 100,
        autoTip: pc(mean(W.map(r => r.b.autoHiveTips > 0 ? 1 : 0))), swarm: pc(mean(W.map(r => +r.b.swarmRP))), p1: pc(mean(W.map(r => +r.b.pollinator1RP))),
        p2: pc(mean(W.map(r => +r.b.pollinator2RP))), flower: pc(mean(W.map(flowerEls))), garden: r1(mean(W.map(r => r.b.teleopGardenPoints))) };
});

// ── 2. Composition: whole season vs since 15-nov
const since = (r: Row) => r.date >= "2026-11-15";
function comp(R: Row[]) {
    const c: Record<string, number> = {
        "TIPS teleop": mean(R.map(r => r.b.teleopHiveTips * 20)), "PARK final": mean(R.map(r => r.b.teleopParkPoints)), "TIPS auto": mean(R.map(r => r.b.autoHivePoints)),
        "CELL al final": mean(R.map(r => r.b.teleopHivePoints - r.b.teleopHiveTips * 20)), "PARK auto": mean(R.map(r => r.b.autoParkPoints)), LEAVE: mean(R.map(r => r.b.autoLeavePoints)),
        GARDEN: mean(R.map(r => r.b.teleopGardenPoints)), FLOWER: mean(R.map(r => r.b.teleopFlowerPoints)),
    };
    const tot = Object.values(c).reduce((s, x) => s + x, 0);
    return Object.fromEntries(Object.entries(c).map(([k, v]) => [k, { pts: r1(v), pct: pc(v / tot) }]));
}
out.composition = { season: comp(Q), sinceNov15: comp(Q.filter(since)), npTot: r1(mean(Q.map(r => r.np))), npRecent: r1(mean(Q.filter(since).map(r => r.np))) };
const Qr = Q.filter(since), Pr = P.filter(since);
out.recentDist = { np50: pct(Qr.map(r => r.np), .5), np90: pct(Qr.map(r => r.np), .9), max: Math.max(...Qr.map(r => r.np)),
    playoffNp50: pct(Pr.map(r => r.np), .5), playoffTips: r1(mean(Pr.map(r => tips(r.b))) * 10) / 10,
    tipsDist: [0, 1, 2, 3].map(k => pc(mean(Qr.map(r => tips(r.b) === k ? 1 : 0)))).concat(pc(mean(Qr.map(r => tips(r.b) >= 4 ? 1 : 0)))) };

// ── 3. Win drivers (recent quals, decided matches)
const dec = Qr.filter(r => r.win !== 0.5);
const by = (f: (r: Row) => boolean) => { const R = dec.filter(f); return { n: R.length, win: pc(mean(R.map(r => r.win))) }; };
const ties = Qr.filter(r => tips(r.b) === tips(r.ob) && r.win === 1);
out.drivers = {
    tipPlus1: by(r => tips(r.b) - tips(r.ob) === 1), tipPlus2: by(r => tips(r.b) - tips(r.ob) >= 2), tipTie: pc(mean(Qr.map(r => tips(r.b) === tips(r.ob) ? 1 : 0))),
    tieWinnerMoreLeavePark: pc(mean(ties.map(r => (r.b.autoLeavePoints + r.b.autoParkPoints + r.b.teleopParkPoints) > (r.ob.autoLeavePoints + r.ob.autoParkPoints + r.ob.teleopParkPoints) ? 1 : 0))),
    tieMeanLeaveParkMargin: r1(mean(ties.map(r => (r.b.autoLeavePoints + r.b.autoParkPoints + r.b.teleopParkPoints) - (r.ob.autoLeavePoints + r.ob.autoParkPoints + r.ob.teleopParkPoints)))),
    autoTip: { rate: pc(mean(Qr.map(r => r.b.autoHiveTips > 0 ? 1 : 0))), winWith: by(r => r.b.autoHiveTips > 0).win, winWithout: by(r => r.b.autoHiveTips === 0).win,
        p1With: pc(mean(Qr.filter(r => r.b.autoHiveTips > 0).map(r => +r.b.pollinator1RP))), p1Without: pc(mean(Qr.filter(r => r.b.autoHiveTips === 0).map(r => +r.b.pollinator1RP))),
        twoAutoTips: pc(mean(Qr.map(r => r.b.autoHiveTips >= 2 ? 1 : 0))) },
    flower: { usedPct: pc(mean(Qr.map(flowerEls))), ptsWhenUsed: r1(mean(Qr.filter(r => r.b.teleopFlowerPoints > 0).map(r => r.b.teleopFlowerPoints))),
        winWhenUsed: pc(mean(dec.filter(r => r.b.teleopFlowerPoints > 0).map(r => r.win))), playoffUsed: pc(mean(Pr.map(flowerEls))) },
    swarmFailNoLeave: pc(mean(Qr.filter(r => !r.b.swarmRP).map(r => (!r.b.autoRobot1Leave || !r.b.autoRobot2Leave) ? 1 : 0))),
    swarmFailNoEndPark: pc(mean(Qr.filter(r => !r.b.swarmRP).map(r => (!r.b.teleopRobot1Park || !r.b.teleopRobot2Park) ? 1 : 0))),
    foulsDecide: pc(mean(dec.map(r => (r.win === 1) !== (r.np > r.onp) && r.np !== r.onp ? 1 : 0))),
    majorPerAl: r1(mean(Qr.map(r => r.b.majorFouls)) * 100) / 100,
};

// ── 4. Per-event OPR + per-robot exact reliability
interface TeamEv { team: number; ev: string; date: string; evType: string; n: number; npOpr: number; tipsOpr: number; autoOpr: number; leave: number; parkA: number; parkE: number; rank?: number; rs?: number }
const teamEv: TeamEv[] = [];
const byEv = new Map<string, Row[]>();
for (const r of Q) { if (!byEv.has(r.ev)) byEv.set(r.ev, []); byEv.get(r.ev)!.push(r); }
for (const [ev, R] of byEv) {
    const mk = (f: (r: Row) => number): OprRow[] => R.map(r => ({ teams: r.teams, value: f(r) }));
    const np = componentOpr(mk(r => r.np)), tp = componentOpr(mk(r => tips(r.b))), au = componentOpr(mk(r => r.b.autoPoints));
    const rel = new Map<number, { n: number; l: number; pa: number; pe: number }>();
    for (const r of R) r.teams.forEach((t, i) => {
        const k = i + 1, x = rel.get(t) ?? { n: 0, l: 0, pa: 0, pe: 0 };
        x.n++; x.l += +r.b[`autoRobot${k}Leave`]; x.pa += +r.b[`autoRobot${k}Park`]; x.pe += +r.b[`teleopRobot${k}Park`]; rel.set(t, x);
    });
    for (const [t, x] of rel) teamEv.push({ team: t, ev, date: R[0].date, evType: R[0].evType, n: x.n, npOpr: np.get(t)!, tipsOpr: tp.get(t)!, autoOpr: au.get(t)!, leave: x.l / x.n, parkA: x.pa / x.n, parkE: x.pe / x.n });
}
// season-level per team: latest event with ≥5 quals
const latest = new Map<number, TeamEv>();
for (const te of teamEv) if (te.n >= 5) { const p = latest.get(te.team); if (!p || te.date > p.date) latest.set(te.team, te); }
const L = [...latest.values()];
const npSorted = L.map(x => x.npOpr).sort((a, b) => b - a);
const pctRank = (v: number) => npSorted.filter(x => x > v).length / npSorted.length; // fraction above
out.robotTargets = [0.01, 0.05, 0.10, 0.25, 0.5].map(p => {
    const thr = npSorted[Math.floor(p * npSorted.length)];
    const band = L.filter(x => x.npOpr >= thr && (p === 0.01 || x.npOpr < npSorted[Math.floor((p === 0.05 ? 0.01 : p === 0.10 ? 0.05 : p === 0.25 ? 0.10 : 0.25) * npSorted.length)]));
    return { top: p, npOpr: r1(thr), tipsOpr: r1(mean(band.map(x => x.tipsOpr)) * 10) / 10, leave: pc(mean(band.map(x => x.leave))), parkE: pc(mean(band.map(x => x.parkE))), n: band.length };
});
out.robotReliability = { robots: L.length, leave: pc(mean(L.map(x => x.leave))), parkA: pc(mean(L.map(x => x.parkA))), parkE: pc(mean(L.map(x => x.parkE))),
    leave100: pc(mean(L.map(x => x.leave === 1 ? 1 : 0))), leaveUnder50: pc(mean(L.map(x => x.leave < 0.5 ? 1 : 0))) };

// ── 5. Qualifier top-4 thresholds (needs rankings: RS = avg RP; compute RP from breakdown)
const rpOf = (r: Row) => (r.win === 1 ? 3 : r.win === 0.5 ? 1 : 0) + +r.b.swarmRP + +r.b.pollinator1RP + +r.b.pollinator2RP;
function standings(R: Row[]) {
    const m = new Map<number, { rp: number; n: number; np: number; tips: number }>();
    for (const r of R) for (const t of r.teams) { const x = m.get(t) ?? { rp: 0, n: 0, np: 0, tips: 0 }; x.rp += rpOf(r); x.n++; x.np += r.np; x.tips += tips(r.b); m.set(t, x); }
    return [...m.entries()].map(([t, x]) => ({ team: t, rs: x.rp / x.n, np: x.np / x.n, tips: x.tips / x.n, n: x.n })).sort((a, b) => b.rs - a.rs || b.np - a.np || b.tips - a.tips);
}
const qualifierEvs = [...byEv.keys()].filter(e => /Qualifier|Championship/i.test(events[e].typeName) && byEv.get(e)!.length >= 40);
const recentQualifiers = qualifierEvs.filter(e => events[e].dateStart >= "2026-11-15");
const th = (evs: string[]) => {
    const s = evs.map(e => standings(byEv.get(e)!));
    const ok = s.filter(x => x.length >= 12);
    return { events: ok.length, teamsMedian: pct(ok.map(x => x.length), .5), rs4: r1(pct(ok.map(x => x[3].rs), .5) * 100) / 100, rs4lo: r1(pct(ok.map(x => x[3].rs), .1) * 100) / 100,
        rs4hi: r1(pct(ok.map(x => x[3].rs), .9) * 100) / 100, rs8: r1(pct(ok.map(x => x[7].rs), .5) * 100) / 100,
        top4Tips: r1(mean(ok.flatMap(x => x.slice(0, 4).map(y => y.tips))) * 10) / 10, top4Np: r0(mean(ok.flatMap(x => x.slice(0, 4).map(y => y.np)))),
        eventNp: r0(mean(ok.map(x => mean(x.map(y => y.np))))) };
};
out.top4 = { allQualifiers: th(qualifierEvs), sinceNov15: th(recentQualifiers) };
const rpAll = Qr.map(rpOf);
out.rpMean = { recent: r1(mean(rpAll) * 100) / 100, win: r1(mean(Qr.map(r => r.win === 1 ? 3 : r.win === 0.5 ? 1 : 0)) * 100) / 100, swarm: r1(mean(Qr.map(r => +r.b.swarmRP)) * 100) / 100,
    poll: r1(mean(Qr.map(r => +r.b.pollinator1RP + +r.b.pollinator2RP)) * 100) / 100 };

// ── 6. Mexico events vs comparable world qualifiers (same weekend)
const mx = ["MXMOQ", "MXTLQ"].filter(e => byEv.has(e));
const sameWeek = recentQualifiers.filter(e => !e.startsWith("MX") && isoWeek(new Date(events[e].dateStart)) === 48);
const lvl = (R: Row[]) => ({ n: R.length / 2, np50: pct(R.map(r => r.np), .5), np90: pct(R.map(r => r.np), .9), tips: r1(mean(R.map(r => tips(r.b))) * 100) / 100, autoTip: pc(mean(R.map(r => r.b.autoHiveTips > 0 ? 1 : 0))),
    swarm: pc(mean(R.map(r => +r.b.swarmRP))), p1: pc(mean(R.map(r => +r.b.pollinator1RP))), leave: pc(mean(R.flatMap(r => [+r.b.autoRobot1Leave, +r.b.autoRobot2Leave]))),
    parkE: pc(mean(R.flatMap(r => [+r.b.teleopRobot1Park, +r.b.teleopRobot2Park]))), majors: r1(mean(R.map(r => r.b.majorFouls)) * 100) / 100, flower: pc(mean(R.map(flowerEls))) });
out.mexico = Object.fromEntries(mx.map(e => [e, { ...lvl(byEv.get(e)!), playoff: lvl(P.filter(r => r.ev === e)), standings: standings(byEv.get(e)!).map((x, i) => ({ rank: i + 1, ...x, rs: r1(x.rs * 100) / 100, np: r1(x.np), tips: r1(x.tips * 10) / 10 })) }]));
out.sameWeekWorld = { events: sameWeek.length, ...lvl(Q.filter(r => sameWeek.includes(r.ev))) };

// ── 7. 30311 at MXMOQ, match by match
const US = 30311;
out.us = {
    quals: Q.filter(r => r.teams.includes(US)).sort((a, b) => a.num - b.num).map(r => {
        const k = r.teams.indexOf(US) + 1;
        return { m: `Q${r.num}`, color: r.color, partner: r.teams.find(t => t !== US), opp: r.opp.join("+"), np: r.np, onp: r.onp, res: r.win === 1 ? "W" : r.win === 0 ? "L" : "T",
            tips: `${r.b.autoHiveTips}+${r.b.teleopHiveTips}`, oppTips: tips(r.ob), leave: r.b[`autoRobot${k}Leave`], parkA: r.b[`autoRobot${k}Park`], parkE: r.b[`teleopRobot${k}Park`],
            cell: r.b.teleopHivePoints - r.b.teleopHiveTips * 20, garden: r.b.teleopGardenPoints, swarm: r.b.swarmRP, rp: rpOf(r), fouls: `${r.b.minorFouls}m/${r.b.majorFouls}M` };
    }),
    playoffs: P.filter(r => r.teams.includes(US)).map(r => ({ series: r.series, m: r.num, color: r.color, partner: r.teams.filter(t => t !== US), opp: r.opp.join("+"), np: r.np, onp: r.onp, res: r.win === 1 ? "W" : r.win === 0 ? "L" : "T", tips: tips(r.b), oppTips: tips(r.ob) })),
    teamEv: teamEv.filter(t => t.team === US).map(t => ({ ...t, worldTopPct: pc(pctRank(t.npOpr)) })),
};

// ── 8. MXGUQ roster scouting
out.mxguq = roster.map(({ team, name, note }) => {
    const evs = teamEv.filter(t => t.team === team).sort((a, b) => a.date.localeCompare(b.date));
    const last = evs[evs.length - 1];
    const st = last ? standings(byEv.get(last.ev)!).findIndex(x => x.team === team) + 1 : null;
    return { team, name, note, events: evs.map(e => e.ev).join(","), rank: st, of: last ? standings(byEv.get(last.ev)!).length : null,
        npOpr: last ? r1(last.npOpr) : null, tipsOpr: last ? r1(last.tipsOpr * 100) / 100 : null, autoOpr: last ? r1(last.autoOpr) : null,
        leave: last ? pc(last.leave) : null, parkA: last ? pc(last.parkA) : null, parkE: last ? pc(last.parkE) : null,
        worldTopPct: last ? pc(pctRank(last.npOpr)) : null, historyZ: hist.z?.[team] ?? hist.z?.[String(team)] ?? null };
}).sort((a, b) => (b.npOpr ?? -99) - (a.npOpr ?? -99));
out.histInfo = { rookieAbove: hist.rookieAbove, seasonMeanRobot: hist.seasonMeanRobot };

writeFileSync(join(OUT, "season-update.json"), JSON.stringify(out, null, 1));
const { mexico, ...rest } = out;
console.log(JSON.stringify(rest, null, 0).slice(0, 200));
console.log("ok");
