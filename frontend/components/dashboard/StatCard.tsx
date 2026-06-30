interface StatCardProps {
  label: string;
  value: number | null;
  isLoading: boolean;
}

export function StatCard({ label, value, isLoading }: StatCardProps) {
  return (
    <div className="rounded-lg border border-zinc-800 bg-zinc-900 p-5">
      <p className="text-xs font-medium uppercase tracking-wide text-zinc-500">
        {label}
      </p>
      {isLoading ? (
        <div className="mt-2 h-7 w-16 animate-pulse rounded bg-zinc-800" />
      ) : (
        <p className="mt-2 font-mono text-2xl font-semibold text-zinc-50">
          {value !== null ? value.toLocaleString() : "—"}
        </p>
      )}
    </div>
  );
}
