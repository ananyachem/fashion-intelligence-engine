"use client";

import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const AXIS = { fontSize: 11, fill: "#6b7280" };
const GRID = "#ededed";

export function TimeSeriesChart({
  data,
}: {
  data: { period: string; signals: number; avg_engagement: number }[];
}) {
  return (
    <ResponsiveContainer width="100%" height={260}>
      <LineChart data={data} margin={{ top: 8, right: 12, left: -18, bottom: 0 }}>
        <CartesianGrid stroke={GRID} vertical={false} />
        <XAxis dataKey="period" tick={AXIS} tickLine={false} axisLine={false} interval="preserveStartEnd" />
        <YAxis tick={AXIS} tickLine={false} axisLine={false} allowDecimals={false} />
        <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12, border: "1px solid #ededed" }} />
        <Line type="monotone" dataKey="signals" stroke="#0a0a0a" strokeWidth={2} dot={{ r: 2.5 }} />
      </LineChart>
    </ResponsiveContainer>
  );
}

export function ShareBarChart({
  data,
  height = 220,
}: {
  data: { label: string; value: number }[];
  height?: number;
}) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart layout="vertical" data={data} margin={{ top: 4, right: 28, left: 8, bottom: 0 }}>
        <CartesianGrid stroke={GRID} horizontal={false} />
        <XAxis type="number" tick={AXIS} tickLine={false} axisLine={false} domain={[0, 100]} unit="%" />
        <YAxis type="category" dataKey="label" tick={AXIS} tickLine={false} axisLine={false} width={84} />
        <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12, border: "1px solid #ededed" }} />
        <Bar dataKey="value" radius={[0, 6, 6, 0]} fill="#0a0a0a" unit="%" />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function VelocityChart({
  data,
}: {
  data: { date: string; signals: number; engagement: number }[];
}) {
  return (
    <ResponsiveContainer width="100%" height={240}>
      <AreaChart data={data} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
        <defs>
          <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#0a0a0a" stopOpacity={0.18} />
            <stop offset="100%" stopColor="#0a0a0a" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid stroke={GRID} vertical={false} />
        <XAxis dataKey="date" tick={AXIS} tickLine={false} axisLine={false} />
        <YAxis tick={AXIS} tickLine={false} axisLine={false} />
        <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12, border: "1px solid #ededed" }} />
        <Area
          type="monotone"
          dataKey="signals"
          stroke="#0a0a0a"
          strokeWidth={2}
          fill="url(#g)"
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}

export function PlatformChart({
  data,
}: {
  data: { platform: string; signals: number }[];
}) {
  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart data={data} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
        <CartesianGrid stroke={GRID} vertical={false} />
        <XAxis dataKey="platform" tick={AXIS} tickLine={false} axisLine={false} interval={0} angle={-20} textAnchor="end" height={50} />
        <YAxis tick={AXIS} tickLine={false} axisLine={false} />
        <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12, border: "1px solid #ededed" }} />
        <Bar dataKey="signals" radius={[6, 6, 0, 0]} fill="#0a0a0a" />
      </BarChart>
    </ResponsiveContainer>
  );
}

const SWATCH: Record<string, string> = {
  "butter yellow": "#f7e08a",
  "sage green": "#9caf88",
  mocha: "#7b5e47",
  "cherry red": "#a4133c",
  cream: "#f5ecd7",
  navy: "#1b2a4a",
  "baby pink": "#f4c2c2",
  black: "#0a0a0a",
  white: "#e5e5e5",
  brown: "#7b5e47",
};

export function ColorChart({
  data,
}: {
  data: { label: string; trend_score: number }[];
}) {
  return (
    <ResponsiveContainer width="100%" height={240}>
      <BarChart
        layout="vertical"
        data={data}
        margin={{ top: 4, right: 16, left: 8, bottom: 0 }}
      >
        <CartesianGrid stroke={GRID} horizontal={false} />
        <XAxis type="number" tick={AXIS} tickLine={false} axisLine={false} domain={[0, 1]} />
        <YAxis type="category" dataKey="label" tick={AXIS} tickLine={false} axisLine={false} width={92} />
        <Tooltip contentStyle={{ borderRadius: 12, fontSize: 12, border: "1px solid #ededed" }} />
        <Bar dataKey="trend_score" radius={[0, 6, 6, 0]}>
          {data.map((d) => (
            <Cell key={d.label} fill={SWATCH[d.label.toLowerCase()] ?? "#c7c7c7"} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
