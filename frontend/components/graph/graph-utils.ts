import dagre from "dagre";
import { Position, type Edge, type Node } from "@xyflow/react";
import type { GraphEdge, GraphNode } from "@/types/graph";

/** Visual style per backend node type. Unknown types fall back to `default`. */
export const NODE_STYLES: Record<string, { bg: string; border: string; text: string }> = {
  Repository: { bg: "#052e22", border: "#10b981", text: "#6ee7b7" },
  Folder: { bg: "#1c1917", border: "#a8a29e", text: "#d6d3d1" },
  File: { bg: "#0c1a2e", border: "#3b82f6", text: "#93c5fd" },
  Class: { bg: "#2e1065", border: "#8b5cf6", text: "#c4b5fd" },
  Function: { bg: "#042f2e", border: "#14b8a6", text: "#5eead4" },
  Variable: { bg: "#292524", border: "#f59e0b", text: "#fcd34d" },
  Import: { bg: "#2d1220", border: "#ec4899", text: "#f9a8d4" },
  default: { bg: "#18181b", border: "#52525b", text: "#d4d4d8" },
};

export const EDGE_COLORS: Record<string, string> = {
  CONTAINS: "#3f3f46",
  CALLS: "#14b8a6",
  DECLARES: "#8b5cf6",
  IMPORTS: "#ec4899",
  INHERITS: "#f59e0b",
  RESOLVES_TO: "#3b82f6",
  DEPENDS_ON: "#10b981",
};

export function nodeStyle(type: string) {
  return NODE_STYLES[type] ?? NODE_STYLES.default;
}

/** Human-readable label. Prefers backend-provided name, falls back to id. */
export function nodeLabel(node: GraphNode): string {
  if (node.name) return node.name;
  if (node.id.includes("/") || node.id.includes("\\")) {
    return node.id.split(/[/\\]/).pop() ?? node.id;
  }
  if (node.id.length > 18) {
    return `${node.type} ${node.id.slice(0, 8)}`;
  }
  return node.id;
}

const NODE_WIDTH = 172;
const NODE_HEIGHT = 40;

/** Lays out the raw backend graph with dagre and maps it to React Flow. */
export function layoutGraph(
  rawNodes: GraphNode[],
  rawEdges: GraphEdge[]
): { nodes: Node[]; edges: Edge[] } {
  const graph = new dagre.graphlib.Graph();
  graph.setDefaultEdgeLabel(() => ({}));
  graph.setGraph({ rankdir: "LR", nodesep: 24, ranksep: 90 });

  for (const node of rawNodes) {
    graph.setNode(node.id, { width: NODE_WIDTH, height: NODE_HEIGHT });
  }
  for (const edge of rawEdges) {
    graph.setEdge(edge.source, edge.target);
  }

  dagre.layout(graph);

  const nodes: Node[] = rawNodes.map((node) => {
    const position = graph.node(node.id);
    const style = nodeStyle(node.type);

    return {
      id: node.id,
      position: {
        x: (position?.x ?? 0) - NODE_WIDTH / 2,
        y: (position?.y ?? 0) - NODE_HEIGHT / 2,
      },
      data: { label: nodeLabel(node), nodeType: node.type, rawId: node.id },
      sourcePosition: Position.Right,
      targetPosition: Position.Left,
      style: {
        background: style.bg,
        border: `1px solid ${style.border}`,
        borderRadius: 8,
        color: style.text,
        fontSize: 11,
        fontFamily: "var(--font-geist-mono), monospace",
        width: NODE_WIDTH,
        padding: "8px 10px",
      },
    };
  });

  const edges: Edge[] = rawEdges.map((edge, index) => ({
    id: `${edge.source}-${edge.relation}-${edge.target}-${index}`,
    source: edge.source,
    target: edge.target,
    label: edge.relation,
    animated: edge.relation === "CALLS",
    style: {
      stroke: EDGE_COLORS[edge.relation] ?? "#3f3f46",
      strokeWidth: 1.2,
    },
    labelStyle: {
      fill: "#71717a",
      fontSize: 9,
      fontFamily: "var(--font-geist-mono), monospace",
    },
    labelBgStyle: { fill: "#09090b", fillOpacity: 0.8 },
  }));

  return { nodes, edges };
}
