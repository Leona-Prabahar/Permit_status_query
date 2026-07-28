export interface QueryResponse {
  question: string;
  explanation: string;
  sql: string | null;
  columns: string[];
  rows: Record<string, unknown>[];
  row_count: number;
  refused: boolean;
}

export interface Exchange {
  id: string;
  question: string;
  status: "loading" | "done" | "error";
  response?: QueryResponse;
  error?: string;
}
