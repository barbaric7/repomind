import type { AnalyzeRepoResponse } from "@/types/repo";
import { StatCard } from "./StatCard";

interface StatsGridProps {
  data: AnalyzeRepoResponse | null;
  isLoading: boolean;
}

export function StatsGrid({ data, isLoading }: StatsGridProps) {
  if (!data && !isLoading) {
    return null;
  }

  return (
    <div className="mt-8">
      <h2 className="mb-3 text-xs font-medium uppercase tracking-wide text-zinc-500">
        Analysis
      </h2>
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <StatCard label="Functions" value={data?.functions ?? null} isLoading={isLoading} />
        <StatCard label="Classes" value={data?.classes ?? null} isLoading={isLoading} />
        <StatCard label="Imports" value={data?.imports ?? null} isLoading={isLoading} />
      </div>
    </div>
  );
}
