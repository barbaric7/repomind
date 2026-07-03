"use client";

import { useQuery } from "@tanstack/react-query";
import { analyzeRepository } from "@/lib/api/github";
import { fetchFileContent, fetchRepositoryTree } from "@/lib/api/repository";
import { fetchRepositoryGraph } from "@/lib/api/graph";
import { searchRepository } from "@/lib/api/search";
import { fetchStatistics } from "@/lib/api/statistics";
import { isUnsupportedLanguage } from "@/lib/api/client";

/** Don't retry errors that will never succeed (unsupported repos). */
function retryUnlessUnsupported(failureCount: number, error: unknown) {
  if (isUnsupportedLanguage(error)) return false;
  return failureCount < 1;
}

export function useRepoTree(repoName: string) {
  return useQuery({
    queryKey: ["tree", repoName],
    queryFn: () => fetchRepositoryTree(repoName),
    enabled: repoName.length > 0,
  });
}

export function useRepoSummary(repoName: string) {
  return useQuery({
    queryKey: ["summary", repoName],
    queryFn: () => analyzeRepository(repoName),
    enabled: repoName.length > 0,
    retry: retryUnlessUnsupported,
  });
}

export function useFileContent(repoName: string, path: string | null) {
  return useQuery({
    queryKey: ["file", repoName, path],
    queryFn: () => fetchFileContent(repoName, path as string),
    enabled: repoName.length > 0 && !!path,
  });
}

export function useRepoGraph(repoName: string, enabled: boolean) {
  return useQuery({
    queryKey: ["graph", repoName],
    queryFn: () => fetchRepositoryGraph(repoName),
    enabled: repoName.length > 0 && enabled,
    retry: retryUnlessUnsupported,
  });
}

export function useRepoSearch(
  repoName: string,
  query: string,
  type: string | null,
  enabled: boolean
) {
  return useQuery({
    queryKey: ["search", repoName, query, type],
    queryFn: () => searchRepository(repoName, query, type, 100),
    enabled: repoName.length > 0 && enabled,
    retry: retryUnlessUnsupported,
    placeholderData: (previous) => previous,
  });
}

export function useRepoStatistics(repoName: string, enabled: boolean) {
  return useQuery({
    queryKey: ["statistics", repoName],
    queryFn: () => fetchStatistics(repoName),
    enabled: repoName.length > 0 && enabled,
    retry: retryUnlessUnsupported,
  });
}
