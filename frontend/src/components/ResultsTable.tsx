interface Props {
  columns: string[];
  rows: Record<string, unknown>[];
}

function formatCell(value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  return String(value);
}

export default function ResultsTable({ columns, rows }: Props) {
  if (rows.length === 0) {
    return (
      <p className="mt-3 rounded-lg bg-slate-50 px-4 py-3 text-sm text-slate-500">
        No matching permits were found.
      </p>
    );
  }

  return (
    <div className="mt-3 overflow-x-auto rounded-lg border border-slate-200">
      <table className="min-w-full divide-y divide-slate-200 text-sm">
        <thead className="bg-slate-100">
          <tr>
            {columns.map((col) => (
              <th
                key={col}
                className="whitespace-nowrap px-3 py-2 text-left font-semibold text-slate-600"
              >
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 bg-white">
          {rows.map((row, i) => (
            <tr key={i} className="hover:bg-brand-50">
              {columns.map((col) => (
                <td
                  key={col}
                  className="whitespace-nowrap px-3 py-2 text-slate-700"
                >
                  {formatCell(row[col])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
