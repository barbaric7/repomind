"use client";

import { memo, useMemo, useState } from "react";
import {
  ChevronDown,
  ChevronRight,
  File,
  FileCode2,
  FileJson,
  FileText,
  Folder,
  FolderOpen,
  Search,
} from "lucide-react";
import { cn } from "@/lib/utils";
import type { TreeNode } from "@/types/tree";

const CODE_EXTENSIONS = new Set([
  "py", "js", "jsx", "ts", "tsx", "java", "c", "h", "cpp", "cc", "hpp",
  "cs", "go", "rs", "rb", "php", "swift", "kt", "scala", "sh", "scm",
]);

function FileIcon({ name, className }: { name: string; className?: string }) {
  const ext = name.split(".").pop()?.toLowerCase() ?? "";
  if (ext === "json" || ext === "yaml" || ext === "yml" || ext === "toml") {
    return <FileJson className={className} />;
  }
  if (ext === "md" || ext === "txt" || ext === "rst") {
    return <FileText className={className} />;
  }
  if (CODE_EXTENSIONS.has(ext)) return <FileCode2 className={className} />;
  return <File className={className} />;
}

interface TreeRowProps {
  node: TreeNode;
  path: string;
  depth: number;
  selectedPath: string | null;
  filter: string;
  onSelectFile: (path: string) => void;
}

/** Returns true if this node or any descendant matches the filter. */
function matchesFilter(node: TreeNode, filter: string): boolean {
  if (node.name.toLowerCase().includes(filter)) return true;
  return node.children?.some((child) => matchesFilter(child, filter)) ?? false;
}

const TreeRow = memo(function TreeRow({
  node,
  path,
  depth,
  selectedPath,
  filter,
  onSelectFile,
}: TreeRowProps) {
  const [open, setOpen] = useState(depth === 0);
  const isDirectory = node.type === "directory";
  const isFiltering = filter.length > 0;

  if (isFiltering && !matchesFilter(node, filter)) return null;

  const expanded = isFiltering || open;
  const isSelected = !isDirectory && selectedPath === path;

  return (
    <div>
      <button
        type="button"
        onClick={() =>
          isDirectory ? setOpen((prev) => !prev) : onSelectFile(path)
        }
        className={cn(
          "flex w-full items-center gap-1.5 rounded-md py-1 pr-2 text-left text-[13px] transition-colors",
          isSelected
            ? "bg-emerald-500/10 text-emerald-300"
            : "text-zinc-400 hover:bg-zinc-900 hover:text-zinc-200"
        )}
        style={{ paddingLeft: `${depth * 12 + 8}px` }}
        title={path}
      >
        {isDirectory ? (
          expanded ? (
            <ChevronDown className="h-3.5 w-3.5 shrink-0 text-zinc-600" />
          ) : (
            <ChevronRight className="h-3.5 w-3.5 shrink-0 text-zinc-600" />
          )
        ) : (
          <span className="w-3.5 shrink-0" />
        )}
        {isDirectory ? (
          expanded ? (
            <FolderOpen className="h-3.5 w-3.5 shrink-0 text-emerald-500/70" />
          ) : (
            <Folder className="h-3.5 w-3.5 shrink-0 text-emerald-500/70" />
          )
        ) : (
          <FileIcon
            name={node.name}
            className="h-3.5 w-3.5 shrink-0 text-zinc-500"
          />
        )}
        <span className="truncate">{node.name}</span>
      </button>

      {isDirectory && expanded && node.children && (
        <div>
          {node.children.map((child) => (
            <TreeRow
              key={`${path}/${child.name}`}
              node={child}
              path={`${path}/${child.name}`}
              depth={depth + 1}
              selectedPath={selectedPath}
              filter={filter}
              onSelectFile={onSelectFile}
            />
          ))}
        </div>
      )}
    </div>
  );
});

interface RepositoryTreeProps {
  tree: TreeNode[];
  selectedPath: string | null;
  onSelectFile: (path: string) => void;
}

export function RepositoryTree({
  tree,
  selectedPath,
  onSelectFile,
}: RepositoryTreeProps) {
  const [query, setQuery] = useState("");
  const filter = useMemo(() => query.trim().toLowerCase(), [query]);

  return (
    <div className="flex h-full flex-col">
      <div className="border-b border-zinc-800/80 p-2">
        <div className="relative">
          <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-zinc-600" />
          <input
            type="text"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Filter files…"
            className="w-full rounded-md border border-zinc-800 bg-zinc-900/60 py-1.5 pl-8 pr-2 text-xs text-zinc-200 placeholder:text-zinc-600 focus:border-emerald-600/50 focus:outline-none"
          />
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-1.5">
        {tree.map((node) => (
          <TreeRow
            key={node.name}
            node={node}
            path={node.name}
            depth={0}
            selectedPath={selectedPath}
            filter={filter}
            onSelectFile={onSelectFile}
          />
        ))}
      </div>
    </div>
  );
}
