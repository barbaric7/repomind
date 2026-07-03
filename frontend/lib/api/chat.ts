import type { ChatHistoryMessage, ChatResponse } from "@/types/chat";
import { apiFetch } from "./client";

/** POST /github/chat/{repo_name} */
export function sendChatMessage(
  repoName: string,
  message: string,
  history: ChatHistoryMessage[] = []
): Promise<ChatResponse> {
  return apiFetch<ChatResponse>(
    `/github/chat/${encodeURIComponent(repoName)}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history }),
    }
  );
}
