"use client";

import Link from "next/link";
import { AlertTriangle } from "lucide-react";

export default function ErrorPage({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 bg-zinc-950 px-6 text-center">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-zinc-800 bg-zinc-900/60 text-red-400">
        <AlertTriangle className="h-5 w-5" />
      </div>
      <div>
        <h1 className="text-xl font-semibold text-zinc-50">
          Something went wrong
        </h1>
        <p className="mt-2 max-w-sm text-sm text-zinc-500">
          {error.message || "An unexpected error occurred."}
        </p>
      </div>
      <div className="flex gap-2">
        <button
          type="button"
          onClick={reset}
          className="rounded-md bg-emerald-600 px-4 py-2 text-sm font-medium text-zinc-50 transition-colors hover:bg-emerald-500"
        >
          Try again
        </button>
        <Link
          href="/"
          className="rounded-md border border-zinc-800 px-4 py-2 text-sm text-zinc-300 transition-colors hover:border-zinc-700"
        >
          Go home
        </Link>
      </div>
    </div>
  );
}
