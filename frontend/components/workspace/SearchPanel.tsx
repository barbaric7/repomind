"use client";

import { useState } from "react";
import { Search } from "lucide-react";
import { cn } from "@/lib/utils";
import { useRepoSearch } from "@/hooks/useRepoQueries";
import { isUnsupportedLanguage } from "@/lib/api/client";
import { PanelError, PanelLoader } from "@/components/shared/PanelState";
import { UnsupportedLanguage } from "@/components/shared/UnsupportedLanguage";
import { nodeStyle } from "@/components/graph/graph-utils";
import type { SearchResult } from "@/types/search";

interface SearchPanelProps {
  repoName: string;
  active: boolean;
  onOpenFile: (path: string) => void;
}

const TABS = [
  { label: "All", type: null },
  { label: "Files", type: "file" },
  { label: "Functions", type: "function" },
  { label: "Classes", type: "class" },
  { label: "Variables", type: "variable" },
  { label: "Imports", type: "import" },
] as const;

/** Maps backend result types to graph node styles for the badges. */
const TYPE_STYLE_KEY: Record<string, string> = {
  function: "Function",
  class: "Class",
  variable: "Variable",
  import: "Import",
  decorator: "Function",
  attribute: "Variable",
  file: "File",
};

function resultDetail(result: SearchResult): string {
  if (result.type === "function") {
    const params = (result.parameters ?? []).join(", ");
    const asyncPrefix = result.is_async ? "async " : "";
    const owner = result.class_name ? `${result.class_name}.` : "";
    return `${asyncPrefix}${owner}${result.name}(${params})`;
  }
  if (result.type === "class" && result.bases?.length) {
    return `extends ${result.bases.join(", ")}`;
  }
  if (result.type === "import" && result.module) {
    return `from ${result.module}`;
  }
  if (result.type === "file" && result.loc != null) {
    return `${result.loc} lines`;
  }
  if (result.scope) return `${result.scope} scope`;
  return "";
}

/** Backed by GET /github/search — real symbol search with line numbers. */
export function SearchPanel({ repoName, active, onOpenFile }: SearchPanelProps) {
  const [query, setQuery] = useState("");
  const [tab, setTab] = useState<(typeof TABS)[number]>(TABS[0]);

  const { data, isLoading, error } = useRepoSearch(
    repoName,
    query,
    tab.type,
    active
  );

  if (error && isUnsupportedLanguage(error)) {
    return (
      <UnsupportedLanguage language={error.language} message={error.message} />
    );
  }

  return (
    <div className="flex h-full flex-col">
      <div className="border-b border-zinc-800/80 p-3">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-zinc-600" />
          <input
            type="text"
            autoFocus
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search functions, classes, variables, imports, files…"
            className="w-full rounded-lg border border-zinc-800 bg-zinc-900/60 py-2.5 pl-10 pr-3 text-sm text-zinc-200 placeholder:text-zinc-600 focus:border-emerald-600/50 focus:outline-none"
          />
        </div>
        <div className="mt-2.5 flex flex-wrap gap-1">
          {TABS.map((item) => (
            <button
              key={item.label}
              type="button"
              onClick={() => setTab(item)}
              className={cn(
                "rounded-md px-2.5 py-1 text-xs transition-colors",
                tab.label === item.label
                  ? "bg-emerald-500/10 text-emerald-300"
                  : "text-zinc-500 hover:bg-zinc-900 hover:text-zinc-300"
              )}
            >
              {item.label}
            </button>
          ))}
          {data && (
            <span className="ml-auto self-center text-[10px] text-zinc-600">
              {data.total.toLocaleString()} result{data.total === 1 ? "" : "s"}
            </span>
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-2">
        {isLoading && !data ? (
          <PanelLoader label="Searching…" />
        ) : error ? (
          <PanelError
            message={error instanceof Error ? error.message : "Search failed."}
          />
        ) : !data || data.results.length === 0 ? (
          <p className="py-12 text-center text-xs text-zinc-600">
            No results{query ? ` for “${query}”` : ""}.
          </p>
        ) : (
          <div className="space-y-1">
            {data.results.map((result, index) => {
              const style = nodeStyle(
                TYPE_STYLE_KEY[result.type] ?? "default"
              );
              const detail = resultDetail(result);
              return (
                <button
                  key={`${result.type}-${result.file}-${result.line}-${index}`}
                  type="button"
                  onClick={() => onOpenFile(result.file)}
                  className="flex w-full items-center gap-2.5 rounded-lg border border-transparent px-3 py-2 text-left transition-colors hover:border-zinc-800 hover:bg-zinc-900/60"
                  title={`${result.file}:${result.line}`}
                >
                  <span
                    className="shrink-0 rounded px-1.5 py-0.5 text-[9px] font-medium uppercase tracking-wide"
                    style={{
                      background: style.bg,
                      color: style.text,
                      border: `1px solid ${style.border}40`,
                    }}
                  >
                    {result.type}
                  </span>
                  <span className="truncate font-mono text-xs text-zinc-200">
                    {result.name}
                  </span>
                  {detail && (
                    <span className="hidden truncate text-[10px] text-zinc-600 md:block">
                      {detail}
                    </span>
                  )}
                  <span className="ml-auto shrink-0 font-mono text-[10px] text-zinc-600">
                    {result.file}:{result.line}
                  </span>
                </button>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
