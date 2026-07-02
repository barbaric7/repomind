import { AlertCircle, Loader2, type LucideIcon } from "lucide-react";

export function PanelLoader({ label }: { label: string }) {
  return (
    <div className="flex h-full flex-col items-center justify-center gap-2 text-zinc-500">
      <Loader2 className="h-5 w-5 animate-spin text-emerald-500" />
      <p className="text-xs">{label}</p>
    </div>
  );
}

export function PanelError({ message }: { message: string }) {
  return (
    <div className="flex h-full flex-col items-center justify-center gap-2 px-6 text-center">
      <AlertCircle className="h-5 w-5 text-red-400" />
      <p className="max-w-sm text-xs leading-relaxed text-zinc-500">{message}</p>
    </div>
  );
}

interface PanelEmptyProps {
  icon: LucideIcon;
  title: string;
  description: string;
  badge?: string;
}

export function PanelEmpty({ icon: Icon, title, description, badge }: PanelEmptyProps) {
  return (
    <div className="flex h-full flex-col items-center justify-center gap-3 px-6 text-center">
      <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-zinc-800 bg-zinc-900/60 text-zinc-500">
        <Icon className="h-4.5 w-4.5" />
      </div>
      <div>
        <p className="text-sm font-medium text-zinc-300">
          {title}
          {badge && (
            <span className="ml-2 rounded border border-zinc-800 px-1.5 py-0.5 align-middle text-[10px] uppercase tracking-wide text-zinc-600">
              {badge}
            </span>
          )}
        </p>
        <p className="mx-auto mt-1 max-w-xs text-xs leading-relaxed text-zinc-500">
          {description}
        </p>
      </div>
    </div>
  );
}
