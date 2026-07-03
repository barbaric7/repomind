/** GET /github/statistics/{repo_name} */

export interface StatisticsResponse {
  repository: string;
  language: string | null;
  metrics: Record<string, number>;
  charts: {
    node_distribution: Record<string, number>;
    relationship_distribution: Record<string, number>;
    largest_files: { file: string; loc: number }[];
    most_imported_modules: { module: string; count: number }[];
    most_called_functions: { function: string; count: number }[];
  };
}
