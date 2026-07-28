import { useEffect, useRef, useState } from "react";
import { postQuery } from "./api";
import type { Exchange } from "./types";
import ResultsTable from "./components/ResultsTable";
import SqlBlock from "./components/SqlBlock";

const SAMPLE_QUESTIONS = [
  "How many electrical permits are still pending from June?",
  "List all approved plumbing permits.",
  "What is the total fee collected from issued permits?",
  "Which contractor has the most permits?",
  "How many permits are there of each type?",
  "Which permits are still under review?",
];

let idCounter = 0;
const nextId = () => `ex-${++idCounter}`;

export default function App() {
  const [question, setQuestion] = useState("");
  const [exchanges, setExchanges] = useState<Exchange[]>([]);
  const [busy, setBusy] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [exchanges]);

  async function ask(text: string) {
    const trimmed = text.trim();
    if (!trimmed || busy) return;

    const id = nextId();
    setExchanges((prev) => [
      ...prev,
      { id, question: trimmed, status: "loading" },
    ]);
    setQuestion("");
    setBusy(true);

    try {
      const response = await postQuery(trimmed);
      setExchanges((prev) =>
        prev.map((ex) =>
          ex.id === id ? { ...ex, status: "done", response } : ex
        )
      );
    } catch (err) {
      setExchanges((prev) =>
        prev.map((ex) =>
          ex.id === id
            ? { ...ex, status: "error", error: (err as Error).message }
            : ex
        )
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto flex h-full max-w-4xl flex-col px-4">
      {/* Header */}
      <header className="py-6">
        <h1 className="text-2xl font-bold text-slate-800">
          County Permit Desk
        </h1>
        <p className="mt-1 text-sm text-slate-500">
          Ask about building permits in plain English. This assistant is{" "}
          <span className="font-semibold text-emerald-700">read-only</span> — it
          answers questions but never changes any records.
        </p>
      </header>

      {/* Conversation / answers panel */}
      <main className="flex-1 space-y-6 overflow-y-auto pb-4">
        {exchanges.length === 0 && (
          <div className="rounded-xl border border-dashed border-slate-300 bg-white p-6">
            <p className="mb-3 text-sm font-medium text-slate-600">
              Try one of these:
            </p>
            <div className="flex flex-wrap gap-2">
              {SAMPLE_QUESTIONS.map((q) => (
                <button
                  key={q}
                  onClick={() => ask(q)}
                  className="rounded-full border border-brand-100 bg-brand-50 px-3 py-1.5 text-sm text-brand-700 transition hover:bg-brand-100"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {exchanges.map((ex) => (
          <div key={ex.id} className="space-y-2">
            {/* User question */}
            <div className="flex justify-end">
              <div className="max-w-[80%] rounded-2xl rounded-br-sm bg-brand-600 px-4 py-2 text-white shadow-sm">
                {ex.question}
              </div>
            </div>

            {/* Assistant answer */}
            <div className="flex justify-start">
              <div className="w-full max-w-[95%] rounded-2xl rounded-bl-sm border border-slate-200 bg-white px-4 py-3 shadow-sm">
                {ex.status === "loading" && (
                  <div className="flex items-center gap-2 text-slate-500">
                    <Spinner /> Looking that up…
                  </div>
                )}

                {ex.status === "error" && (
                  <p className="text-sm text-red-600">
                    Something went wrong: {ex.error}
                  </p>
                )}

                {ex.status === "done" && ex.response && (
                  <div>
                    {/* Only show the plain-English message when there is no query
                        result to display (e.g. a refused write request). When a
                        query ran, we go straight to the SQL and results table. */}
                    {!ex.response.sql && (
                      <p className="text-slate-800">
                        {ex.response.refused && (
                          <span className="mr-2 inline-block rounded bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-800">
                            Read-only
                          </span>
                        )}
                        {ex.response.explanation}
                      </p>
                    )}

                    {ex.response.sql && <SqlBlock sql={ex.response.sql} />}

                    {ex.response.sql && (
                      <>
                        <ResultsTable
                          columns={ex.response.columns}
                          rows={ex.response.rows}
                        />
                        <p className="mt-2 text-xs text-slate-400">
                          {ex.response.row_count} row
                          {ex.response.row_count === 1 ? "" : "s"} returned
                        </p>
                      </>
                    )}
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
        <div ref={bottomRef} />
      </main>

      {/* Question box */}
      <footer className="sticky bottom-0 bg-slate-100 py-4">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            ask(question);
          }}
          className="flex items-center gap-2"
        >
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. How many electrical permits are still pending from June?"
            disabled={busy}
            className="flex-1 rounded-full border border-slate-300 bg-white px-4 py-3 text-slate-800 shadow-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100 disabled:opacity-60"
          />
          <button
            type="submit"
            disabled={busy || !question.trim()}
            className="rounded-full bg-brand-600 px-5 py-3 font-semibold text-white shadow-sm transition hover:bg-brand-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            Ask
          </button>
        </form>
      </footer>
    </div>
  );
}

function Spinner() {
  return (
    <svg
      className="h-4 w-4 animate-spin text-brand-600"
      viewBox="0 0 24 24"
      fill="none"
    >
      <circle
        className="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        strokeWidth="4"
      />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"
      />
    </svg>
  );
}
