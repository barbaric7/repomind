"use client";

import { useState } from "react";
import { ChevronsLeft, ChevronsRight } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { NAV_ITEMS } from "./nav-items";

export function Sidebar() {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <TooltipProvider delayDuration={200}>
      <aside
        className={cn(
          "flex h-screen shrink-0 flex-col border-r border-zinc-800 bg-zinc-950 transition-[width] duration-200",
          collapsed ? "w-16" : "w-60"
        )}
      >
        <div className="flex h-14 items-center border-b border-zinc-800 px-4">
          {collapsed ? (
            <span className="font-mono text-sm font-semibold text-emerald-400">
              RM
            </span>
          ) : (
            <span className="font-mono text-sm font-semibold tracking-tight text-zinc-50">
              RepoMind
            </span>
          )}
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-2 py-3">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const row = (
              <div
                className={cn(
                  "flex items-center gap-3 rounded-md px-2.5 py-2 text-sm transition-colors",
                  item.enabled
                    ? "cursor-pointer text-zinc-200 hover:bg-zinc-900 hover:text-emerald-400"
                    : "cursor-not-allowed text-zinc-600",
                  collapsed && "justify-center px-0"
                )}
                aria-disabled={!item.enabled}
              >
                <Icon className="h-4 w-4 shrink-0" />
                {!collapsed && <span className="flex-1 truncate">{item.label}</span>}
                {!collapsed && !item.enabled && (
                  <span className="rounded border border-zinc-800 px-1.5 py-0.5 text-[10px] uppercase tracking-wide text-zinc-600">
                    Soon
                  </span>
                )}
              </div>
            );

            if (!item.enabled || collapsed) {
              return (
                <Tooltip key={item.label}>
                  <TooltipTrigger asChild>{row}</TooltipTrigger>
                  <TooltipContent side="right">
                    {item.enabled ? item.label : `${item.label} — coming soon`}
                  </TooltipContent>
                </Tooltip>
              );
            }

            return <div key={item.label}>{row}</div>;
          })}
        </nav>

        <div className="border-t border-zinc-800 p-2">
          <button
            type="button"
            onClick={() => setCollapsed((prev) => !prev)}
            className="flex w-full items-center justify-center gap-2 rounded-md py-2 text-zinc-500 transition-colors hover:bg-zinc-900 hover:text-zinc-200"
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {collapsed ? (
              <ChevronsRight className="h-4 w-4" />
            ) : (
              <ChevronsLeft className="h-4 w-4" />
            )}
          </button>
        </div>
      </aside>
    </TooltipProvider>
  );
}
