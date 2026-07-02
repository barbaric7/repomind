"use client";

import { useMemo } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useRepoGraph, useRepoSummary } from "@/hooks/useRepoQueries";
import { PanelError, PanelLoader } from "@/components/shared/PanelState";
import { nodeStyle } from "@/components/graph/graph-utils";

interface StatisticsPanelProps {
  repoName: string;
  active: boolean;
}

const SUMMARY_LABELS: Record<string, string> = {
  functions: "Functions",
  classes: "Classes",
  imports: "Imports",
  calls: "Calls",
  variables: "Variables",
  files: "Files",
};

export function StatisticsPanel({ repoName, active }: StatisticsPanelProps) {
  const summary = useRepoSummary(repoName);
  const graph = useRepoGraph(repoName, active);

  /** Node type distribution straight from the backend graph. */
  const typeDistribution = useMemo(() => {
    if (!graph.data) return [];
    const counts = new Map<string, number>();
    for (const node of graph.data.nodes) {
      counts.set(node.type, (counts.get(node.type) ?? 0) + 1);
    }
    return [...counts.entries()]
      .map(([type, count]) => ({ type, count }))
      .sort((a, b) => b.count - a.count);
  }, [graph.data]);

  /** Edge relation distribution straight from the backend graph. */
  const relationDistribution = useMemo(() => {
    if (!graph.data) return [];
    const counts = new Map<string, number>();
    for (const edge of graph.data.edges) {
      counts.set(edge.relation, (counts.get(edge.relation) ?? 0) + 1);
    }
    return [...counts.entries()]
      .map(([relation, count]) => ({ relation, count }))
      .sort((a, b) => b.count - a.count);
  }, [graph.data]);

  if (summary.isLoading) return <PanelLoader label="Analyzing repository…" />;

  if (summary.error) {
    return (
      <PanelError
        message={
          summary.error instanceof Error
            ? summary.error.message
            : "Failed to load statistics."
        }
      />
    );
  }

  const cards = Object.entries(summary.data ?? {}).filter(
    ([, value]) => typeof value === "number"
  );

  return (
    <div className="h-full overflow-y-auto p-5">
      {/* Summary cards */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {cards.map(([key, value]) => (
          <div
            key={key}
            className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-4"
          >
            <p className="text-[10px] font-medium uppercase tracking-wider text-zinc-500">
              {SUMMARY_LABELS[key] ?? key}
            </p>
            <p className="mt-1.5 font-mono text-2xl font-semibold text-zinc-50">
              {value?.toLocaleString()}
            </p>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="mt-5 grid grid-cols-1 gap-3 xl:grid-cols-2">
        <div className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-4">
          <h3 className="mb-4 text-xs font-medium uppercase tracking-wider text-zinc-500">
            Graph nodes by type
          </h3>
          {graph.isLoading ? (
            <div className="h-56 animate-pulse rounded-lg bg-zinc-900" />
          ) : typeDistribution.length > 0 ? (
            <ResponsiveContainer width="100%" height={224}>
              <BarChart data={typeDistribution} barSize={28}>
                <CartesianGrid stroke="#27272a" vertical={false} />
                <XAxis
                  dataKey="type"
                  stroke="#52525b"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                />
                <YAxis
                  stroke="#52525b"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                  width={36}
                />
                <Tooltip
                  cursor={{ fill: "rgba(255,255,255,0.03)" }}
                  contentStyle={{
                    background: "#09090b",
                    border: "1px solid #27272a",
                    borderRadius: 8,
                    fontSize: 12,
                  }}
                  labelStyle={{ color: "#e4e4e7" }}
                />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {typeDistribution.map((entry) => (
                    <Cell key={entry.type} fill={nodeStyle(entry.type).border} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="py-16 text-center text-xs text-zinc-600">
              Graph data unavailable.
            </p>
          )}
        </div>

        <div className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-4">
          <h3 className="mb-4 text-xs font-medium uppercase tracking-wider text-zinc-500">
            Relationships by kind
          </h3>
          {graph.isLoading ? (
            <div className="h-56 animate-pulse rounded-lg bg-zinc-900" />
          ) : relationDistribution.length > 0 ? (
            <ResponsiveContainer width="100%" height={224}>
              <BarChart
                data={relationDistribution}
                layout="vertical"
                barSize={18}
              >
                <CartesianGrid stroke="#27272a" horizontal={false} />
                <XAxis
                  type="number"
                  stroke="#52525b"
                  fontSize={11}
                  tickLine={false}
                  axisLine={false}
                />
                <YAxis
                  type="category"
                  dataKey="relation"
                  stroke="#52525b"
                  fontSize={10}
                  tickLine={false}
                  axisLine={false}
                  width={90}
                />
                <Tooltip
                  cursor={{ fill: "rgba(255,255,255,0.03)" }}
                  contentStyle={{
                    background: "#09090b",
                    border: "1px solid #27272a",
                    borderRadius: 8,
                    fontSize: 12,
                  }}
                  labelStyle={{ color: "#e4e4e7" }}
                />
                <Bar dataKey="count" fill="#10b981" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="py-16 text-center text-xs text-zinc-600">
              Graph data unavailable.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
