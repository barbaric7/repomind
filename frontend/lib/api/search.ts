import type { SearchResponse } from "@/types/search";
import { apiFetch } from "./client";

/** GET /github/search/{repo_name} */
export function searchRepository(
  repoName: string,
  query: string,
  type?: string | null,
  limit = 50
): Promise<SearchResponse> {
  const params = new URLSearchParams({ q: query, limit: String(limit) });
  if (type) params.set("type", type);

  return apiFetch<SearchResponse>(
    `/github/search/${encodeURIComponent(repoName)}?${params.toString()}`
  );
}
