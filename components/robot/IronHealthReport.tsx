"use client";

import { useMemo, useState } from "react";
import dynamic from "next/dynamic";
import { useTranslations } from "next-intl";
import clsx from "clsx";
import { FileJson, X } from "lucide-react";
import {
    chartSeries, filterRuns, findingCounts, IronHealthError, motorFindings, motorSeries, motorSummaries, parseIronHealth,
    robotFaultCounts, systemSummaries, totals,
    type IronFilter, type IronReport, type IronRun, type IronStatus, type IronSystem,
} from "@/lib/robot-logs/iron-health";

// Recharts only loads once a report is open.
const IronHealthCharts = dynamic(() => import("./IronHealthCharts"), { ssr: false });
const MotorCharts = dynamic(() => import("./IronHealthCharts").then(m => m.MotorCharts), { ssr: false });

/** Max size of an iron-health.json we accept (a season of runs is ~1-3 MB). */
const MAX_REPORT_BYTES = 25 * 1024 * 1024;

const STATUS_CLASS: Record<IronStatus, string> = {
    OK: "text-success", WARN: "text-warning", FAIL: "text-error", SHORT: "text-muted-foreground",
};

/**
 * Iron Health report (FTC 30311): opens the `iron-health.json` the team's laptop script
 * writes from ALL the robot logs (summary, motors, shooter, shots, Pinpoint). Read in the
 * browser only: nothing is uploaded.
 */
export default function IronHealthReport() {
    const t = useTranslations("RobotHealth");
    const [report, setReport] = useState<IronReport | null>(null);
    const [error, setError] = useState<string | null>(null);
    const [dragging, setDragging] = useState(false);

    const open = async (file: File | undefined) => {
        if (!file) return;
        setError(null);
        if (file.size > MAX_REPORT_BYTES) { setError(t("ironErrors.tooBig")); return; }
        try {
            setReport(parseIronHealth(await file.text()));
        } catch (e) {
            setError(t(`ironErrors.${e instanceof IronHealthError ? e.code : "notJson"}`));
        }
    };

    if (report) return <Report report={report} onClose={() => setReport(null)} />;
    return (
        <div className="space-y-3 rounded-2xl border border-border bg-card p-5">
            <h2 className="text-lg font-bold">{t("ironTitle")}</h2>
            <p className="text-sm">{t("ironIntro")}</p>
            <pre className="overflow-x-auto rounded-lg bg-muted p-3 text-xs">python3 scripts/iron_health/iron_health.py</pre>
            <label
                onDragOver={e => { e.preventDefault(); setDragging(true); }}
                onDragLeave={() => setDragging(false)}
                onDrop={e => { e.preventDefault(); setDragging(false); open(e.dataTransfer.files[0]); }}
                className={clsx("flex min-h-[120px] cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed p-6 text-center text-sm",
                    dragging ? "border-primary bg-primary/10" : "border-border")}>
                <FileJson className="text-primary" />
                <span className="font-semibold">{t("ironDrop")}</span>
                <span className="text-muted-foreground">{t("ironChoose")}</span>
                <input type="file" accept=".json,application/json" className="sr-only" onChange={e => open(e.target.files?.[0])} />
            </label>
            {error && <p role="alert" className="rounded-xl bg-error/10 p-3 text-sm text-error">{error}</p>}
            <p className="text-xs text-muted-foreground">{t("ironPrivacy")}</p>
        </div>
    );
}

