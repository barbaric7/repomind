/** POST /github/chat/{repo_name} */

export interface ChatHistoryMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ChatResponse {
  repository: string;
  question: string;
  answer: string;
  model: string;
}
