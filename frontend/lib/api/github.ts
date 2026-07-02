import type { CloneRepoResponse, RepoSummary } from "@/types/repo";
import { apiFetch } from "./client";

/** POST /github/clone */
export function cloneRepository(url: string): Promise<CloneRepoResponse> {
  return apiFetch<CloneRepoResponse>("/github/clone", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
}

/** GET /github/analyze/{repo_name} */
export function analyzeRepository(repoName: string): Promise<RepoSummary> {
  return apiFetch<RepoSummary>(
    `/github/analyze/${encodeURIComponent(repoName)}`
  );
}
