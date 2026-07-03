import type { StatisticsResponse } from "@/types/statistics";
import { apiFetch } from "./client";

/** GET /github/statistics/{repo_name} */
export function fetchStatistics(
  repoName: string
): Promise<StatisticsResponse> {
  return apiFetch<StatisticsResponse>(
    `/github/statistics/${encodeURIComponent(repoName)}`
  );
}
