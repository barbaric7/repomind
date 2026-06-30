"use client";

import { useCallback, useState } from "react";
import { analyzeRepository, cloneRepository } from "@/lib/api/github";
import { isValidGithubRepoUrl, parseRepoNameFromUrl } from "@/lib/validation";
import type { AnalysisStatus, AnalyzeRepoResponse } from "@/types/repo";

interface UseAnalyzeRepoResult {
  status: AnalysisStatus;
  data: AnalyzeRepoResponse | null;
  error: string | null;
  isLoading: boolean;
  runAnalysis: (url: string) => Promise<void>;
}

/**
 * Drives the single-button "Clone -> Analyze" flow.
 * Validation happens client-side before any network call; everything
 * after that talks to the backend exactly as documented.
 */
export function useAnalyzeRepo(): UseAnalyzeRepoResult {
  const [status, setStatus] = useState<AnalysisStatus>("idle");
  const [data, setData] = useState<AnalyzeRepoResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const runAnalysis = useCallback(async (url: string) => {
    setError(null);
    setData(null);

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

      setStatus("analyzing");
      const result = await analyzeRepository(repoName);

      setData(result);
      setStatus("success");
    } catch (err) {
      setStatus("error");
      setError(
        err instanceof Error ? err.message : "Something went wrong. Try again."
      );
    }
  }, []);

  return {
    status,
    data,
    error,
    isLoading: status === "cloning" || status === "analyzing",
    runAnalysis,
  };
}
