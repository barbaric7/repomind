"use client";

import Link from "next/link";
import {
  ArrowRight,
  Braces,
  FolderGit2,
  GitBranch,
  Network,
  ScanSearch,
  Sparkles,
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
      <header className="sticky top-0 z-20 border-b border-zinc-800/80 bg-zinc-950/80 backdrop-blur">
        <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-6">
          <Link
            href="/"
            className="flex items-center gap-2 font-mono text-sm font-semibold tracking-tight text-zinc-50"
          >
            <span className="flex h-6 w-6 items-center justify-center rounded-md bg-emerald-500/15 text-emerald-400">
              <Network className="h-3.5 w-3.5" />
            </span>
            RepoMind
          </Link>
          <a
            href="https://github.com/barbaric7/repomind"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-1.5 rounded-md border border-zinc-800 px-3 py-1.5 text-xs text-zinc-400 transition-colors hover:border-zinc-700 hover:text-zinc-200"
          >
            <GitBranch className="h-3.5 w-3.5" />
            GitHub
          </a>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-6">
        {/* Hero */}
        <section className="relative pb-20 pt-24 text-center">
          <div
            aria-hidden
            className="pointer-events-none absolute inset-x-0 top-0 mx-auto h-64 max-w-2xl rounded-full bg-emerald-500/[0.07] blur-3xl"
          />
          <div className="relative">
            {/* <p className="mx-auto mb-5 inline-flex items-center gap-1.5 rounded-full border border-zinc-800 bg-zinc-900/60 px-3 py-1 text-xs text-zinc-400">
              <Sparkles className="h-3 w-3 text-emerald-400" />
              AI-first repository intelligence
            </p> */}
            <h1 className="mx-auto max-w-2xl text-balance text-4xl font-semibold tracking-tight text-zinc-50 sm:text-5xl">
              Understand any codebase in minutes, not weeks.
            </h1>
            <p className="mx-auto mt-4 max-w-xl text-pretty text-sm leading-relaxed text-zinc-400 sm:text-base">
              RepoMind transforms a GitHub repository into a structured
              knowledge graph, browse the code, trace relationships and see
              the architecture at a glance.
            </p>

            <div className="mx-auto mt-10 max-w-xl text-left">
              <RepoUrlForm isLoading={isLoading} onSubmit={runAnalysis} />
              {status === "error" && error && <ErrorBanner message={error} />}
              <p className="mt-3 text-center text-xs text-zinc-600">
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
          </div>
        </section>

        {/* Features */}
        <section className="border-t border-zinc-900 py-16">
          <h2 className="mb-8 text-center text-xs font-medium uppercase tracking-widest text-zinc-500">
            What RepoMind does
          </h2>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {FEATURES.map((feature) => {
              const Icon = feature.icon;
              return (
                <div
                  key={feature.title}
                  className="group rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-5 transition-colors hover:border-zinc-700"
                >
                  <div className="mb-3 flex h-8 w-8 items-center justify-center rounded-lg bg-emerald-500/10 text-emerald-400">
                    <Icon className="h-4 w-4" />
                  </div>
                  <h3 className="text-sm font-medium text-zinc-100">
                    {feature.title}
                  </h3>
                  <p className="mt-1.5 text-sm leading-relaxed text-zinc-500">
                    {feature.description}
                  </p>
                </div>
              );
            })}
          </div>
        </section>

        {/* How it works */}
        <section className="border-t border-zinc-900 py-16">
          <h2 className="mb-8 text-center text-xs font-medium uppercase tracking-widest text-zinc-500">
            How it works
          </h2>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            {STEPS.map((item) => (
              <div
                key={item.step}
                className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-5"
              >
                <span className="font-mono text-xs text-emerald-400">
                  {item.step}
                </span>
                <h3 className="mt-2 text-sm font-medium text-zinc-100">
                  {item.title}
                </h3>
                <p className="mt-1.5 text-sm leading-relaxed text-zinc-500">
                  {item.description}
                </p>
              </div>
            ))}
          </div>
          <div className="mt-10 flex justify-center">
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

      <footer className="border-t border-zinc-900">
        <div className="mx-auto flex max-w-5xl flex-col items-center justify-between gap-2 px-6 py-6 text-xs text-zinc-600 sm:flex-row">
          <span className="font-mono">RepoMind</span>
          <span>Repository intelligence, powered by knowledge graphs.</span>
        </div>
      </footer>
    </div>
  );
}
