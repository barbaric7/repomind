"use client";

import { useMemo, useState } from "react";
import { Search } from "lucide-react";
import { cn } from "@/lib/utils";
import { useRepoGraph, useRepoTree } from "@/hooks/useRepoQueries";
import { PanelError, PanelLoader } from "@/components/shared/PanelState";
import { nodeLabel, nodeStyle } from "@/components/graph/graph-utils";
import type { TreeNode } from "@/types/tree";

interface SearchPanelProps {
  repoName: string;
  active: boolean;
  onOpenFile: (path: string) => void;
}

interface SearchItem {
  id: string;
  label: string;
  detail: string;
  type: string;
  filePath?: string;
}

const TABS = ["All", "Files", "Functions", "Classes", "Imports"] as const;
type Tab = (typeof TABS)[number];

const TAB_TYPE: Record<Exclude<Tab, "All">, string> = {
  Files: "File",
  Functions: "Function",
  Classes: "Class",
  Imports: "Import",
};

function flattenTree(nodes: TreeNode[], prefix = ""): string[] {
  const paths: string[] = [];
  for (const node of nodes) {
    const path = prefix ? `${prefix}/${node.name}` : node.name;
    if (node.type === "file") {
      paths.push(path);
    } else if (node.children) {
      paths.push(...flattenTree(node.children, path));
    }
  }
  return paths;
}

/**
 * Client-side filtering over data the backend already returned
 * (graph nodes + file tree). Swaps to GET /search when it lands.
 */
export function SearchPanel({ repoName, active, onOpenFile }: SearchPanelProps) {
  const graph = useRepoGraph(repoName, active);
  const tree = useRepoTree(repoName);
  const [query, setQuery] = useState("");
  const [tab, setTab] = useState<Tab>("All");

  const items = useMemo<SearchItem[]>(() => {
    const result: SearchItem[] = [];

    for (const path of flattenTree(tree.data ?? [])) {
      result.push({
        id: `file:${path}`,
        label: path.split("/").pop() ?? path,
        detail: path,
        type: "File",
        filePath: path,
      });
    }

    for (const node of graph.data?.nodes ?? []) {
      if (node.type === "File") continue; // already covered by the tree
      result.push({
        id: `graph:${node.id}`,
        label: nodeLabel(node),
        detail: node.name ? node.type : node.id,
        type: node.type,
      });
    }

    return result;
  }, [tree.data, graph.data]);

  const filtered = useMemo(() => {
    const trimmed = query.trim().toLowerCase();
    return items
      .filter((item) => {
        if (tab !== "All" && item.type !== TAB_TYPE[tab]) return false;
        if (!trimmed) return true;
        return (
          item.label.toLowerCase().includes(trimmed) ||
          item.detail.toLowerCase().includes(trimmed)
        );
      })
      .slice(0, 100);
  }, [items, query, tab]);

  if (graph.isLoading || tree.isLoading) {
    return <PanelLoader label="Indexing repository…" />;
  }

  if (graph.error && tree.error) {
    return <PanelError message="Failed to load searchable data." />;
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
            placeholder="Search files, functions, classes, imports…"
            className="w-full rounded-lg border border-zinc-800 bg-zinc-900/60 py-2.5 pl-10 pr-3 text-sm text-zinc-200 placeholder:text-zinc-600 focus:border-emerald-600/50 focus:outline-none"
          />
        </div>
        <div className="mt-2.5 flex gap-1">
          {TABS.map((item) => (
            <button
              key={item}
              type="button"
              onClick={() => setTab(item)}
              className={cn(
                "rounded-md px-2.5 py-1 text-xs transition-colors",
                tab === item
                  ? "bg-emerald-500/10 text-emerald-300"
                  : "text-zinc-500 hover:bg-zinc-900 hover:text-zinc-300"
              )}
            >
              {item}
            </button>
          ))}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-2">
        {filtered.length === 0 ? (
          <p className="py-12 text-center text-xs text-zinc-600">
            No results{query ? ` for “${query}”` : ""}.
          </p>
        ) : (
          <div className="space-y-1">
            {filtered.map((item) => {
              const style = nodeStyle(item.type);
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => item.filePath && onOpenFile(item.filePath)}
                  className={cn(
                    "flex w-full items-center gap-2.5 rounded-lg border border-transparent px-3 py-2 text-left transition-colors",
                    item.filePath
                      ? "hover:border-zinc-800 hover:bg-zinc-900/60"
                      : "cursor-default"
                  )}
                >
                  <span
                    className="rounded px-1.5 py-0.5 text-[9px] font-medium uppercase tracking-wide"
                    style={{
                      background: style.bg,
                      color: style.text,
                      border: `1px solid ${style.border}40`,
                    }}
                  >
                    {item.type}
                  </span>
                  <span className="truncate font-mono text-xs text-zinc-200">
                    {item.label}
                  </span>
                  <span className="ml-auto hidden max-w-[45%] truncate text-[10px] text-zinc-600 sm:block">
                    {item.detail}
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