function Report({ report, onClose }: { report: IronReport; onClose: () => void }) {
    const t = useTranslations("RobotHealth");
    const dates = useMemo(() => [...new Set(report.runs.map(r => r.date))].sort(), [report]);
    const opmodes = useMemo(() => [...new Set(report.runs.map(r => r.opmode))].sort(), [report]);
    const [filter, setFilter] = useState<IronFilter>({ from: dates[0], to: dates[dates.length - 1], kind: "", opmode: "", status: "", code: null, includeShort: false });
    const [selected, setSelected] = useState<string | null>(null);
    const [motor, setMotor] = useState<string | null>(null);

    const runs = useMemo(() => filterRuns(report.runs, filter), [report, filter]);
    const tot = useMemo(() => totals(runs), [runs]);
    const codes = useMemo(() => findingCounts(runs), [runs]);
    const faults = useMemo(() => robotFaultCounts(runs), [runs]);
    const series = useMemo(() => chartSeries(runs), [runs]);
    // Systems and motors follow the date / kind / OpMode / status filters, not the finding filters
    const base = useMemo(() => filterRuns(report.runs, { ...filter, code: null, system: null }), [report, filter]);
    const systems = useMemo(() => systemSummaries(base), [base]);
    const motors = useMemo(() => motorSummaries(base, report.motorNames), [base, report]);
    const run = report.runs.find(r => r.id === selected) ?? null;
    const set = (patch: Partial<IronFilter>) => setFilter(f => ({ ...f, ...patch }));
    const pct = (n: number) => (tot.runs ? `${Math.round((100 * n) / tot.runs)} %` : "–");
    const codeLabel = (code: string) => (t.has(`ironCodes.${code}`) ? t(`ironCodes.${code}`) : code);

    return (
        <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-sm text-muted-foreground">
                    {t("ironGenerated", { date: report.generatedAt, runs: report.runs.length, version: report.analysisVersion })}
                </p>
                <button type="button" onClick={onClose} className="inline-flex min-h-[44px] items-center gap-1 rounded-lg border border-border px-3 text-sm font-semibold">
                    <X size={16} /> {t("ironClose")}
                </button>
            </div>

            <div className="flex flex-wrap gap-2 text-sm">
                <Select label={t("ironFilters.from")} value={filter.from ?? ""} onChange={v => set({ from: v })} options={dates.map(d => [d, d])} />
                <Select label={t("ironFilters.to")} value={filter.to ?? ""} onChange={v => set({ to: v })} options={dates.map(d => [d, d])} />
                <Select label={t("ironFilters.kind")} value={filter.kind ?? ""} onChange={v => set({ kind: v as IronFilter["kind"] })}
                    options={[["", t("ironFilters.all")], ["auto", t("ironFilters.auto")], ["teleop", t("ironFilters.teleop")]]} />
                <Select label={t("ironFilters.opmode")} value={filter.opmode ?? ""} onChange={v => set({ opmode: v })}
                    options={[["", t("ironFilters.all")], ...opmodes.map(o => [o, o] as [string, string])]} />
                <Select label={t("ironFilters.status")} value={filter.status ?? ""} onChange={v => set({ status: v as IronFilter["status"] })}
                    options={[["", t("ironFilters.all")], ["FAIL", "FAIL"], ["WARN", "WARN"], ["OK", "OK"]]} />
                <label className="flex min-h-[44px] items-center gap-2">
                    <input type="checkbox" checked={!!filter.includeShort} onChange={e => set({ includeShort: e.target.checked })} />
                    {t("ironFilters.short")}
                </label>
            </div>

            <div className="grid grid-cols-2 gap-2 md:grid-cols-6">
                <Tile k={t("ironTiles.runs")} v={String(tot.runs)} />
                <Tile k={t("ironTiles.ok")} v={pct(tot.ok)} d={`OK ${tot.ok}`} cls="text-success" />
                <Tile k={t("ironTiles.warn")} v={pct(tot.warn)} d={`WARN ${tot.warn}`} cls="text-warning" />
                <Tile k={t("ironTiles.fail")} v={pct(tot.fail)} d={`FAIL ${tot.fail}`} cls="text-error" />
                <Tile k={t("ironTiles.vmin")} v={tot.vMinMedian === null ? "–" : `${tot.vMinMedian.toFixed(2)} V`}
                    d={tot.sagMedian === null ? undefined : t("ironTiles.sag", { v: tot.sagMedian.toFixed(2) })} />
                <Tile k={t("ironTiles.shots")} v={String(tot.shots)}
                    d={tot.recoveryMedian === null ? undefined : t("ironTiles.recovery", { s: tot.recoveryMedian.toFixed(2) })} />
            </div>

            <section className="space-y-2">
                <h2 className="font-bold">{t("ironSystems.title")}</h2>
                <p className="text-xs text-muted-foreground">{t("ironSystems.note")}</p>
                <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 md:grid-cols-4">
                    {systems.map(s => (
                        <button key={s.system} type="button" onClick={() => set({ system: filter.system === s.system ? null : s.system })}
                            className={clsx("rounded-xl border bg-card p-3 text-left", filter.system === s.system ? "border-primary ring-2 ring-primary" : "border-border")}>
                            <div className="flex items-center gap-2"><span className="text-sm font-bold">{t(`ironSystems.names.${s.system}`)}</span>
                                <span className={clsx("text-xs font-bold", STATUS_CLASS[s.status])}>{s.status}</span></div>
                            <div className="text-xl font-bold tabular-nums">{systemMetric(s.system, s.metric, s.metric2)}</div>
                            <div className="text-xs text-muted-foreground">{t(`ironSystems.metric.${s.system}`)}</div>
                            <div className="mt-1 flex flex-wrap gap-2 text-xs"><span className="text-error">{s.failRuns} FAIL</span>
                                <span className="text-warning">{s.warnRuns} WARN</span></div>
                            <div className="mt-1 flex flex-wrap gap-1">
                                {s.top.map(x => <span key={x.code} className="rounded-full bg-muted px-2 py-0.5 text-xs text-muted-foreground">{codeLabel(x.code)} · {x.runs}</span>)}
                            </div>
                        </button>
                    ))}
                </div>
            </section>

            <section className="space-y-3 rounded-2xl border border-border bg-card p-4">
                <h2 className="font-bold">{t("ironMotor.title")}</h2>
                <p className="text-xs text-muted-foreground">{t("ironMotor.note")}</p>
                {motors.length === 0 ? <p className="text-sm text-muted-foreground">{t("ironMotor.empty")}</p> : (
                    <div className="overflow-x-auto">
                        <table className="w-full text-sm">
                            <thead className="text-left text-xs text-muted-foreground"><tr>
                                <th className="py-2">{t("ironMotor.motor")}</th><th className="text-right">{t("ironCols.runs")}</th>
                                <th className="text-right">{t("ironMotor.p95Median")}</th><th className="text-right">{t("ironMotor.p95Last")}</th>
                                <th className="hidden text-right md:table-cell">{t("ironMotor.peakMax")}</th><th className="text-right">{t("ironMotor.steady")}</th>
                                <th className="text-right">{t("ironMotor.encoderStill")}</th><th className="text-right">{t("ironMotor.sustained")}</th>
                                <th className="text-right">{t("ironCols.findings")}</th></tr></thead>
                            <tbody>{motors.map(m => (
                                <tr key={m.motor} onClick={() => setMotor(motor === m.motor ? null : m.motor)}
                                    className={clsx("cursor-pointer border-t border-border hover:bg-muted", motor === m.motor && "bg-muted")}>
                                    <td className="py-2 font-semibold">{report.motorNames[m.motor] ?? m.motor}</td>
                                    <td className="text-right tabular-nums">{m.runs}</td>
                                    <td className="text-right tabular-nums">{num(m.p95Median, 2)}</td>
                                    <td className={clsx("text-right tabular-nums", m.lastIsHigh && "font-bold text-warning")}>{num(m.p95Last, 2)}</td>
                                    <td className="hidden text-right tabular-nums md:table-cell">{num(m.peakMax, 2)}</td>
                                    <td className="text-right tabular-nums">{num(m.steadyMedian, 2)}</td>
                                    <td className={clsx("text-right tabular-nums", m.encoderStillRuns > 0 && "text-warning")}>{m.encoderStillRuns}</td>
                                    <td className={clsx("text-right tabular-nums", m.sustained > 0 && "text-warning")}>{m.sustained}</td>
                                    <td className="text-right tabular-nums">{m.findings}</td>
                                </tr>
                            ))}</tbody>
                        </table>
                    </div>
                )}
                {motor && (
                    <MotorDetail runs={base} motor={motor} name={report.motorNames[motor] ?? motor} codeLabel={codeLabel}
                        onRun={id => setSelected(id)} />
                )}
            </section>

            <IronHealthCharts rows={series} />

            <div className="grid gap-4 md:grid-cols-2">
                <section className="rounded-2xl border border-border bg-card p-4">
                    <h2 className="font-bold">{t("ironFindingsTitle")}</h2>
                    <p className="mb-2 text-xs text-muted-foreground">{t("ironFindingsNote")}</p>
                    {codes.length === 0 ? <p className="text-sm text-success">{t("ironFindingsEmpty")}</p> : (
                        <ul className="divide-y divide-border text-sm">
                            {codes.map(c => (
                                <li key={c.code}>
                                    <button type="button" onClick={() => set({ code: filter.code === c.code ? null : c.code })}
                                        className={clsx("flex min-h-[44px] w-full items-start gap-2 px-1 py-2 text-left", filter.code === c.code && "bg-muted")}>
                                        <span className={clsx("shrink-0 text-xs font-bold", STATUS_CLASS[c.severity])}>{c.severity}</span>
                                        <span className="flex-1"><span className="font-semibold">{codeLabel(c.code)}</span>
                                            <span className="block text-xs text-muted-foreground">{c.hint}</span></span>
                                        <span className="tabular-nums">{c.runs}</span>
                                    </button>
                                </li>
                            ))}
                        </ul>
                    )}
                </section>
                <section className="rounded-2xl border border-border bg-card p-4">
                    <h2 className="font-bold">{t("ironFaultsTitle")}</h2>
                    <p className="mb-2 text-xs text-muted-foreground">{t("ironFaultsNote")}</p>
                    {faults.length === 0 ? <p className="text-sm text-success">{t("ironFaultsEmpty")}</p> : (
                        <table className="w-full text-sm">
                            <thead><tr className="text-left text-xs text-muted-foreground"><th>{t("ironCols.fault")}</th>
                                <th className="text-right">{t("ironCols.runs")}</th><th className="text-right">{t("ironCols.times")}</th></tr></thead>
                            <tbody>{faults.map(f => (
                                <tr key={f.fault} className="border-t border-border"><td className="py-2">{f.fault}</td>
                                    <td className="text-right tabular-nums">{f.runs}</td><td className="text-right tabular-nums">{f.count}</td></tr>
                            ))}</tbody>
                        </table>
                    )}
                </section>
            </div>

            <section className="rounded-2xl border border-border bg-card p-4">
                <h2 className="font-bold">{t("ironRunsTitle", { n: runs.length })}{filter.code ? ` · ${codeLabel(filter.code)}` : ""}
                    {filter.system ? ` · ${t(`ironSystems.names.${filter.system}`)}` : ""}</h2>
                {runs.length === 0 ? <p className="py-6 text-center text-sm text-muted-foreground">{t("ironRunsEmpty")}</p> : (
                    <div className="max-h-[520px] overflow-auto">
                        <table className="w-full text-sm">
                            <thead className="sticky top-0 bg-card text-left text-xs text-muted-foreground"><tr>
                                <th className="py-2">{t("ironCols.time")}</th><th>{t("ironCols.opmode")}</th>
                                <th className="text-right">Vmin</th><th className="hidden text-right md:table-cell">{t("ironCols.loop")}</th>
                                <th className="text-right">{t("ironCols.shots")}</th><th className="pl-2">{t("ironCols.status")}</th>
                                <th className="hidden md:table-cell">{t("ironCols.findings")}</th></tr></thead>
                            <tbody>{[...runs].reverse().map(r => (
                                <tr key={r.id} onClick={() => setSelected(r.id)}
                                    className={clsx("cursor-pointer border-t border-border hover:bg-muted", selected === r.id && "bg-muted")}>
                                    <td className="py-2 tabular-nums">{r.time.slice(5, 16)}</td><td className="max-w-[180px] truncate">{r.opmode}</td>
                                    <td className="text-right tabular-nums">{num(r.batteryMinV, 2)}</td>
                                    <td className="hidden text-right tabular-nums md:table-cell">{num(r.loopMaxMs, 0)}</td>
                                    <td className="text-right tabular-nums">{r.pollenShots}</td>
                                    <td className={clsx("pl-2 text-xs font-bold", STATUS_CLASS[r.status])}>{r.status}</td>
                                    <td className="hidden max-w-[260px] truncate text-xs text-muted-foreground md:table-cell">
                                        {[...new Set(r.findings.map(f => codeLabel(f.code)))].join(" · ")}</td>
                                </tr>
                            ))}</tbody>
                        </table>
                    </div>
                )}
            </section>

            {run && <RunDetail run={run} names={report.motorNames} codeLabel={codeLabel} onClose={() => setSelected(null)} />}
        </div>
    );
}

