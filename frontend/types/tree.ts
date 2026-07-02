/** GET /github/tree/{repo_name} */

export interface TreeNode {
  name: string;
  type: "directory" | "file";
  children?: TreeNode[];
}

export interface TreeResponse {
  tree?: TreeNode[];
  error?: string;
}

/** GET /github/file/{repo_name}?path= */
export interface FileResponse {
  content: string;
}
