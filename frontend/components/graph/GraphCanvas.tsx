"use client";

import { useCallback, useMemo, useState } from "react";
import {
  Background,
  Controls,
  MiniMap,
  ReactFlow,
  type Node,
  type NodeMouseHandler,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { Search } from "lucide-react";
import { useRepoGraph } from "@/hooks/useRepoQueries";
import { isUnsupportedLanguage } from "@/lib/api/client";
import { PanelError, PanelLoader } from "@/components/shared/PanelState";
import { UnsupportedLanguage } from "@/components/shared/UnsupportedLanguage";
import { layoutGraph, nodeStyle, NODE_STYLES } from "./graph-utils";
import { SymbolInspector } from "./SymbolInspector";
import type { GraphNode } from "@/types/graph";

const MAX_RENDERED_NODES = 350;

/** For big graphs, start with the structural skeleton instead of everything. */
const DEFAULT_TYPES_FOR_LARGE_GRAPHS = ["File", "Class", "Repository", "Folder"];

interface GraphCanvasProps {
  repoName: string;
  active: boolean;
}

export function GraphCanvas({ repoName, active }: GraphCanvasProps) {
  const { data, isLoading, error } = useRepoGraph(repoName, active);
  const [query, setQuery] = useState("");
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [enabledTypes, setEnabledTypes] = useState<Set<string> | null>(null);

  const rawNodes = useMemo(() => data?.nodes ?? [], [data]);
  const rawEdges = useMemo(() => data?.edges ?? [], [data]);

  const nodesById = useMemo(() => {
    const map = new Map<string, GraphNode>();
    for (const node of rawNodes) map.set(node.id, node);
    return map;
  }, [rawNodes]);

  const nodeTypes = useMemo(() => {
    const counts = new Map<string, number>();
    for (const node of rawNodes) {
      counts.set(node.type, (counts.get(node.type) ?? 0) + 1);
    }
    return [...counts.entries()].sort((a, b) => b[1] - a[1]);
  }, [rawNodes]);

  // Default filters, derived (no effect needed): large graphs start with
  // the structural skeleton; small graphs show everything.
  const effectiveTypes = useMemo(() => {
    if (enabledTypes !== null) return enabledTypes;
    if (rawNodes.length === 0) return null;

    if (rawNodes.length > MAX_RENDERED_NODES) {
      const structural = new Set(
        DEFAULT_TYPES_FOR_LARGE_GRAPHS.filter((type) =>
          nodeTypes.some(([t]) => t === type)
        )
      );
      if (structural.size > 0) return structural;
    }

    return new Set(nodeTypes.map(([type]) => type));
  }, [enabledTypes, rawNodes, nodeTypes]);

  /** Filter + cap, then layout. Memoized — dagre is the expensive part. */
  const { nodes, edges } = useMemo(() => {
    let filtered = effectiveTypes
      ? rawNodes.filter((node) => effectiveTypes.has(node.type))
      : rawNodes;

    const trimmed = query.trim().toLowerCase();
    if (trimmed) {
      filtered = filtered.filter(
        (node) =>
          node.id.toLowerCase().includes(trimmed) ||
          (node.name ?? "").toLowerCase().includes(trimmed)
      );
    }

    filtered = filtered.slice(0, MAX_RENDERED_NODES);
    const visibleIds = new Set(filtered.map((node) => node.id));
    const visibleEdges = rawEdges.filter(
      (edge) => visibleIds.has(edge.source) && visibleIds.has(edge.target)
    );

    return layoutGraph(filtered, visibleEdges);
  }, [rawNodes, rawEdges, query, effectiveTypes]);

  /** Highlight the selected node and its direct neighbourhood. */
  const styledNodes = useMemo(() => {
    if (!selectedId) return nodes;

    const neighbours = new Set<string>([selectedId]);
    for (const edge of rawEdges) {
      if (edge.source === selectedId) neighbours.add(edge.target);
      if (edge.target === selectedId) neighbours.add(edge.source);
    }

    return nodes.map((node) => ({
      ...node,
      style: {
        ...node.style,
        opacity: neighbours.has(node.id) ? 1 : 0.15,
        boxShadow: node.id === selectedId ? "0 0 0 2px #10b981" : undefined,
      },
    }));
  }, [nodes, selectedId, rawEdges]);

  const handleNodeClick: NodeMouseHandler = useCallback(
    (_event, node: Node) => {
      setSelectedId(node.id);
    },
    []
  );

  const toggleType = useCallback(
    (type: string) => {
      setEnabledTypes((prev) => {
        // First interaction starts from the derived defaults.
        const next = new Set(prev ?? effectiveTypes ?? []);
        if (next.has(type)) {
          next.delete(type);
        } else {
          next.add(type);
        }
        return next;
      });
    },
    [effectiveTypes]
  );

  if (isLoading) return <PanelLoader label="Building knowledge graph…" />;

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
          error instanceof Error ? error.message : "Failed to load graph."
        }
      />
    );
  }

  if (rawNodes.length === 0) {
    return (
      <PanelError message="The backend returned an empty graph for this repository." />
    );
  }

  const selectedNode = selectedId ? nodesById.get(selectedId) : null;
  const totalMatching = effectiveTypes
    ? rawNodes.filter((node) => effectiveTypes.has(node.type)).length
    : rawNodes.length;

  return (
    <div className="flex h-full">
      <div className="relative min-w-0 flex-1">
        {/* Toolbar */}
        <div className="absolute left-3 top-3 z-10 flex flex-wrap items-center gap-2 pr-40">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-zinc-600" />
            <input
              type="text"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search nodes…"
              className="w-44 rounded-md border border-zinc-800 bg-zinc-950/90 py-1.5 pl-8 pr-2 text-xs text-zinc-200 backdrop-blur placeholder:text-zinc-600 focus:border-emerald-600/50 focus:outline-none"
            />
          </div>
          <div className="flex flex-wrap gap-1">
            {nodeTypes.map(([type, count]) => {
              const style = nodeStyle(type);
              const isActive = effectiveTypes?.has(type) ?? true;
              return (
                <button
                  key={type}
                  type="button"
                  onClick={() => toggleType(type)}
                  className="flex items-center gap-1.5 rounded-md border px-2 py-1 text-[10px] font-medium backdrop-blur transition-colors"
                  style={{
                    borderColor: isActive ? style.border : "#27272a",
                    background: isActive ? style.bg : "rgba(9,9,11,0.9)",
                    color: isActive ? style.text : "#52525b",
                  }}
                  title={
                    isActive ? `Hide ${type} nodes` : `Show ${type} nodes`
                  }
                >
                  <span
                    className="h-1.5 w-1.5 rounded-full"
                    style={{
                      background: isActive ? style.border : "#3f3f46",
                    }}
                  />
                  {type}
                  <span style={{ color: isActive ? style.text : "#3f3f46" }}>
                    {count}
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {totalMatching > MAX_RENDERED_NODES && (
          <div className="absolute bottom-3 left-3 z-10 rounded-md border border-zinc-800 bg-zinc-950/90 px-2.5 py-1.5 text-[10px] text-zinc-500 backdrop-blur">
            Showing {Math.min(nodes.length, MAX_RENDERED_NODES)} of{" "}
            {totalMatching} matching nodes — refine with search or type
            filters.
          </div>
        )}

        <ReactFlow
          key={`${effectiveTypes ? [...effectiveTypes].join(",") : "all"}-${query}`}
          nodes={styledNodes}
          edges={edges}
          onNodeClick={handleNodeClick}
          onPaneClick={() => setSelectedId(null)}
          fitView
          fitViewOptions={{ padding: 0.15, maxZoom: 1 }}
          minZoom={0.05}
          proOptions={{ hideAttribution: true }}
          colorMode="dark"
          nodesDraggable
          nodesConnectable={false}
          elementsSelectable
          onlyRenderVisibleElements
        >
          <Background color="#27272a" gap={24} size={1} />
          <Controls
            position="bottom-right"
            showInteractive={false}
            className="!border-zinc-800 !bg-zinc-950 [&>button]:!border-zinc-800 [&>button]:!bg-zinc-950 [&>button]:!text-zinc-400"
          />
          <MiniMap
            position="top-right"
            pannable
            zoomable
            className="!bg-zinc-950"
            maskColor="rgba(9,9,11,0.75)"
            nodeColor={(node) =>
              (
                NODE_STYLES[
                  (node.data as { nodeType?: string })?.nodeType ?? ""
                ] ?? NODE_STYLES.default
              ).border
            }
          />
        </ReactFlow>
      </div>

      {selectedNode && (
        <aside className="w-72 shrink-0 border-l border-zinc-800/80 bg-zinc-950">
          <SymbolInspector
            node={selectedNode}
            edges={rawEdges}
            nodesById={nodesById}
            onClose={() => setSelectedId(null)}
            onSelectNode={setSelectedId}
          />
        </aside>
      )}
    </div>
  );
}