function RunDetail({ run, names, codeLabel, onClose }: {
    run: IronRun; names: Record<string, string>; codeLabel: (c: string) => string; onClose: () => void;
}) {
    const t = useTranslations("RobotHealth");
    const motors = Object.entries(run.motor?.motors ?? {});
    return (
        <section className="space-y-3 rounded-2xl border border-border bg-card p-4">
            <div className="flex items-start justify-between gap-2">
                <h2 className="font-bold">{run.opmode} · {run.time} <span className={clsx("ml-1 text-xs", STATUS_CLASS[run.status])}>{run.status}</span></h2>
                <button type="button" onClick={onClose} aria-label={t("ironClose")} className="min-h-[44px] min-w-[44px]"><X size={16} className="mx-auto" /></button>
            </div>
            <dl className="grid grid-cols-2 gap-2 text-sm md:grid-cols-4">
                <Item k={t("ironDetail.battery")} v={`${num(run.batteryStartV, 2)} → ${num(run.batteryMinV, 2)} V`} />
                <Item k={t("ironDetail.loop")} v={`${num(run.loopAvgMs, 0)} / ${num(run.loopMaxMs, 0)} ms`} />
                <Item k={t("ironDetail.shots")} v={`${run.pollenShots} · ${num(run.shot?.recoveryMedS, 2)} s`} />
                <Item k={t("ironDetail.limelight")} v={`${num(run.shooter?.tagPctFiring, 0)} %`} />
                <Item k={t("ironDetail.indexer")} v={t("ironDetail.indexerValue", { stops: run.indexerJamStops, unjams: run.indexerUnjams })} />
                {run.kind === "auto" && <Item k="Pinpoint" v={`${num(run.pose?.pinpointHzMed, 0)} Hz · ${run.odometryEndMode || "–"}`} />}
            </dl>
            {motors.length > 0 && (
                <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                        <thead className="text-left text-xs text-muted-foreground"><tr><th>{t("motorDevice")}</th>
                            <th className="text-right">{t("motorPeak")}</th><th className="text-right">{t("motorP95")}</th>
                            <th className="text-right">{t("ironDetail.steady")}</th><th>{t("motorEncoder")}</th></tr></thead>
                        <tbody>{motors.map(([m, x]) => (
                            <tr key={m} className="border-t border-border"><td className="py-1.5">{names[m] ?? m}</td>
                                <td className="text-right tabular-nums">{num(x.peakA, 2)}</td><td className="text-right tabular-nums">{num(x.p95A, 2)}</td>
                                <td className="text-right tabular-nums">{num(x.steadyA, 2)}</td>
                                <td className={x.encoderMoved ? "" : "text-warning"}>{x.encoderMoved ? t("encoderYes") : t("encoderStill")}</td></tr>
                        ))}</tbody>
                    </table>
                </div>
            )}
            {run.findings.length === 0 ? <p className="text-sm text-success">{t("ironFindingsEmpty")}</p> : (
                <ul className="space-y-2 text-sm">
                    {run.findings.map((f, i) => (
                        <li key={i} className={clsx("rounded-xl p-3", f.severity === "FAIL" ? "bg-error/10" : "bg-warning-tint")}>
                            <span className={clsx("mr-2 text-xs font-bold", STATUS_CLASS[f.severity])}>{f.severity}</span>
                            <span className="font-semibold">{codeLabel(f.code)}</span> · {names[f.device] ?? f.device}
                            {f.value !== null && <> · {num(f.value, 2)}</>}
                            {f.atS !== null && <> · {t("ironDetail.at", { s: num(f.atS, 1) })}</>}
                            <span className="block text-xs text-muted-foreground">{f.detail ? `${f.detail} · ` : ""}{f.hint}</span>
                        </li>
                    ))}
                </ul>
            )}
        </section>
    );
}

