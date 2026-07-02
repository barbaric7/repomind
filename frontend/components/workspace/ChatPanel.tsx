"use client";

import { useState, type FormEvent } from "react";
import { MessageSquare, Send, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

const SUGGESTED_QUESTIONS = [
  "Explain the overall architecture.",
  "Where is authentication handled?",
  "Which file contains the entry point?",
  "Show me the main data flow.",
];

interface ChatPanelProps {
  repoName: string;
}

/**
 * Chat UI shell. POST /chat is not available yet — messages get a
 * placeholder response until the backend endpoint ships.
 */
export function ChatPanel({ repoName }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");

  function sendMessage(text: string) {
    const trimmed = text.trim();
    if (!trimmed) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", content: trimmed },
      {
        role: "assistant",
        content:
          "The AI chat backend (POST /chat) isn't available yet. Once it ships, I'll answer questions about this repository using its knowledge graph — with streaming responses and full repository context.",
      },
    ]);
    setInput("");
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    sendMessage(input);
  }

  return (
    <div className="flex h-full flex-col">
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-4">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-zinc-800 bg-zinc-900/60 text-emerald-400">
              <Sparkles className="h-4.5 w-4.5" />
            </div>
            <div className="text-center">
              <p className="text-sm font-medium text-zinc-300">
                Ask RepoMind about{" "}
                <span className="font-mono text-emerald-400">{repoName}</span>
              </p>
              <p className="mt-1 text-xs text-zinc-500">
                AI chat is coming soon — the interface is ready for the backend.
              </p>
            </div>
            <div className="grid w-full max-w-md grid-cols-1 gap-2 sm:grid-cols-2">
              {SUGGESTED_QUESTIONS.map((question) => (
                <button
                  key={question}
                  type="button"
                  onClick={() => sendMessage(question)}
                  className="rounded-lg border border-zinc-800/80 bg-zinc-900/40 px-3 py-2.5 text-left text-xs text-zinc-400 transition-colors hover:border-zinc-700 hover:text-zinc-200"
                >
                  {question}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="mx-auto max-w-2xl space-y-4">
            {messages.map((message, index) => (
              <div
                key={index}
                className={cn(
                  "flex",
                  message.role === "user" ? "justify-end" : "justify-start"
                )}
              >
                <div
                  className={cn(
                    "max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed",
                    message.role === "user"
                      ? "bg-emerald-600/90 text-zinc-50"
                      : "border border-zinc-800/80 bg-zinc-900/60 text-zinc-300"
                  )}
                >
                  {message.role === "assistant" && (
                    <span className="mb-1 flex items-center gap-1.5 text-[10px] font-medium uppercase tracking-wide text-zinc-500">
                      <MessageSquare className="h-3 w-3" />
                      RepoMind
                    </span>
                  )}
                  {message.content}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <form
        onSubmit={handleSubmit}
        className="border-t border-zinc-800/80 p-3"
      >
        <div className="mx-auto flex max-w-2xl items-center gap-2">
          <input
            type="text"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder={`Ask about ${repoName}…`}
            className="flex-1 rounded-lg border border-zinc-800 bg-zinc-900/60 px-3.5 py-2.5 text-sm text-zinc-200 placeholder:text-zinc-600 focus:border-emerald-600/50 focus:outline-none"
          />
          <button
            type="submit"
            disabled={input.trim().length === 0}
            className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-emerald-600 text-zinc-50 transition-colors hover:bg-emerald-500 disabled:opacity-40"
            aria-label="Send message"
          >
            <Send className="h-4 w-4" />
          </button>
        </div>
      </form>
    </div>
  );
}
