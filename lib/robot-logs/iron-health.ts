/**
 * Iron Health report (FTC 30311): the `iron-health.json` written by the team's laptop
 * script `scripts/iron_health/iron_health.py` (BIOBUZZ repo). The script reads every log
 * the robot wrote (match summary, motor, shooter, shot and pose logs), so one file covers
 * a whole practice day or event; it is opened here IN THE BROWSER ONLY (never uploaded).
 *
 * Pure: parse / validate the JSON and the aggregations the report view shows.
 */

export type IronStatus = "OK" | "WARN" | "FAIL" | "SHORT";
export type IronSeverity = "WARN" | "FAIL";

export interface IronFinding {
    code: string;
    severity: IronSeverity;
    device: string;
    value: number | null;
    atS: number | null;
    durationS: number | null;
    detail: string;
    hint: string;
}

export interface IronMotor {
    steadyA: number | null;
    steadyTps?: number | null;
    peakA: number | null;
    meanA: number | null;
    p95A: number | null;
    encoderMoved: boolean;
    loadedS: number | null;
}

export interface IronRun {
    id: string;
    time: string;
    date: string;
    opmode: string;
    kind: "auto" | "teleop" | "other";
    durationS: number | null;
    loopAvgMs: number | null;
    loopMaxMs: number | null;
    batteryStartV: number | null;
    batteryMinV: number | null;
    sagV?: number | null;
    pollenShots: number;
    indexerJamStops: number;
    indexerUnjams: number;
    pinpointFaultReads: number;
    odometryEndMode: string;
    robotFaults: Record<string, number>;
    short: boolean;
    status: IronStatus;
    findings: IronFinding[];
    motor?: { vMin?: number; lowVoltageS?: number; motors: Record<string, IronMotor> } | null;
    shooter?: { tagPct: number | null; tagPctFiring: number | null; firingS: number | null; jamS: number | null } | null;
    shot?: { shots: number; recoveryMedS: number | null; recoveryP90S: number | null; dropMedRpm: number | null } | null;
    pose?: { pinpointHzMed: number | null } | null;
}

export interface IronReport {
    tool: "iron-health";
    analysisVersion: number;
    generatedAt: string;
    thresholds: Record<string, unknown>;
    motorNames: Record<string, string>;
    runs: IronRun[];
}

export class IronHealthError extends Error {
    constructor(public code: "notJson" | "notIronHealth" | "newerVersion" | "noRuns") {
        super(code);
    }
}

/** Highest report version this view understands. */
export const IRON_HEALTH_VERSION = 1;

/** JSON text → report. Throws IronHealthError (codes for i18n). */
export function parseIronHealth(text: string): IronReport {
    let data: unknown;
    try {
        data = JSON.parse(text);
    } catch {
        throw new IronHealthError("notJson");
    }
    const d = data as Partial<IronReport> | null;
    if (!d || typeof d !== "object" || d.tool !== "iron-health" || !Array.isArray(d.runs)) {
        throw new IronHealthError("notIronHealth");
    }
    if (typeof d.analysisVersion !== "number" || d.analysisVersion > IRON_HEALTH_VERSION) {
        throw new IronHealthError("newerVersion");
    }
    const runs = d.runs.filter((r): r is IronRun =>
        !!r && typeof r === "object" && typeof r.id === "string" && typeof r.time === "string"
        && typeof r.opmode === "string" && Array.isArray(r.findings ?? []));
    if (!runs.length) throw new IronHealthError("noRuns");
    runs.sort((a, b) => a.time.localeCompare(b.time));
    return {
        tool: "iron-health",
        analysisVersion: d.analysisVersion,
        generatedAt: String(d.generatedAt ?? ""),
        thresholds: d.thresholds ?? {},
        motorNames: d.motorNames ?? {},
        runs: runs.map(r => ({ ...r, findings: r.findings ?? [], robotFaults: r.robotFaults ?? {} })),
    };
}

export interface IronFilter {
    from?: string;
    to?: string;
    kind?: "" | "auto" | "teleop";
    opmode?: string;
    status?: "" | IronStatus;
    code?: string | null;
    /** Only runs with a finding in this system. */
    system?: IronSystem | null;
    includeShort?: boolean;
}

export function filterRuns(runs: IronRun[], f: IronFilter): IronRun[] {
    return runs.filter(r =>
        (!f.from || r.date >= f.from) && (!f.to || r.date <= f.to)
        && (!f.kind || r.kind === f.kind) && (!f.opmode || r.opmode === f.opmode)
        && (!f.status || r.status === f.status) && (f.includeShort || !r.short)
        && (!f.code || r.findings.some(x => x.code === f.code))
        && (!f.system || r.findings.some(x => systemOf(x.device) === f.system)));
}

export interface IronTotals {
    runs: number;
    ok: number;
    warn: number;
    fail: number;
    shots: number;
    vMinMedian: number | null;
    sagMedian: number | null;
    recoveryMedian: number | null;
}