function MotorDetail({ runs, motor, name, codeLabel, onRun }: {
    runs: IronRun[]; motor: string; name: string; codeLabel: (c: string) => string; onRun: (id: string) => void;
}) {
    const t = useTranslations("RobotHealth");
    const rows = useMemo(() => motorSeries(runs, motor), [runs, motor]);
    const findings = useMemo(() => motorFindings(runs, motor), [runs, motor]);
    return (
        <div className="space-y-3">
            <MotorCharts rows={rows} name={name} isFlywheel={motor.startsWith("shooter")} />
            <h3 className="text-sm font-bold">{t("ironMotor.findingsTitle", { name, n: findings.length })}</h3>
            {findings.length === 0 ? <p className="text-sm text-success">{t("ironFindingsEmpty")}</p> : (
                <ul className="max-h-[300px] divide-y divide-border overflow-auto text-sm">
                    {findings.map(({ run, finding: f }, i) => (
                        <li key={i}>
                            <button type="button" onClick={() => onRun(run.id)} className="flex min-h-[44px] w-full flex-wrap items-baseline gap-2 py-2 text-left hover:bg-muted">
                                <span className="tabular-nums text-muted-foreground">{run.time.slice(5, 16)}</span>
                                <span className={clsx("text-xs font-bold", STATUS_CLASS[f.severity])}>{f.severity}</span>
                                <span className="font-semibold">{codeLabel(f.code)}</span>
                                {f.value !== null && <span className="tabular-nums">{num(f.value, 2)}</span>}
                                {f.atS !== null && <span className="text-xs text-muted-foreground">{t("ironDetail.at", { s: num(f.atS, 1) })}</span>}
                                {f.durationS !== null && <span className="text-xs text-muted-foreground">{t("ironMotor.lasted", { s: num(f.durationS, 1) })}</span>}
                                <span className="w-full truncate text-xs text-muted-foreground">{run.opmode}{f.detail ? ` · ${f.detail}` : ""}</span>
                            </button>
                        </li>
                    ))}
                </ul>
            )}
        </div>
    );
}

