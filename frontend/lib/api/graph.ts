import type { GraphResponse } from "@/types/graph";
import { apiFetch } from "./client";

/** GET /github/graph/{repo_name} */
export function fetchRepositoryGraph(repoName: string): Promise<GraphResponse> {
  return apiFetch<GraphResponse>(
    `/github/graph/${encodeURIComponent(repoName)}`
  );
}