function median(xs: (number | null | undefined)[]): number | null {
    const s = xs.filter((x): x is number => typeof x === "number" && Number.isFinite(x)).sort((a, b) => a - b);
    if (!s.length) return null;
    const m = Math.floor(s.length / 2);
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

/** Counters for the tiles; short (STOP) runs are left out. */
export function totals(runs: IronRun[]): IronTotals {
    const real = runs.filter(r => !r.short);
    return {
        runs: real.length,
        ok: real.filter(r => r.status === "OK").length,
        warn: real.filter(r => r.status === "WARN").length,
        fail: real.filter(r => r.status === "FAIL").length,
        shots: real.reduce((a, r) => a + (r.pollenShots || 0), 0),
        vMinMedian: median(real.map(r => r.batteryMinV)),
        sagMedian: median(real.map(r => r.sagV)),
        recoveryMedian: median(real.map(r => r.shot?.recoveryMedS)),
    };
}

/** Runs affected by each finding code, most frequent first, with its worst severity. */
export function findingCounts(runs: IronRun[]): { code: string; severity: IronSeverity; runs: number; hint: string }[] {
    const map = new Map<string, { severity: IronSeverity; runs: number; hint: string }>();
    for (const r of runs) {
        if (r.short) continue;
        const seen = new Set<string>();
        for (const f of r.findings) {
            const cur = map.get(f.code) ?? { severity: f.severity, runs: 0, hint: f.hint };
            if (f.severity === "FAIL") cur.severity = "FAIL";
            if (!seen.has(f.code)) { cur.runs++; seen.add(f.code); }
            map.set(f.code, cur);
        }
    }
    return [...map.entries()].map(([code, v]) => ({ code, ...v })).sort((a, b) => b.runs - a.runs);
}

/** Faults raised on the robot (RobotHealth `health_faults`): runs affected and total count. */
export function robotFaultCounts(runs: IronRun[]): { fault: string; runs: number; count: number }[] {
    const map = new Map<string, { runs: number; count: number }>();
    for (const r of runs) {
        if (r.short) continue;
        for (const [fault, n] of Object.entries(r.robotFaults)) {
            const cur = map.get(fault) ?? { runs: 0, count: 0 };
            cur.runs++;
            cur.count += n;
            map.set(fault, cur);
        }
    }
    return [...map.entries()].map(([fault, v]) => ({ fault, ...v })).sort((a, b) => b.runs - a.runs);
}

/** One chart row per run (short runs left out). */
export function chartSeries(runs: IronRun[]) {
    return runs.filter(r => !r.short).map((r, i) => ({
        n: i + 1,
        time: r.time,
        opmode: r.opmode,
        startV: r.batteryStartV,
        minV: r.batteryMinV,
        steadyP: r.motor?.motors?.shooter_p?.steadyA ?? null,
        steadyN: r.motor?.motors?.shooter_n?.steadyA ?? null,
        loopAvg: r.loopAvgMs,
        loopMax: r.loopMaxMs,
        tagPct: r.shooter?.tagPctFiring ?? null,
        recovery: r.shot?.recoveryMedS ?? null,
    }));
}

// ---------------- Per system / per motor ----------------

export type IronSystem = "battery" | "drive" | "flywheel" | "intake" | "indexer" | "limelight" | "pinpoint" | "robot";
export const IRON_SYSTEMS: IronSystem[] = ["battery", "drive", "flywheel", "intake", "indexer", "limelight", "pinpoint", "robot"];
const DRIVE = ["fl", "fr", "bl", "br"];

/** System a finding's device belongs to (robot faults come lowercased, e.g. "drive_encoder"). */
export function systemOf(device: string): IronSystem {
    const d = (device || "").toLowerCase();
    if (d.startsWith("battery")) return "battery";
    if (DRIVE.includes(d) || d.startsWith("drive")) return "drive";
    if (d.startsWith("shooter") || d.startsWith("flywheel")) return "flywheel";
    if (d.startsWith("intake")) return "intake";
    if (d.startsWith("indexer")) return "indexer";
    if (d.startsWith("limelight")) return "limelight";
    if (d.startsWith("pinpoint")) return "pinpoint";
    return "robot";
}

const motorVal = (r: IronRun, m: string, k: keyof IronMotor): number | null => {
    const v = r.motor?.motors?.[m]?.[k];
    return typeof v === "number" && Number.isFinite(v) ? v : null;
};

export interface IronSystemSummary {
    system: IronSystem;
    status: "OK" | IronSeverity;
    failRuns: number;
    warnRuns: number;
    top: { code: string; runs: number }[];
    /** Key number of the system (see `metricOf`); null without data. */
    metric: number | null;
    /** Second number when the system has two (flywheel N). */
    metric2: number | null;
}

/**
 * One card per system: runs with FAIL / WARN findings in it, its top findings and its key
 * number (battery: median Vmin V; drive: median wheel p95 A; flywheel: median steady A P / N;
 * intake: median p95 A; indexer: jam stops; limelight: median tags % while firing;
 * pinpoint: median Hz in autos; robot: median loop avg ms). Short runs are left out.
 */
export function systemSummaries(runs: IronRun[]): IronSystemSummary[] {
    const real = runs.filter(r => !r.short);
    const metric: Record<IronSystem, [number | null, number | null]> = {
        battery: [median(real.map(r => r.batteryMinV)), null],
        drive: [median(real.flatMap(r => DRIVE.map(m => motorVal(r, m, "p95A")))), null],
        flywheel: [median(real.map(r => motorVal(r, "shooter_p", "steadyA"))), median(real.map(r => motorVal(r, "shooter_n", "steadyA")))],
        intake: [median(real.map(r => motorVal(r, "intake", "p95A"))), null],
        indexer: [real.reduce((a, r) => a + (r.indexerJamStops || 0), 0), null],
        limelight: [median(real.map(r => r.shooter?.tagPctFiring)), null],
        pinpoint: [median(real.filter(r => r.kind === "auto").map(r => r.pose?.pinpointHzMed)), null],
        robot: [median(real.map(r => r.loopAvgMs)), null],
    };
    return IRON_SYSTEMS.map(system => {
        let failRuns = 0, warnRuns = 0;
        const codes = new Map<string, number>();
        for (const r of real) {
            const fs = r.findings.filter(f => systemOf(f.device) === system);
            if (!fs.length) continue;
            if (fs.some(f => f.severity === "FAIL")) failRuns++; else warnRuns++;
            for (const c of new Set(fs.map(f => f.code))) codes.set(c, (codes.get(c) ?? 0) + 1);
        }
        const top = [...codes.entries()].map(([code, n]) => ({ code, runs: n })).sort((a, b) => b.runs - a.runs).slice(0, 3);
        return {
            system, failRuns, warnRuns, top,
            status: failRuns ? "FAIL" : warnRuns ? "WARN" : "OK",
            metric: metric[system][0], metric2: metric[system][1],
        };
    });
}

export interface IronMotorSummary {
    motor: string;
    runs: number;
    p95Median: number | null;
    p95Last: number | null;
    /** The last run's p95 is more than 30 % over the median. */
    lastIsHigh: boolean;
    peakMax: number | null;
    steadyMedian: number | null;
    /** Runs where the motor drew current for >= 1 s and its encoder never changed. */
    encoderStillRuns: number;
    sustained: number;
    findings: number;
}

export function motorSummaries(runs: IronRun[], motorNames: Record<string, string>): IronMotorSummary[] {
    const real = runs.filter(r => !r.short && r.motor?.motors);
    const last = real[real.length - 1];
    return Object.keys(motorNames).map(m => {
        const data = real.filter(r => motorVal(r, m, "p95A") !== null);
        const fs = runs.filter(r => !r.short).flatMap(r => r.findings.filter(f => f.device === m));
        const p95Median = median(data.map(r => motorVal(r, m, "p95A")));
        const p95Last = last ? motorVal(last, m, "p95A") : null;
        const peaks = data.map(r => motorVal(r, m, "peakA")).filter((x): x is number => x !== null);
        return {
            motor: m,
            runs: data.length,
            p95Median,
            p95Last,
            lastIsHigh: p95Median !== null && p95Last !== null && p95Last > p95Median * 1.3,
            peakMax: peaks.length ? Math.max(...peaks) : null,
            steadyMedian: median(data.map(r => motorVal(r, m, "steadyA"))),
            encoderStillRuns: data.filter(r => r.motor?.motors?.[m]?.encoderMoved === false && (motorVal(r, m, "loadedS") ?? 0) >= 1).length,
            sustained: fs.filter(f => f.code === "sustainedCurrent").length,
            findings: fs.length,
        };
    }).filter(s => s.runs > 0);
}

/** Chart rows for one motor: p95 / mean / peak / steady / loaded seconds per run. */
export function motorSeries(runs: IronRun[], motor: string) {
    return runs.filter(r => !r.short).map((r, i) => ({
        n: i + 1, time: r.time, opmode: r.opmode,
        p95: motorVal(r, motor, "p95A"), mean: motorVal(r, motor, "meanA"), peak: motorVal(r, motor, "peakA"),
        steady: motorVal(r, motor, "steadyA"), loaded: motorVal(r, motor, "loadedS"),
    }));
}

/** Findings of one motor, newest first, with their run. */
export function motorFindings(runs: IronRun[], motor: string): { run: IronRun; finding: IronFinding }[] {
    return runs.filter(r => !r.short).flatMap(run => run.findings.filter(f => f.device === motor).map(finding => ({ run, finding }))).reverse();
}
