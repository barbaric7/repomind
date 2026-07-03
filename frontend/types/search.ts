/** GET /github/search/{repo_name}?q=&type=&limit= */

export interface SearchResult {
  type: string;
  name: string;
  file: string;
  line: number;
  class_name?: string | null;
  is_async?: boolean;
  parameters?: string[];
  bases?: string[];
  is_enum?: boolean;
  scope?: string;
  module?: string;
  symbol?: string | null;
  target?: string;
  loc?: number;
}

export interface SearchResponse {
  query: string;
  type: string | null;
  total: number;
  results: SearchResult[];
}
