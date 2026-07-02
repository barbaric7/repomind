"use client";

import { useQuery } from "@tanstack/react-query";
import { analyzeRepository } from "@/lib/api/github";
import { fetchFileContent, fetchRepositoryTree } from "@/lib/api/repository";
import { fetchRepositoryGraph } from "@/lib/api/graph";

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
  });
}
