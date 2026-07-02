import Link from "next/link";
import { Network } from "lucide-react";

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 bg-zinc-950 px-6 text-center">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-zinc-800 bg-zinc-900/60 text-emerald-400">
        <Network className="h-5 w-5" />
      </div>
      <div>
        <p className="font-mono text-sm text-emerald-400">404</p>
        <h1 className="mt-1 text-xl font-semibold text-zinc-50">
          Page not found
        </h1>
        <p className="mt-2 max-w-sm text-sm text-zinc-500">
          This page doesn&apos;t exist. Head back and analyze a repository
          instead.
        </p>
      </div>
      <Link
        href="/"
        className="rounded-md bg-emerald-600 px-4 py-2 text-sm font-medium text-zinc-50 transition-colors hover:bg-emerald-500"
      >
        Back to RepoMind
      </Link>
    </div>
  );
}
