import type { FileResponse, TreeNode, TreeResponse } from "@/types/tree";
import { apiFetch } from "./client";

/** Directories that are noise in the UI (backend returns the raw clone). */
const HIDDEN_DIRECTORIES = new Set([".git"]);

function pruneTree(nodes: TreeNode[]): TreeNode[] {
  return nodes
    .filter(
      (node) =>
        !(node.type === "directory" && HIDDEN_DIRECTORIES.has(node.name))
    )
    .map((node) =>
      node.children ? { ...node, children: pruneTree(node.children) } : node
    );
}

/** GET /github/tree/{repo_name} */
export async function fetchRepositoryTree(
  repoName: string
): Promise<TreeNode[]> {
  const data = await apiFetch<TreeResponse>(
    `/github/tree/${encodeURIComponent(repoName)}`
  );

  if (data.error) {
    throw new Error(data.error);
  }

  return pruneTree(data.tree ?? []);
}

/** GET /github/file/{repo_name}?path= */
export async function fetchFileContent(
  repoName: string,
  path: string
): Promise<string> {
  const data = await apiFetch<FileResponse>(
    `/github/file/${encodeURIComponent(repoName)}?path=${encodeURIComponent(path)}`
  );

  return data.content;
}
