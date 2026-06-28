"use client";

import { PageHeader, PageState } from "@/components/page-state";
import { api } from "@/lib/api";
import { useApi } from "@/lib/use-api";
import { useMemo, useState } from "react";

const TYPE_COLORS: Record<string, string> = {
  color: "#a4133c",
  fabric: "#2d6a4f",
  aesthetic: "#3a0ca3",
  product_type: "#0a0a0a",
  style: "#bc6c25",
  pattern: "#6b7280",
};

const W = 820;
const H = 560;

export default function GraphPage() {
  const { data, loading, error } = useApi(api.graph);
  const [hover, setHover] = useState<string | null>(null);

  const layout = useMemo(() => {
    if (!data) return null;
    // Group nodes by type, place each type-group on a ring, nodes around the group center.
    const groups = new Map<string, typeof data.nodes>();
    data.nodes.forEach((n) => {
      const arr = groups.get(n.node_type) ?? [];
      arr.push(n);
      groups.set(n.node_type, arr);
    });
    const types = Array.from(groups.keys());
    const cx = W / 2;
    const cy = H / 2;
    const ringR = Math.min(W, H) / 2.7;
    const pos = new Map<string, { x: number; y: number; r: number; color: string; name: string }>();
    const maxMentions = Math.max(...data.nodes.map((n) => n.mention_count), 1);

    types.forEach((type, ti) => {
      const gAngle = (ti / types.length) * Math.PI * 2;
      const gx = cx + Math.cos(gAngle) * ringR;
      const gy = cy + Math.sin(gAngle) * ringR;
      const members = groups.get(type)!;
      members.forEach((n, mi) => {
        const a = (mi / Math.max(members.length, 1)) * Math.PI * 2;
        const spread = 26 + members.length * 6;
        pos.set(n.id, {
          x: gx + Math.cos(a) * spread,
          y: gy + Math.sin(a) * spread,
          r: 5 + (n.mention_count / maxMentions) * 13,
          color: TYPE_COLORS[n.node_type] ?? "#6b7280",
          name: n.name,
        });
      });
    });
    return { pos, types };
  }, [data]);

  return (
    <div>
      <PageHeader
        title="Knowledge Graph"
        subtitle="Co-occurrence network of colors, fabrics, aesthetics and products — the engine's differentiator."
      />
      {(loading || error) && <PageState loading={loading} error={error} />}
      {!loading && !error && layout && (
        <div className="rounded-2xl border border-line bg-white p-4 shadow-card">
          <div className="mb-3 flex flex-wrap gap-3 text-xs">
            {layout.types.map((t) => (
              <span key={t} className="flex items-center gap-1.5 capitalize text-muted">
                <span className="h-2.5 w-2.5 rounded-full" style={{ background: TYPE_COLORS[t] ?? "#6b7280" }} />
                {t.replace("_", " ")}
              </span>
            ))}
          </div>
          <svg viewBox={`0 0 ${W} ${H}`} className="h-[560px] w-full">
            {data!.edges.map((e, i) => {
              const a = layout.pos.get(e.source);
              const b = layout.pos.get(e.target);
              if (!a || !b) return null;
              const active = hover && (e.source === hover || e.target === hover);
              return (
                <line
                  key={i}
                  x1={a.x} y1={a.y} x2={b.x} y2={b.y}
                  stroke={active ? "#0a0a0a" : "#d4d4d4"}
                  strokeOpacity={active ? 0.7 : 0.15 + e.weight * 0.4}
                  strokeWidth={active ? 1.6 : 0.5 + e.weight * 2}
                />
              );
            })}
            {data!.nodes.map((n) => {
              const p = layout.pos.get(n.id)!;
              const active = hover === n.id;
              return (
                <g
                  key={n.id}
                  onMouseEnter={() => setHover(n.id)}
                  onMouseLeave={() => setHover(null)}
                  className="cursor-pointer"
                >
                  <circle cx={p.x} cy={p.y} r={p.r} fill={p.color} fillOpacity={active ? 1 : 0.85} />
                  {(active || p.r > 11) && (
                    <text
                      x={p.x} y={p.y - p.r - 3}
                      textAnchor="middle"
                      className="fill-ink text-[10px] font-medium capitalize"
                    >
                      {p.name}
                    </text>
                  )}
                </g>
              );
            })}
          </svg>
        </div>
      )}
    </div>
  );
}
