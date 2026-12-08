"use client";

import { useTranslations } from "next-intl";
import { CartesianGrid, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { chartSeries, motorSeries } from "@/lib/robot-logs/iron-health";

type Row = ReturnType<typeof chartSeries>[number];
const AXIS = { fontSize: 11 } as const;

/** Iron Health trend charts, one point per run (Recharts, loaded lazily). */
export default function IronHealthCharts({ rows }: { rows: Row[] }) {
    const t = useTranslations("RobotHealth");
    if (rows.length === 0) return null;
    const charts: { title: string; note: string; unit: string; refs?: number[]; lines: [keyof Row, string, string][] }[] = [
        { title: t("ironCharts.battery"), note: t("ironCharts.batteryNote"), unit: "V", refs: [8.5, 7.5],
            lines: [["startV", t("ironCharts.start"), "var(--color-primary)"], ["minV", t("ironCharts.min"), "var(--color-warning)"]] },
        { title: t("ironCharts.friction"), note: t("ironCharts.frictionNote"), unit: "A",
            lines: [["steadyP", "P", "var(--color-primary)"], ["steadyN", "N", "var(--color-warning)"]] },
        { title: t("ironCharts.loop"), note: t("ironCharts.loopNote"), unit: "ms",
            lines: [["loopAvg", t("ironCharts.avg"), "var(--color-primary)"], ["loopMax", t("ironCharts.max"), "var(--color-warning)"]] },
        { title: t("ironCharts.tags"), note: t("ironCharts.tagsNote"), unit: "%", refs: [30],
            lines: [["tagPct", t("ironCharts.tagPct"), "var(--color-brand-ink)"]] },
    ];
    return (
        <div className="grid gap-4 md:grid-cols-2">
            {charts.map(c => (
                <section key={c.title} className="rounded-2xl border border-border bg-card p-4">
                    <h2 className="font-bold">{c.title}</h2>
                    <p className="mb-2 text-xs text-muted-foreground">{c.note}</p>
                    <div className="h-48">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart data={rows} margin={{ top: 4, right: 8, left: -12, bottom: 0 }}>
                                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                                <XAxis dataKey="n" tick={AXIS} />
                                <YAxis tick={AXIS} domain={["auto", "auto"]} />
                                <Tooltip
                                    labelFormatter={(_, p) => { const r = p?.[0]?.payload as Row | undefined; return r ? `${r.time.slice(5, 16)} · ${r.opmode}` : ""; }}
                                    formatter={(v) => (typeof v === "number" ? `${v.toFixed(2)} ${c.unit}` : "–")} />
                                <Legend wrapperStyle={{ fontSize: 12 }} />
                                {(c.refs ?? []).map(y => <ReferenceLine key={y} y={y} stroke="var(--color-error)" strokeDasharray="4 3" />)}
                                {c.lines.map(([key, name, color]) => (
                                    <Line key={key} type="monotone" dataKey={key} name={name} stroke={color} strokeWidth={2} dot={false} connectNulls isAnimationActive={false} />
                                ))}
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </section>
            ))}
        </div>
    );
}

type MotorRow = ReturnType<typeof motorSeries>[number];

/** Charts of one motor: current per run, and friction (flywheel) or time under load. */
export function MotorCharts({ rows, name, isFlywheel }: { rows: MotorRow[]; name: string; isFlywheel: boolean }) {
    const t = useTranslations("RobotHealth");
    const charts: { title: string; note: string; unit: string; lines: [keyof MotorRow, string, string][] }[] = [
        { title: t("ironMotor.currentTitle", { name }), note: t("ironMotor.currentNote"), unit: "A",
            lines: [["p95", "p95", "var(--color-primary)"], ["mean", t("ironMotor.mean"), "var(--color-brand-ink)"], ["peak", t("ironMotor.peak"), "var(--color-warning)"]] },
        isFlywheel
            ? { title: t("ironMotor.frictionTitle", { name }), note: t("ironMotor.frictionNote"), unit: "A", lines: [["steady", t("ironMotor.steady"), "var(--color-primary)"]] }
            : { title: t("ironMotor.loadTitle", { name }), note: t("ironMotor.loadNote"), unit: "s", lines: [["loaded", t("ironMotor.loaded"), "var(--color-primary)"]] },
    ];
    return (
        <div className="grid gap-4 md:grid-cols-2">
            {charts.map(c => (
                <section key={c.title} className="rounded-xl border border-border p-3">
                    <h3 className="text-sm font-bold">{c.title}</h3>
                    <p className="mb-2 text-xs text-muted-foreground">{c.note}</p>
                    <div className="h-44">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart data={rows} margin={{ top: 4, right: 8, left: -12, bottom: 0 }}>
                                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                                <XAxis dataKey="n" tick={AXIS} />
                                <YAxis tick={AXIS} domain={[0, "auto"]} />
                                <Tooltip
                                    labelFormatter={(_, p) => { const r = p?.[0]?.payload as MotorRow | undefined; return r ? `${r.time.slice(5, 16)} · ${r.opmode}` : ""; }}
                                    formatter={(v) => (typeof v === "number" ? `${v.toFixed(2)} ${c.unit}` : "–")} />
                                <Legend wrapperStyle={{ fontSize: 12 }} />
                                {c.lines.map(([key, label, color]) => (
                                    <Line key={key} type="monotone" dataKey={key} name={label} stroke={color} strokeWidth={2} dot={false} connectNulls isAnimationActive={false} />
                                ))}
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </section>
            ))}
        </div>
    );
}
