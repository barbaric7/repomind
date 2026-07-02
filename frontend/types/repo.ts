/**
 * Types mirroring the backend API contracts.
 * Backend is under active development — keep fields optional/defensive
 * rather than assuming a frozen contract.
 */

export interface CloneRepoRequest {
  url: string;
}

export interface CloneRepoResponse {
  status: string;
  path: string;
}

/** GET /github/analyze/{repo_name} — repository summary counts. */
export interface RepoSummary {
  functions?: number;
  classes?: number;
  imports?: number;
  calls?: number;
  variables?: number;
  [key: string]: number | undefined;
}

export type AnalysisStatus =
  | "idle"
  | "cloning"
  | "analyzing"
  | "success"
  | "error";
