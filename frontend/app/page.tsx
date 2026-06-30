"use client";

import { DashboardShell } from "@/components/layout/DashboardShell";
import { RepoUrlForm } from "@/components/dashboard/RepoUrlForm";
import { StatsGrid } from "@/components/dashboard/StatsGrid";
import { ErrorBanner } from "@/components/dashboard/ErrorBanner";
import { useAnalyzeRepo } from "@/hooks/useAnalyzeRepo";

export default function DashboardPage() {
  const { status, data, error, isLoading, runAnalysis } = useAnalyzeRepo();

  return (
    <DashboardShell title="Dashboard">
      <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 p-6">
        <h2 className="font-mono text-lg font-semibold text-zinc-50">RepoMind</h2>
        <p className="mt-1 text-sm text-zinc-500">
          Paste a public GitHub repository URL to analyze its structure.
        </p>

        <div className="mt-5">
          <RepoUrlForm isLoading={isLoading} onSubmit={runAnalysis} />
        </div>

        {status === "error" && error && <ErrorBanner message={error} />}
      </div>

      <StatsGrid data={data} isLoading={isLoading} />
    </DashboardShell>
  );
}
