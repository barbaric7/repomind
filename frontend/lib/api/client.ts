/**
 * Central fetch wrapper for the RepoMind backend.
 * All API modules go through `apiFetch` so error handling stays consistent.
 *
 * The backend returns structured errors:
 *   { "error": "unsupported_language", "message": "...", "language": "Go" }
 * These are surfaced as ApiError so the UI can branch on error codes.
 */

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  /** Backend error code, e.g. "unsupported_language", "repository_not_found". */
  code: string;
  status: number;
  /** Present on unsupported_language errors. */
  language?: string | null;

  constructor(
    message: string,
    code: string,
    status: number,
    language?: string | null
  ) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
    this.language = language;
  }
}

export function isUnsupportedLanguage(error: unknown): error is ApiError {
  return error instanceof ApiError && error.code === "unsupported_language";
}

async function toApiError(response: Response): Promise<ApiError> {
  let code = "request_failed";
  let message = `Request failed with status ${response.status}`;
  let language: string | null | undefined;

  try {
    const data: unknown = await response.json();
    if (data && typeof data === "object") {
      const record = data as Record<string, unknown>;
      if (typeof record.error === "string") code = record.error;
      const detail = record.message ?? record.detail;
      if (typeof detail === "string" && detail.trim().length > 0) {
        message = detail;
      }
      if (typeof record.language === "string") language = record.language;
    }
  } catch {
    // Body wasn't JSON — keep generic message.
  }

  return new ApiError(message, code, response.status, language);
}

export async function apiFetch<T>(
  path: string,
  init?: RequestInit
): Promise<T> {
  let response: Response;

  try {
    response = await fetch(`${API_BASE_URL}${path}`, init);
  } catch {
    throw new ApiError(
      `Could not reach the RepoMind backend at ${API_BASE_URL}. Is it running?`,
      "network_error",
      0
    );
  }

  if (!response.ok) {
    throw await toApiError(response);
  }

  return (await response.json()) as T;
}
