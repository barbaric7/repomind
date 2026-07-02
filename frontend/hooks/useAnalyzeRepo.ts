"use client";

import { useCallback, useState } from "react";
import { useRouter } from "next/navigation";
import { cloneRepository } from "@/lib/api/github";
import { isValidGithubRepoUrl, parseRepoNameFromUrl } from "@/lib/validation";
import type { AnalysisStatus } from "@/types/repo";

interface UseAnalyzeRepoResult {
  status: AnalysisStatus;
  error: string | null;
  isLoading: boolean;
  runAnalysis: (url: string) => Promise<void>;
}

/**
 * Drives the "Clone -> open workspace" flow from the landing page.
 * Validation happens client-side before any network call; everything
 * after that talks to the backend exactly as documented.
 */
export function useAnalyzeRepo(): UseAnalyzeRepoResult {
  const router = useRouter();
  const [status, setStatus] = useState<AnalysisStatus>("idle");
  const [error, setError] = useState<string | null>(null);

  const runAnalysis = useCallback(
    async (url: string) => {
      setError(null);

      if (!isValidGithubRepoUrl(url)) {
        setStatus("error");
        setError(
          "Enter a valid GitHub repository URL, e.g. https://github.com/owner/repo"
        );
        return;
      }

      const repoName = parseRepoNameFromUrl(url);

      try {
        setStatus("cloning");
        await cloneRepository(url);

        setStatus("success");
        router.push(`/repo/${encodeURIComponent(repoName)}`);
      } catch (err) {
        setStatus("error");
        setError(
          err instanceof Error ? err.message : "Something went wrong. Try again."
        );
      }
    },
    [router]
  );

  return {
    status,
    error,
    isLoading: status === "cloning" || status === "analyzing",
    runAnalysis,
  };
}
