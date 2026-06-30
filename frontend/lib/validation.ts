/**
 * Validates and parses GitHub repository URLs.
 *
 * repo_name is derived client-side as the final path segment of the URL
 * (e.g. https://github.com/pallets/flask -> "flask"). This is a frontend
 * convention only — confirm with backend if repo_name resolution ever
 * needs to change.
 */

const GITHUB_REPO_URL_PATTERN =
  /^https:\/\/github\.com\/([a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?)\/([a-zA-Z0-9._-]+?)(?:\.git)?\/?$/;

export function isValidGithubRepoUrl(url: string): boolean {
  return GITHUB_REPO_URL_PATTERN.test(url.trim());
}

export function parseRepoNameFromUrl(url: string): string {
  const match = url.trim().match(GITHUB_REPO_URL_PATTERN);
  if (!match) {
    throw new Error("Invalid GitHub repository URL");
  }
  return match[2];
}
