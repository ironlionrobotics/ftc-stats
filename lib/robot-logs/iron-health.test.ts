import { describe, expect, it } from "vitest";
import {
    chartSeries, filterRuns, findingCounts, IronHealthError, motorFindings, motorSeries, motorSummaries,
    parseIronHealth, robotFaultCounts, systemOf, systemSummaries, totals, type IronRun,
} from "./iron-health";

function run(over: Partial<IronRun>): IronRun {
    return {
        id: "r", time: "2026-12-07 10:00:00", date: "2026-12-07", opmode: "MainTeleOp", kind: "teleop",
        durationS: 120, loopAvgMs: 20, loopMaxMs: 80, batteryStartV: 12.6, batteryMinV: 9.5, sagV: 3.1,
        pollenShots: 10, indexerJamStops: 0, indexerUnjams: 0, pinpointFaultReads: 0, odometryEndMode: "",
        robotFaults: {}, short: false, status: "OK", findings: [], ...over,
    };
}

const fail = { code: "brownout", severity: "FAIL" as const, device: "battery", value: 7.2, atS: 3, durationS: 0.3, detail: "", hint: "battery" };
const warn = { code: "indexerJam", severity: "WARN" as const, device: "indexer", value: null, atS: 5, durationS: 1, detail: "", hint: "jam" };

describe("parseIronHealth", () => {
    it("accepts a report and sorts the runs by time", () => {
        const text = JSON.stringify({ tool: "iron-health", analysisVersion: 1, generatedAt: "x", runs: [
            run({ id: "b", time: "2026-12-07 11:00:00" }), run({ id: "a", time: "2026-12-07 09:00:00" })] });
        expect(parseIronHealth(text).runs.map(r => r.id)).toEqual(["a", "b"]);
    });

    it("rejects other JSON, newer versions and empty reports", () => {
        const code = (text: string) => { try { parseIronHealth(text); } catch (e) { return (e as IronHealthError).code; } };
        expect(code("{")).toBe("notJson");
        expect(code(JSON.stringify({ runs: [] }))).toBe("notIronHealth");
        expect(code(JSON.stringify({ tool: "iron-health", analysisVersion: 99, runs: [run({})] }))).toBe("newerVersion");
        expect(code(JSON.stringify({ tool: "iron-health", analysisVersion: 1, runs: [] }))).toBe("noRuns");
    });
});

describe("aggregations", () => {
    const runs = [
        run({ id: "1", status: "FAIL", findings: [fail, warn], robotFaults: { LIMELIGHT_NO_FRAMES: 2 }, kind: "auto", opmode: "Auto" }),
        run({ id: "2", status: "WARN", findings: [warn, warn], date: "2026-12-06", batteryMinV: 9.0 }),
        run({ id: "3", status: "OK", pollenShots: 4 }),
        run({ id: "4", status: "SHORT", short: true, findings: [fail], robotFaults: { BATTERY_LOW: 1 } }),
    ];

    it("totals skip the short STOP runs", () => {
        const t = totals(runs);
        expect([t.runs, t.ok, t.warn, t.fail, t.shots]).toEqual([3, 1, 1, 1, 24]);
        expect(t.vMinMedian).toBe(9.5);
    });

    it("counts each finding once per run, keeping the worst severity", () => {
        expect(findingCounts(runs)).toEqual([
            { code: "indexerJam", severity: "WARN", runs: 2, hint: "jam" },
            { code: "brownout", severity: "FAIL", runs: 1, hint: "battery" },
        ]);
        expect(robotFaultCounts(runs)).toEqual([{ fault: "LIMELIGHT_NO_FRAMES", runs: 1, count: 2 }]);
    });

    it("filters by date, kind, finding and short runs", () => {
        expect(filterRuns(runs, { from: "2026-12-07" }).map(r => r.id)).toEqual(["1", "3"]);
        expect(filterRuns(runs, { kind: "auto" }).map(r => r.id)).toEqual(["1"]);
        expect(filterRuns(runs, { code: "indexerJam" }).map(r => r.id)).toEqual(["1", "2"]);
        expect(filterRuns(runs, { includeShort: true })).toHaveLength(4);
        expect(chartSeries(runs)).toHaveLength(3);
    });
});

describe("per system and per motor", () => {
    const motor = (p95: number, moved = true, loaded = 3) => ({ steadyA: null, peakA: p95 + 2, meanA: p95 / 2, p95A: p95, encoderMoved: moved, loadedS: loaded });
    const runs = [
        run({ id: "1", motor: { motors: { intake: motor(2), fl: motor(2.5) } } }),
        run({ id: "2", motor: { motors: { intake: motor(2), fl: motor(2.5, false, 4) } },
            findings: [{ ...warn, code: "sustainedCurrent", device: "intake" }, { ...warn, code: "encoderLost", severity: "FAIL", device: "fl" }] }),
        run({ id: "3", motor: { motors: { intake: motor(4), fl: motor(2.5) } } }),
    ];

    it("maps devices to systems", () => {
        expect(["battery", "bl", "shooter_n", "flywheel P", "drive_encoder", "indexer", "robot", "shooter_slow_pollen"].map(systemOf))
            .toEqual(["battery", "drive", "flywheel", "flywheel", "drive", "indexer", "robot", "flywheel"]);
    });

    it("counts runs per system with their worst severity", () => {
        const s = Object.fromEntries(systemSummaries(runs).map(x => [x.system, x]));
        expect([s.drive.status, s.drive.failRuns, s.intake.status, s.intake.warnRuns, s.battery.status]).toEqual(["FAIL", 1, "WARN", 1, "OK"]);
        expect(s.intake.metric).toBe(2);
    });

    it("summarizes each motor and flags a high last run", () => {
        const m = Object.fromEntries(motorSummaries(runs, { intake: "intake", fl: "drive FL", br: "drive BR" }).map(x => [x.motor, x]));
        expect(Object.keys(m)).toEqual(["intake", "fl"]);
        expect([m.intake.p95Median, m.intake.p95Last, m.intake.lastIsHigh, m.intake.sustained]).toEqual([2, 4, true, 1]);
        expect([m.fl.encoderStillRuns, m.fl.findings, m.fl.peakMax]).toEqual([1, 1, 4.5]);
        expect(motorSeries(runs, "intake").map(r => r.p95)).toEqual([2, 2, 4]);
        expect(motorFindings(runs, "fl").map(x => x.run.id)).toEqual(["2"]);
    });
});
