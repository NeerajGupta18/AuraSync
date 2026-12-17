import { ArrowLeft, Check, Trash2, X } from "lucide-react";
import { useCallback, useEffect, useState, type ReactNode } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { AppShell } from "../components/AppShell";
import { Compose, ResultView } from "../components/Compose";
import { Card, Chip, ErrorText, Skeleton } from "../components/ui";
import { api, formatDate, pretty, type Card as PersonaCard, type SimResult } from "../lib/api";
import { frictionColor } from "../lib/color";

const Section = ({ title, children }: { title: string; children: ReactNode }) => (
  <div className="space-y-1.5"><p className="text-xs font-semibold tracking-wide text-slate-500 uppercase">{title}</p>{children}</div>
);
const Tags = ({ items, tone = "slate" as const }: { items: string[]; tone?: "slate" | "violet" | "teal" | "red" | "amber" }) =>
  items.length ? <div className="flex flex-wrap gap-1.5">{items.map((t) => <Chip key={t} tone={tone}>{t}</Chip>)}</div> : <p className="text-sm text-slate-400">None noted</p>;

export default function PersonaDetail() {
  const { id = "" } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState<{ demo: boolean; card: PersonaCard }>();
  const [history, setHistory] = useState<(SimResult & { id: string; created_at: string })[]>([]);
  const [open, setOpen] = useState<string | null>(null);
  const [error, setError] = useState("");

  const loadHistory = useCallback(() => { if (!id.startsWith("demo-")) api<typeof history>(`/personas/${id}/simulations`).then(setHistory).catch(() => {}); }, [id]);
  useEffect(() => { api<{ demo: boolean; card: PersonaCard }>(`/personas/${id}`).then(setData).catch((e) => setError(e.message)); loadHistory(); }, [id, loadHistory]);

  async function remove() {
    if (!confirm("Delete this persona and its history?")) return;
    try { await api(`/personas/${id}`, { method: "DELETE" }); navigate("/app"); } catch (e) { setError((e as Error).message); }
  }

  const c = data?.card;
  const first = c?.recipient_name.split(" ")[0] ?? "";
  return (
    <AppShell>
      <Link to="/app" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-violet-700"><ArrowLeft size={14} /> Personas</Link>
      <ErrorText>{error}</ErrorText>
      {!c ? <Skeleton className="h-96" /> : (
        <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
          <aside className="space-y-4">
            <div className="rounded-2xl bg-gradient-to-br from-violet-600 via-fuchsia-600 to-teal-500 p-5 text-white shadow-lg">
              <p className="text-xs font-semibold tracking-widest text-white/70 uppercase">Cognitive Persona Card</p>
              <h1 className="mt-2 text-2xl font-bold">{c.recipient_name}</h1>
              <p className="text-sm text-white/80">{c.source_message_count} messages · {c.confidence} confidence{data?.demo && " · demo"}</p>
              <p className="mt-3 text-sm leading-relaxed">{c.one_line_summary}</p>
            </div>
            <Card className="space-y-4">
              <Section title="Style"><Tags tone="violet" items={[pretty(c.formality.level), c.formality.uses_slang ? "uses slang" : "no slang", c.formality.uses_emoji ? "emoji" : "few emoji", `${pretty(c.formality.avg_message_length)} messages`]} /></Section>
              <Section title="Current mood"><p className="text-sm">{c.emotional.current_mood_context || "Not clear"}</p></Section>
              <Section title="Stressors"><Tags tone="red" items={c.emotional.known_stressors} /></Section>
              <Section title="Lights them up"><Tags tone="teal" items={c.emotional.positive_triggers} /></Section>
              <Section title="Interests"><Tags items={[...c.interests.primary_interests, ...c.interests.recurring_topics]} /></Section>
              <Section title="Do"><ul className="space-y-1 text-sm">{c.dos.map((d) => <li key={d} className="flex gap-2"><Check size={16} className="mt-0.5 shrink-0 text-emerald-500" />{d}</li>)}</ul></Section>
              <Section title="Avoid"><ul className="space-y-1 text-sm">{c.donts.map((d) => <li key={d} className="flex gap-2"><X size={16} className="mt-0.5 shrink-0 text-red-500" />{d}</li>)}</ul></Section>
            </Card>
            {!data?.demo && <button onClick={remove} className="flex items-center gap-1.5 text-sm text-red-700 hover:underline"><Trash2 size={14} /> Delete persona</button>}
          </aside>

          <section className="space-y-6">
            <Compose personaId={id} name={first} onDone={loadHistory} />
            {history.length > 0 && (
              <div className="space-y-3">
                <h2 className="text-lg font-semibold">History</h2>
                {history.map((h) => (
                  <Card key={h.id} className="p-0 sm:p-0">
                    <button onClick={() => setOpen(open === h.id ? null : h.id)} className="flex w-full items-center gap-3 px-4 py-3 text-left sm:px-5">
                      <span className="grid size-9 shrink-0 place-items-center rounded-lg text-sm font-bold text-white" style={{ background: frictionColor(h.friction_score) }}>{h.friction_score}</span>
                      <span className="min-w-0 flex-1 truncate text-sm">{h.draft}</span>
                      <span className="hidden text-xs text-slate-500 sm:block">{formatDate(h.created_at)}</span>
                    </button>
                    {open === h.id && <div className="border-t border-slate-100 p-4"><ResultView r={h} name={first} /></div>}
                  </Card>
                ))}
              </div>
            )}
          </section>
        </div>
      )}
    </AppShell>
  );
}
