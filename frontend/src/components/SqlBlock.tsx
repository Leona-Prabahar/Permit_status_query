interface Props {
  sql: string;
}

export default function SqlBlock({ sql }: Props) {
  return (
    <div className="mt-3">
      <div className="mb-1 flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
        <span className="inline-block h-2 w-2 rounded-full bg-emerald-500" />
        Read-only SQL executed
      </div>
      <pre className="overflow-x-auto rounded-lg bg-slate-900 px-4 py-3 text-sm leading-relaxed text-emerald-200">
        <code>{sql}</code>
      </pre>
    </div>
  );
}
