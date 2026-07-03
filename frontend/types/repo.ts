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
  repo_name?: string;
  already_cloned?: boolean;
  language?: string | null;
  supported?: boolean;
  message?: string;
}

/** GET /github/analyze/{repo_name} — repository summary. */
export interface RepoSummary {
  repository?: string;
  language?: string | null;
  supported?: boolean;
  files?: number;
  functions?: number;
  classes?: number;
  imports?: number;
  calls?: number;
  variables?: number;
  decorators?: number;
  attributes?: number;
  lines_of_code?: number;
  [key: string]: number | string | boolean | null | undefined;
}

export type AnalysisStatus =
  | "idle"
  | "cloning"
  | "analyzing"
  | "success"
  | "error";
