"use client";

import Link from "next/link";
import { Construction, FolderTree } from "lucide-react";

interface UnsupportedLanguageProps {
  /** Language name from the backend, e.g. "Go", "Java". May be null. */
  language?: string | null;
  message?: string;
  /** Optional: let the user still browse files. */
  onBrowseFiles?: () => void;
}

/**
 * Friendly full-panel state for repositories RepoMind can't analyze yet.
 * Rendered whenever the backend returns error code "unsupported_language".
 */
export function UnsupportedLanguage({
  language,
  message,
  onBrowseFiles,
}: UnsupportedLanguageProps) {
  const title = language
    ? `${language} support is coming soon`
    : "This repository can't be analyzed yet";

  // Avoid repeating the title when the backend message says the same thing.
  const detail =
    message && message.toLowerCase() !== `${title.toLowerCase()}.` &&
    message.toLowerCase() !== title.toLowerCase()
      ? message
      : "RepoMind currently analyzes Python repositories. More languages are on the roadmap.";

  return (
    <div className="flex h-full flex-col items-center justify-center gap-5 px-6 text-center">
      <div className="flex h-14 w-14 items-center justify-center rounded-2xl border border-amber-500/20 bg-amber-500/10 text-amber-400">
        <Construction className="h-6 w-6" />
      </div>

      <div>
        <h2 className="text-lg font-semibold text-zinc-100">{title}</h2>
        <p className="mx-auto mt-2 max-w-md text-sm leading-relaxed text-zinc-500">
          {detail}
        </p>
        <p className="mx-auto mt-1 max-w-md text-xs text-zinc-600">
          You can still browse the file tree and read the source code.
        </p>
      </div>

      <div className="flex flex-wrap items-center justify-center gap-2">
        {onBrowseFiles && (
          <button
            type="button"
            onClick={onBrowseFiles}
            className="flex items-center gap-1.5 rounded-md border border-zinc-800 px-3.5 py-2 text-sm text-zinc-300 transition-colors hover:border-zinc-700 hover:text-zinc-100"
          >
            <FolderTree className="h-3.5 w-3.5" />
            Browse files
          </button>
        )}
        <Link
          href="/"
          className="rounded-md bg-emerald-600 px-3.5 py-2 text-sm font-medium text-zinc-50 transition-colors hover:bg-emerald-500"
        >
          Try a Python repository
        </Link>
      </div>
    </div>
  );
}
