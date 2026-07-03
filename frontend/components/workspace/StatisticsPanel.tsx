"use client";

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
import { useRepoStatistics } from "@/hooks/useRepoQueries";
import { isUnsupportedLanguage } from "@/lib/api/client";
import { PanelError, PanelLoader } from "@/components/shared/PanelState";
import { UnsupportedLanguage } from "@/components/shared/UnsupportedLanguage";
import { nodeStyle } from "@/components/graph/graph-utils";

interface StatisticsPanelProps {
  repoName: string;
  active: boolean;
}

const METRIC_LABELS: Record<string, string> = {
  files: "Files",
  folders: "Folders",
  functions: "Functions",
  classes: "Classes",
  imports: "Imports",
  calls: "Calls",
  variables: "Variables",
  attributes: "Attributes",
  decorators: "Decorators",
  inheritance: "Inheritance",
  lines_of_code: "Lines of code",
  async_functions: "Async functions",
  enums: "Enums",
};

const CHART_TOOLTIP = {
  cursor: { fill: "rgba(255,255,255,0.03)" },
  contentStyle: {
    background: "#09090b",
    border: "1px solid #27272a",
    borderRadius: 8,
    fontSize: 12,
  },
  labelStyle: { color: "#e4e4e7" },
};

function ChartCard({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-4">
      <h3 className="mb-4 text-xs font-medium uppercase tracking-wider text-zinc-500">
        {title}
      </h3>
      {children}
    </div>
  );
}

/** Backed by GET /github/statistics — full metrics + 5 charts. */
export function StatisticsPanel({ repoName, active }: StatisticsPanelProps) {
  const { data, isLoading, error } = useRepoStatistics(repoName, active);

  if (isLoading) return <PanelLoader label="Computing statistics…" />;

  if (error) {
    if (isUnsupportedLanguage(error)) {
      return (
        <UnsupportedLanguage
          language={error.language}
          message={error.message}
        />
      );
    }
    return (
      <PanelError
        message={
          error instanceof Error ? error.message : "Failed to load statistics."
        }
      />
    );
  }

  if (!data) return null;

  const nodeDistribution = Object.entries(data.charts.node_distribution)
    .map(([type, count]) => ({ type, count }))
    .sort((a, b) => b.count - a.count);

  const relationDistribution = Object.entries(
    data.charts.relationship_distribution
  )
    .map(([relation, count]) => ({ relation, count }))
    .sort((a, b) => b.count - a.count);

  const largestFiles = data.charts.largest_files.map((item) => ({
    name: item.file.split("/").pop() ?? item.file,
    full: item.file,
    loc: item.loc,
  }));

  const mostCalled = data.charts.most_called_functions.map((item) => ({
    name: item.function,
    count: item.count,
  }));

  const mostImported = data.charts.most_imported_modules.map((item) => ({
    name: item.module,
    count: item.count,
  }));

  return (
    <div className="h-full overflow-y-auto p-5">
      {/* Metric cards */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 xl:grid-cols-4">
        {Object.entries(data.metrics).map(([key, value]) => (
          <div
            key={key}
            className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-4"
          >
            <p className="text-[10px] font-medium uppercase tracking-wider text-zinc-500">
              {METRIC_LABELS[key] ?? key}
            </p>
            <p className="mt-1.5 font-mono text-2xl font-semibold text-zinc-50">
              {value.toLocaleString()}
            </p>
          </div>
        ))}
      </div>

      <div className="mt-5 grid grid-cols-1 gap-3 xl:grid-cols-2">
        <ChartCard title="Graph nodes by type">
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={nodeDistribution} barSize={28}>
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
                width={40}
              />
              <Tooltip {...CHART_TOOLTIP} />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {nodeDistribution.map((entry) => (
                  <Cell key={entry.type} fill={nodeStyle(entry.type).border} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Relationships by kind">
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={relationDistribution} layout="vertical" barSize={16}>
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
                width={100}
              />
              <Tooltip {...CHART_TOOLTIP} />
              <Bar dataKey="count" fill="#10b981" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Largest files (LOC)">
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={largestFiles} layout="vertical" barSize={14}>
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
                dataKey="name"
                stroke="#52525b"
                fontSize={10}
                tickLine={false}
                axisLine={false}
                width={130}
              />
              <Tooltip {...CHART_TOOLTIP} />
              <Bar dataKey="loc" fill="#3b82f6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Most called functions">
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={mostCalled} layout="vertical" barSize={14}>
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
                dataKey="name"
                stroke="#52525b"
                fontSize={10}
                tickLine={false}
                axisLine={false}
                width={130}
              />
              <Tooltip {...CHART_TOOLTIP} />
              <Bar dataKey="count" fill="#14b8a6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Most imported modules">
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={mostImported} layout="vertical" barSize={14}>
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
                dataKey="name"
                stroke="#52525b"
                fontSize={10}
                tickLine={false}
                axisLine={false}
                width={130}
              />
              <Tooltip {...CHART_TOOLTIP} />
              <Bar dataKey="count" fill="#ec4899" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
    </div>
  );
}
