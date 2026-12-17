export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

function detail(body: unknown, status: number): string {
  const d = (body as { detail?: unknown })?.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d)) {
    const first = d[0] as { loc?: string[]; msg?: string };
    const field = first?.loc?.at(-1);
    if (field === "email") return "Please enter a valid email address";
    if (field === "password") return "Password must be at least 8 characters";
    return first?.msg?.replace(/^Value error, /, "") ?? "Please check what you entered";
  }
  return status >= 500 ? "Something went wrong. Please try again." : "Request failed";
}

/** Calls our API. The custom header lets the server refuse cross-site form posts. */
export async function api<T>(path: string, init: RequestInit & { json?: unknown } = {}): Promise<T> {
  const { json, headers, ...rest } = init;
  const res = await fetch(`/api${path}`, {
    credentials: "same-origin",
    ...rest,
    headers: { "x-aurasync": "1", ...(json !== undefined ? { "content-type": "application/json" } : {}), ...headers },
    body: json !== undefined ? JSON.stringify(json) : rest.body,
  });
  const body = res.headers.get("content-type")?.includes("json") ? await res.json() : null;
  if (!res.ok) throw new ApiError(res.status, detail(body, res.status));
  return body as T;
}

export type User = { id: string; name: string; email: string };
export type PersonaSummary = {
  id: string; demo: boolean; relationship?: string | null; recipient_name: string; one_line_summary: string;
  confidence: string; formality: string; source_message_count: number; created_at: string;
};
export type Card = {
  recipient_name: string; user_alias: string; source_message_count: number; source_date_range: [string, string]; confidence: string;
  formality: { level: string; uses_slang: boolean; uses_emoji: boolean; avg_message_length: string; preferred_greeting: string | null };
  emotional: { known_stressors: string[]; positive_triggers: string[]; sensitivity_notes: string[]; current_mood_context: string | null };
  interests: { primary_interests: string[]; academic_or_work_context: string | null; recurring_topics: string[] };
  communication: { responds_well_to: string[]; dislikes: string[]; typical_response_speed: string; multi_message_sender: boolean };
  knowledge: { assumed_shared_knowledge: string[]; recipient_specific_knowledge: string[]; potential_knowledge_gaps: string[] };
  one_line_summary: string; dos: string[]; donts: string[]; retrieved_chunks?: number;
};
export type Alert = { alert_type: string; severity: string; phrase_flagged: string | null; explanation: string; suggestion: string | null };
export type SimResult = {
  friction_score: number; friction_level: string; send_recommendation: "send" | "revise" | "reconsider"; alerts: Alert[];
  predicted_reaction: string; emotional_impact: string; knowledge_gap_flags: string[]; rewritten_message: string; rewrite_explanation: string;
  draft: string; created_at?: string;
};

export const pretty = (s: string) => s.replace(/_/g, " ");
export const formatDate = (s: string) => new Intl.DateTimeFormat("en-IN", { dateStyle: "medium", timeStyle: "short" }).format(new Date(s));
