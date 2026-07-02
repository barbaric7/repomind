"use client";

import dynamic from "next/dynamic";
import { FileCode2 } from "lucide-react";
import { detectLanguage } from "@/lib/language";
import { useFileContent } from "@/hooks/useRepoQueries";
import { PanelEmpty, PanelError, PanelLoader } from "@/components/shared/PanelState";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), {
  ssr: false,
  loading: () => <PanelLoader label="Loading editor…" />,
});

interface CodeViewerProps {
  repoName: string;
  filePath: string | null;
}

export function CodeViewer({ repoName, filePath }: CodeViewerProps) {
  const { data, isLoading, error } = useFileContent(repoName, filePath);

  if (!filePath) {
    return (
      <PanelEmpty
        icon={FileCode2}
        title="No file selected"
        description="Pick a file from the repository tree to view its source code."
      />
    );
  }

  if (isLoading) return <PanelLoader label={`Opening ${filePath}…`} />;

  if (error) {
    return (
      <PanelError
        message={error instanceof Error ? error.message : "Failed to load file."}
      />
    );
  }

  return (
    <div className="flex h-full flex-col">
      <div className="flex h-9 shrink-0 items-center gap-2 border-b border-zinc-800/80 px-3">
        <FileCode2 className="h-3.5 w-3.5 text-zinc-500" />
        <div className="flex items-center gap-1 truncate font-mono text-xs text-zinc-400">
          {filePath.split("/").map((segment, index, parts) => (
            <span key={index} className="flex items-center gap-1">
              {index > 0 && <span className="text-zinc-700">/</span>}
              <span
                className={
                  index === parts.length - 1 ? "text-zinc-200" : undefined
                }
              >
                {segment}
              </span>
            </span>
          ))}
        </div>
      </div>
      <div className="min-h-0 flex-1">
        <MonacoEditor
          height="100%"
          theme="vs-dark"
          language={detectLanguage(filePath)}
          value={data ?? ""}
          options={{
            readOnly: true,
            minimap: { enabled: true },
            fontSize: 13,
            lineNumbers: "on",
            scrollBeyondLastLine: false,
            renderLineHighlight: "none",
            smoothScrolling: true,
            padding: { top: 12 },
            fontFamily: "var(--font-geist-mono), ui-monospace, monospace",
            largeFileOptimizations: true,
          }}
        />
      </div>
    </div>
  );
}
