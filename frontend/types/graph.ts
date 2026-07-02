/** GET /github/graph/{repo_name} */

export interface GraphNode {
  id: string;
  type: string;
  /** Human-readable symbol name; optional while the backend evolves. */
  name?: string | null;
}

export interface GraphEdge {
  source: string;
  target: string;
  relation: string;
}

export interface GraphResponse {
  nodes: GraphNode[];
  edges: GraphEdge[];
}
