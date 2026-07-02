"use client";

import { X } from "lucide-react";
import { nodeLabel, nodeStyle } from "./graph-utils";
import type { GraphEdge, GraphNode } from "@/types/graph";

interface SymbolInspectorProps {
  node: GraphNode;
  edges: GraphEdge[];
  nodesById: Map<string, GraphNode>;
  onClose: () => void;
  onSelectNode: (id: string) => void;
}

function RelationList({
  title,
  items,
  onSelectNode,
  nodesById,
}: {
  title: string;
  items: { id: string; relation: string }[];
  onSelectNode: (id: string) => void;
  nodesById: Map<string, GraphNode>;
}) {
  if (items.length === 0) return null;

  return (
    <div>
      <p className="mb-1.5 text-[10px] font-medium uppercase tracking-wider text-zinc-600">
        {title}
      </p>
      <div className="space-y-1">
        {items.slice(0, 12).map((item, index) => {
          const target = nodesById.get(item.id);
          const style = nodeStyle(target?.type ?? "default");
          const label = target
            ? nodeLabel(target)
            : item.id.includes("/")
              ? item.id.split("/").pop()
              : item.id.slice(0, 24);
          return (
            <button
              key={`${item.id}-${index}`}
              type="button"
              onClick={() => onSelectNode(item.id)}
              className="flex w-full items-center gap-2 rounded-md border border-zinc-800/80 bg-zinc-900/50 px-2 py-1.5 text-left transition-colors hover:border-zinc-700"
            >
              <span
                className="h-1.5 w-1.5 shrink-0 rounded-full"
                style={{ background: style.border }}
              />
              <span className="truncate font-mono text-[11px] text-zinc-300">
                {label}
              </span>
              <span className="ml-auto shrink-0 text-[9px] uppercase tracking-wide text-zinc-600">
                {item.relation}
              </span>
            </button>
          );
        })}
        {items.length > 12 && (
          <p className="text-[10px] text-zinc-600">
            +{items.length - 12} more
          </p>
        )}
      </div>
    </div>
  );
}

export function SymbolInspector({
  node,
  edges,
  nodesById,
  onClose,
  onSelectNode,
}: SymbolInspectorProps) {
  const style = nodeStyle(node.type);

  const outgoing = edges
    .filter((edge) => edge.source === node.id)
    .map((edge) => ({ id: edge.target, relation: edge.relation }));
  const incoming = edges
    .filter((edge) => edge.target === node.id)
    .map((edge) => ({ id: edge.source, relation: edge.relation }));

  const label = nodeLabel(node);

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-start justify-between gap-2 border-b border-zinc-800/80 p-3">
        <div className="min-w-0">
          <span
            className="mb-1.5 inline-block rounded px-1.5 py-0.5 text-[10px] font-medium uppercase tracking-wide"
            style={{
              background: style.bg,
              color: style.text,
              border: `1px solid ${style.border}40`,
            }}
          >
            {node.type}
          </span>
          <p className="truncate font-mono text-sm text-zinc-100" title={node.id}>
            {label}
          </p>
          <p className="mt-0.5 truncate text-[10px] text-zinc-600" title={node.id}>
            {node.id}
          </p>
        </div>
        <button
          type="button"
          onClick={onClose}
          className="rounded-md p-1 text-zinc-600 transition-colors hover:bg-zinc-900 hover:text-zinc-300"
          aria-label="Close inspector"
        >
          <X className="h-3.5 w-3.5" />
        </button>
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto p-3">
        <RelationList
          title={`Outgoing · ${outgoing.length}`}
          items={outgoing}
          onSelectNode={onSelectNode}
          nodesById={nodesById}
        />
        <RelationList
          title={`Referenced by · ${incoming.length}`}
          items={incoming}
          onSelectNode={onSelectNode}
          nodesById={nodesById}
        />
        {outgoing.length === 0 && incoming.length === 0 && (
          <p className="text-xs text-zinc-600">
            This node has no relationships.
          </p>
        )}
      </div>
    </div>
  );
}
