"use client";

import { lazy, Suspense, useState } from "react";
import Link from "next/link";
import {
  BarChart3,
  Code2,
  FolderGit2,
  MessageSquare,
  Network,
  PanelLeft,
  Search,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useRepoTree } from "@/hooks/useRepoQueries";
import { RepositoryTree } from "./RepositoryTree";
import { CodeViewer } from "./CodeViewer";
import { SummaryRail } from "./SummaryRail";
import { PanelError, PanelLoader } from "@/components/shared/PanelState";

// Heavy tabs are lazy-loaded so the Code tab stays fast.
const GraphCanvas = lazy(() =>
  import("@/components/graph/GraphCanvas").then((mod) => ({
    default: mod.GraphCanvas,
  }))
);
const StatisticsPanel = lazy(() =>
  import("./StatisticsPanel").then((mod) => ({ default: mod.StatisticsPanel }))
);
const SearchPanel = lazy(() =>
  import("./SearchPanel").then((mod) => ({ default: mod.SearchPanel }))
);
const ChatPanel = lazy(() =>
  import("./ChatPanel").then((mod) => ({ default: mod.ChatPanel }))
);

const TABS = [
  { id: "code", label: "Code", icon: Code2 },
  { id: "graph", label: "Graph", icon: Network },
  { id: "search", label: "Search", icon: Search },
  { id: "stats", label: "Statistics", icon: BarChart3 },
  { id: "chat", label: "AI Chat", icon: MessageSquare },
] as const;

type TabId = (typeof TABS)[number]["id"];

interface RepoWorkspaceProps {
  repoName: string;
}

export function RepoWorkspace({ repoName }: RepoWorkspaceProps) {
  const [activeTab, setActiveTab] = useState<TabId>("code");
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const tree = useRepoTree(repoName);

  function openFile(path: string) {
    setSelectedFile(path);
    setActiveTab("code");
  }

  return (
    <div className="flex h-screen flex-col bg-zinc-950">
      {/* Top bar */}
      <header className="flex h-12 shrink-0 items-center gap-3 border-b border-zinc-800/80 px-3">
        <button
          type="button"
          onClick={() => setSidebarOpen((prev) => !prev)}
          className="rounded-md p-1.5 text-zinc-500 transition-colors hover:bg-zinc-900 hover:text-zinc-200"
          aria-label="Toggle file tree"
        >
          <PanelLeft className="h-4 w-4" />
        </button>

        <Link
          href="/"
          className="flex items-center gap-2 font-mono text-sm font-semibold tracking-tight text-zinc-50"
        >
          <span className="flex h-5 w-5 items-center justify-center rounded bg-emerald-500/15 text-emerald-400">
            <Network className="h-3 w-3" />
          </span>
          RepoMind
        </Link>

        <span className="text-zinc-700">/</span>
        <span className="flex items-center gap-1.5 truncate font-mono text-sm text-zinc-300">
          <FolderGit2 className="h-3.5 w-3.5 shrink-0 text-zinc-500" />
          {repoName}
        </span>

        {/* Tabs */}
        <nav className="ml-auto flex items-center gap-0.5 sm:gap-1">
          {TABS.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  "flex items-center gap-1.5 rounded-md px-2.5 py-1.5 text-xs font-medium transition-colors",
                  isActive
                    ? "bg-zinc-900 text-emerald-400"
                    : "text-zinc-500 hover:bg-zinc-900/60 hover:text-zinc-300"
                )}
              >
                <Icon className="h-3.5 w-3.5" />
                <span className="hidden md:inline">{tab.label}</span>
              </button>
            );
          })}
        </nav>
      </header>

      <div className="flex min-h-0 flex-1">
        {/* Left: file tree */}
        {sidebarOpen && (
          <aside className="hidden w-64 shrink-0 flex-col border-r border-zinc-800/80 sm:flex">
            {tree.isLoading && <PanelLoader label="Loading file tree…" />}
            {tree.error && (
              <PanelError
                message={
                  tree.error instanceof Error
                    ? tree.error.message
                    : "Failed to load the repository tree."
                }
              />
            )}
            {tree.data && (
              <RepositoryTree
                tree={tree.data}
                selectedPath={selectedFile}
                onSelectFile={openFile}
              />
            )}
          </aside>
        )}

        {/* Center: active tab */}
        <main className="min-w-0 flex-1">
          <Suspense fallback={<PanelLoader label="Loading…" />}>
            {activeTab === "code" && (
              <CodeViewer repoName={repoName} filePath={selectedFile} />
            )}
            {activeTab === "graph" && (
              <GraphCanvas repoName={repoName} active />
            )}
            {activeTab === "search" && (
              <SearchPanel repoName={repoName} active onOpenFile={openFile} />
            )}
            {activeTab === "stats" && (
              <StatisticsPanel repoName={repoName} active />
            )}
            {activeTab === "chat" && <ChatPanel repoName={repoName} />}
          </Suspense>
        </main>

        {/* Right: summary rail (hidden on smaller screens and on graph tab) */}
        {activeTab !== "graph" && (
          <aside className="hidden w-60 shrink-0 border-l border-zinc-800/80 xl:block">
            <SummaryRail repoName={repoName} />
          </aside>
        )}
      </div>
    </div>
  );
}
