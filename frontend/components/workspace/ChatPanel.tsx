"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { AlertCircle, Loader2, MessageSquare, Send, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";
import { sendChatMessage } from "@/lib/api/chat";
import { ApiError } from "@/lib/api/client";
import { UnsupportedLanguage } from "@/components/shared/UnsupportedLanguage";
import type { ChatHistoryMessage } from "@/types/chat";

const SUGGESTED_QUESTIONS = [
  "Explain the overall architecture.",
  "What are the main classes and what do they do?",
  "Which functions are called the most?",
  "Summarize this repository.",
];

interface ChatPanelProps {
  repoName: string;
}

/** Backed by POST /github/chat — repository-aware AI assistant. */
export function ChatPanel({ repoName }: ChatPanelProps) {
  const [messages, setMessages] = useState<ChatHistoryMessage[]>([]);
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isSending]);

  async function sendMessage(text: string) {
    const trimmed = text.trim();
    if (!trimmed || isSending) return;

    setError(null);
    setInput("");
    const nextMessages: ChatHistoryMessage[] = [
      ...messages,
      { role: "user", content: trimmed },
    ];
    setMessages(nextMessages);
    setIsSending(true);

    try {
      const response = await sendChatMessage(
        repoName,
        trimmed,
        messages.slice(-6)
      );
      setMessages([
        ...nextMessages,
        { role: "assistant", content: response.answer },
      ]);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err);
      } else {
        setError(
          new ApiError("Something went wrong. Try again.", "unknown", 0)
        );
      }
    } finally {
      setIsSending(false);
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void sendMessage(input);
  }

  if (error?.code === "unsupported_language") {
    return (
      <UnsupportedLanguage language={error.language} message={error.message} />
    );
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
                Answers are grounded in the repository&apos;s knowledge graph.
              </p>
            </div>
            <div className="grid w-full max-w-md grid-cols-1 gap-2 sm:grid-cols-2">
              {SUGGESTED_QUESTIONS.map((question) => (
                <button
                  key={question}
                  type="button"
                  onClick={() => void sendMessage(question)}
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
                    "max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-2.5 text-sm leading-relaxed",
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

            {isSending && (
              <div className="flex justify-start">
                <div className="flex items-center gap-2 rounded-2xl border border-zinc-800/80 bg-zinc-900/60 px-4 py-3 text-xs text-zinc-500">
                  <Loader2 className="h-3.5 w-3.5 animate-spin text-emerald-500" />
                  Reading the repository…
                </div>
              </div>
            )}

            {error && (
              <div className="mx-auto flex max-w-md items-start gap-2 rounded-lg border border-red-900/50 bg-red-950/30 px-3 py-2.5 text-xs text-red-300">
                <AlertCircle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                <span>{error.message}</span>
              </div>
            )}

            <div ref={bottomRef} />
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="border-t border-zinc-800/80 p-3">
        <div className="mx-auto flex max-w-2xl items-center gap-2">
          <input
            type="text"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder={`Ask about ${repoName}…`}
            disabled={isSending}
            className="flex-1 rounded-lg border border-zinc-800 bg-zinc-900/60 px-3.5 py-2.5 text-sm text-zinc-200 placeholder:text-zinc-600 focus:border-emerald-600/50 focus:outline-none disabled:opacity-60"
          />
          <button
            type="submit"
            disabled={input.trim().length === 0 || isSending}
            className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-emerald-600 text-zinc-50 transition-colors hover:bg-emerald-500 disabled:opacity-40"
            aria-label="Send message"
          >
            {isSending ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Send className="h-4 w-4" />
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
