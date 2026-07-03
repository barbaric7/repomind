"use client";

import Link from "next/link";
import {
  ArrowRight,
  ArrowUpRight,
  Braces,
  FolderGit2,
  Network,
  ScanSearch,
} from "lucide-react";
import { RepoUrlForm } from "@/components/dashboard/RepoUrlForm";
import { ErrorBanner } from "@/components/dashboard/ErrorBanner";
import { useAnalyzeRepo } from "@/hooks/useAnalyzeRepo";

const FEATURES = [
  {
    icon: FolderGit2,
    title: "Instant repository cloning",
    description:
      "Point RepoMind at any public GitHub repository and it clones and indexes the codebase for you.",
  },
  {
    icon: Braces,
    title: "Deep code parsing",
    description:
      "Functions, classes, imports, calls and variables are extracted with tree-sitter grade parsers.",
  },
  {
    icon: Network,
    title: "Knowledge graph",
    description:
      "Every symbol becomes a node. Explore CONTAINS, CALLS, IMPORTS and DECLARES relationships visually.",
  },
  {
    icon: ScanSearch,
    title: "Repository intelligence",
    description:
      "Summaries, statistics and symbol indexes that turn an unfamiliar repo into a map you can read.",
  },
];

const STEPS = [
  {
    step: "01",
    title: "Paste a GitHub URL",
    description: "RepoMind clones the repository into its workspace.",
  },
  {
    step: "02",
    title: "Automatic analysis",
    description: "Parsers walk the codebase and build the symbol index.",
  },
  {
    step: "03",
    title: "Explore visually",
    description: "Browse code, the knowledge graph and repository statistics.",
  },
];

export default function LandingPage() {
  const { status, error, isLoading, runAnalysis } = useAnalyzeRepo();

  return (
    <div className="min-h-screen bg-zinc-950">
      {/* Navbar */}
      <header className="sticky top-0 z-20 border-b border-zinc-800/60 bg-zinc-950/80 backdrop-blur">
        <div className="mx-auto flex h-14 max-w-4xl items-center justify-between px-6">
          <Link
            href="/"
            className="flex items-center gap-2 font-mono text-sm font-semibold tracking-tight text-zinc-50"
          >
            <span className="flex h-6 w-6 items-center justify-center rounded-md bg-emerald-500/15 text-emerald-400">
              <Network className="h-3.5 w-3.5" />
            </span>
            RepoMind
          </Link>

          <nav className="flex items-center gap-1 text-[13px]">
            <Link
              href="/docs"
              className="rounded-md px-3 py-1.5 text-zinc-400 transition-colors hover:text-zinc-100"
            >
              Docs
            </Link>
            <Link
              href="/about"
              className="rounded-md px-3 py-1.5 text-zinc-400 transition-colors hover:text-zinc-100"
            >
              About
            </Link>
            <a
              href="https://github.com/barbaric7/repomind"
              target="_blank"
              rel="noreferrer"
              className="ml-2 flex items-center gap-1 rounded-md px-3 py-1.5 text-zinc-400 transition-colors hover:text-zinc-100"
            >
              GitHub
              <ArrowUpRight className="h-3 w-3" />
            </a>
          </nav>
        </div>
      </header>

      <main className="mx-auto max-w-4xl px-6">
        {/* Hero — left-aligned, editorial */}
        <section className="pb-24 pt-28">
          <p className="mb-6 font-mono text-xs tracking-widest text-emerald-400/80">
            $ repomind analyze
          </p>
          <h1 className="max-w-xl text-balance text-4xl font-semibold leading-[1.1] tracking-tight text-zinc-50 sm:text-5xl">
            Understand any codebase in minutes, not weeks.
          </h1>
          <p className="mt-5 max-w-lg text-pretty text-[15px] leading-relaxed text-zinc-400">
            RepoMind transforms a GitHub repository into a structured
            knowledge graph — browse the code, trace relationships and see
            the architecture at a glance.
          </p>

          <div className="mt-10 max-w-xl">
            <RepoUrlForm isLoading={isLoading} onSubmit={runAnalysis} />
            {status === "error" && error && <ErrorBanner message={error} />}
            <p className="mt-3 text-xs text-zinc-600">
              Try{" "}
              <button
                type="button"
                onClick={() => runAnalysis("https://github.com/pallets/flask")}
                className="font-mono text-zinc-500 underline decoration-zinc-700 underline-offset-2 transition-colors hover:text-emerald-400"
              >
                github.com/pallets/flask
              </button>
            </p>
          </div>
        </section>

        {/* Features — clean divided list, no cards */}
        <section className="border-t border-zinc-800/60 py-20">
          <div className="grid grid-cols-1 gap-x-16 gap-y-12 sm:grid-cols-2">
            {FEATURES.map((feature) => {
              const Icon = feature.icon;
              return (
                <div key={feature.title} className="flex gap-4">
                  <Icon className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400/90" />
                  <div>
                    <h3 className="text-sm font-medium text-zinc-100">
                      {feature.title}
                    </h3>
                    <p className="mt-1.5 text-sm leading-relaxed text-zinc-500">
                      {feature.description}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </section>

        {/* How it works — compact numbered rows */}
        <section className="border-t border-zinc-800/60 py-20">
          <div className="space-y-0 divide-y divide-zinc-800/60">
            {STEPS.map((item) => (
              <div
                key={item.step}
                className="flex items-baseline gap-6 py-5 first:pt-0 last:pb-0"
              >
                <span className="font-mono text-xs text-emerald-400/80">
                  {item.step}
                </span>
                <div className="flex flex-1 flex-col gap-1 sm:flex-row sm:items-baseline sm:justify-between">
                  <h3 className="text-sm font-medium text-zinc-100">
                    {item.title}
                  </h3>
                  <p className="text-sm text-zinc-500 sm:text-right">
                    {item.description}
                  </p>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-14">
            <a
              href="#top"
              onClick={(e) => {
                e.preventDefault();
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
              className="inline-flex items-center gap-1.5 text-sm text-emerald-400 transition-colors hover:text-emerald-300"
            >
              Analyze a repository
              <ArrowRight className="h-3.5 w-3.5" />
            </a>
          </div>
        </section>
      </main>

      <footer className="border-t border-zinc-800/60">
        <div className="mx-auto flex max-w-4xl flex-col items-start justify-between gap-3 px-6 py-8 text-xs text-zinc-600 sm:flex-row sm:items-center">
          <span className="font-mono">RepoMind</span>
          <div className="flex items-center gap-5">
            <Link href="/docs" className="transition-colors hover:text-zinc-400">
              Docs
            </Link>
            <Link href="/about" className="transition-colors hover:text-zinc-400">
              About
            </Link>
            <a
              href="https://github.com/barbaric7/repomind"
              target="_blank"
              rel="noreferrer"
              className="transition-colors hover:text-zinc-400"
            >
              GitHub
            </a>
          </div>
          <span>Repository intelligence, powered by knowledge graphs.</span>
        </div>
      </footer>
    </div>
  );
}
