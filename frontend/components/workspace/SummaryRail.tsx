"use client";

import { Braces, FileCode2, Import, PhoneCall, Shapes } from "lucide-react";
import { useRepoSummary } from "@/hooks/useRepoQueries";

const SUMMARY_META: Record<
  string,
  { label: string; icon: typeof Braces }
> = {
  functions: { label: "Functions", icon: Braces },
  classes: { label: "Classes", icon: Shapes },
  imports: { label: "Imports", icon: Import },
  calls: { label: "Calls", icon: PhoneCall },
  files: { label: "Files", icon: FileCode2 },
};

export function SummaryRail({ repoName }: { repoName: string }) {
  const { data, isLoading, error } = useRepoSummary(repoName);

  return (
    <div className="p-3">
      <h3 className="mb-2.5 px-1 text-[10px] font-medium uppercase tracking-wider text-zinc-600">
        Repository summary
      </h3>

      {isLoading && (
        <div className="space-y-2">
          {[0, 1, 2, 3].map((index) => (
            <div
              key={index}
              className="h-11 animate-pulse rounded-lg bg-zinc-900/70"
            />
          ))}
        </div>
      )}

      {error && (
        <p className="px-1 text-xs leading-relaxed text-zinc-600">
          Summary unavailable —{" "}
          {error instanceof Error ? error.message : "analysis failed."}
        </p>
      )}

      {data && (
        <div className="space-y-1.5">
          {Object.entries(data)
            .filter(([, value]) => typeof value === "number")
            .map(([key, value]) => {
              const meta = SUMMARY_META[key];
              const Icon = meta?.icon ?? Braces;
              return (
                <div
                  key={key}
                  className="flex items-center gap-2.5 rounded-lg border border-zinc-800/60 bg-zinc-900/40 px-3 py-2"
                >
                  <Icon className="h-3.5 w-3.5 text-emerald-500/80" />
                  <span className="text-xs text-zinc-400">
                    {meta?.label ?? key}
                  </span>
                  <span className="ml-auto font-mono text-sm font-semibold text-zinc-100">
                    {value?.toLocaleString()}
                  </span>
                </div>
              );
            })}
        </div>
      )}
    </div>
  );
}
