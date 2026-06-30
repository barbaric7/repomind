/**
 * Types mirroring the backend API contracts exactly.
 * Do not add fields the backend doesn't return — see /github/clone and
 * /github/analyze/{repo_name} in the API docs.
 */

export interface CloneRepoRequest {
  url: string;
}

export interface CloneRepoResponse {
  status: string;
  path: string;
}

export interface AnalyzeRepoResponse {
  functions: number;
  classes: number;
  imports: number;
}

export type AnalysisStatus =
  | "idle"
  | "cloning"
  | "analyzing"
  | "success"
  | "error";
