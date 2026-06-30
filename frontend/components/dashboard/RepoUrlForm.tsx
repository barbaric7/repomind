"use client";

import { useState, type FormEvent } from "react";
import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

interface RepoUrlFormProps {
  isLoading: boolean;
  onSubmit: (url: string) => void;
}

export function RepoUrlForm({ isLoading, onSubmit }: RepoUrlFormProps) {
  const [url, setUrl] = useState("");

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit(url);
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-3 sm:flex-row">
      <Input
        type="text"
        value={url}
        onChange={(event) => setUrl(event.target.value)}
        placeholder="https://github.com/owner/repo"
        disabled={isLoading}
        aria-label="GitHub repository URL"
        className="border-zinc-800 bg-zinc-900 font-mono text-sm text-zinc-100 placeholder:text-zinc-600 focus-visible:ring-emerald-500"
      />
      <Button
        type="submit"
        disabled={isLoading || url.trim().length === 0}
        className="shrink-0 bg-emerald-600 text-zinc-50 hover:bg-emerald-500 disabled:opacity-50"
      >
        {isLoading ? (
          <>
            <Loader2 className="mr-2 h-4 w-4 animate-spin" />
            Analyzing
          </>
        ) : (
          "Analyze Repository"
        )}
      </Button>
    </form>
  );
}