/** Key number of a system card, with its unit. */
function systemMetric(system: IronSystem, a: number | null, b: number | null): string {
    switch (system) {
        case "battery": return a === null ? "–" : `${a.toFixed(2)} V`;
        case "flywheel": return `${num(a, 2)} / ${num(b, 2)} A`;
        case "drive": case "intake": return a === null ? "–" : `${a.toFixed(2)} A`;
        case "indexer": return a === null ? "–" : String(a);
        case "limelight": return a === null ? "–" : `${Math.round(a)} %`;
        case "pinpoint": return a === null ? "–" : `${Math.round(a)} Hz`;
        default: return a === null ? "–" : `${Math.round(a)} ms`;
    }
}

function num(x: number | null | undefined, d: number) {
    return typeof x === "number" && Number.isFinite(x) ? x.toFixed(d) : "–";
}

function Tile({ k, v, d, cls }: { k: string; v: string; d?: string; cls?: string }) {
    return (
        <div className="rounded-xl border border-border bg-card p-3">
            <div className="text-xs text-muted-foreground">{k}</div>
            <div className="text-xl font-bold tabular-nums">{v}</div>
            {d && <div className={clsx("text-xs", cls ?? "text-muted-foreground")}>{d}</div>}
        </div>
    );
}

function Item({ k, v }: { k: string; v: string }) {
    return <div><dt className="text-xs text-muted-foreground">{k}</dt><dd className="tabular-nums">{v}</dd></div>;
}

function Select({ label, value, onChange, options }: {
    label: string; value: string; onChange: (v: string) => void; options: [string, string][];
}) {
    return (
        <label className="flex min-h-[44px] items-center gap-2">
            <span className="text-xs text-muted-foreground">{label}</span>
            <select value={value} onChange={e => onChange(e.target.value)} className="rounded-lg border border-border bg-card px-2 py-1.5">
                {options.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
        </label>
    );
}
