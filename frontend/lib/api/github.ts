import type { AnalyzeRepoResponse, CloneRepoResponse } from "@/types/repo";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL;

if (!API_BASE_URL && typeof window !== "undefined") {
  // eslint-disable-next-line no-console
  console.warn(
    "NEXT_PUBLIC_API_BASE_URL is not set. Requests to the backend will fail."
  );
}

/**
 * Backend error response shape isn't fixed yet, so this extracts a message
 * defensively rather than assuming a JSON contract.
 */
async function parseErrorMessage(response: Response): Promise<string> {
  try {
    const data: unknown = await response.json();
    if (data && typeof data === "object") {
      const record = data as Record<string, unknown>;
      const message = record.message ?? record.error ?? record.detail;
      if (typeof message === "string" && message.trim().length > 0) {
        return message;
      }
    }
  } catch {
    // Body wasn't JSON (or was empty) — fall through to a generic message.
  }
  return `Request failed with status ${response.status}`;
}

export async function cloneRepository(
  url: string
): Promise<CloneRepoResponse> {
  const response = await fetch(`${API_BASE_URL}/github/clone`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });

  if (!response.ok) {
    throw new Error(await parseErrorMessage(response));
  }

  return (await response.json()) as CloneRepoResponse;
}

export async function analyzeRepository(
  repoName: string
): Promise<AnalyzeRepoResponse> {
  const response = await fetch(
    `${API_BASE_URL}/github/analyze/${encodeURIComponent(repoName)}`,
    { method: "GET" }
  );

  if (!response.ok) {
    throw new Error(await parseErrorMessage(response));
  }

  return (await response.json()) as AnalyzeRepoResponse;
}
