import { AlertTriangle, Check, Copy, HelpCircle, Sparkles } from "lucide-react";
import { useState, type FormEvent } from "react";
import { api, pretty, type SimResult } from "../lib/api";
import { frictionColor } from "../lib/color";
import { FrictionGauge, recommendationText } from "./FrictionGauge";
import { Button, Card, Chip, ErrorText, Textarea, cn } from "./ui";

const sevTone = { high: "red", medium: "amber", low: "slate" } as const;

export function ResultView({ r, name }: { r: SimResult; name: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <div className="motion-safe:animate-fade-up space-y-4">
      <Card className="grid items-center gap-5 sm:grid-cols-[auto_1fr]">
        <div className="flex flex-col items-center">
          <FrictionGauge score={r.friction_score} />
          <p className="mt-1 text-sm font-semibold" style={{ color: frictionColor(r.friction_score) }}>{recommendationText[r.send_recommendation]}</p>
        </div>
        <div className="space-y-3">
          <p className="text-xs font-medium text-slate-500">{name} would probably reply</p>
          <p className="w-fit max-w-full rounded-2xl rounded-tl-sm bg-slate-100 px-4 py-2.5 text-sm">{r.predicted_reaction}</p>
          {r.emotional_impact && <p className="text-sm text-slate-600">{r.emotional_impact}</p>}
        </div>
      </Card>

      {r.alerts.length > 0 && (
        <Card className="space-y-3">
          <h3 className="flex items-center gap-2 font-semibold"><AlertTriangle size={18} className="text-amber-500" /> What might cause friction</h3>
          {r.alerts.map((a, i) => (
            <div key={i} className="rounded-xl border border-slate-200 p-3">
              <div className="flex flex-wrap items-center gap-2"><Chip tone={sevTone[a.severity as keyof typeof sevTone] ?? "slate"}>{a.severity}</Chip><span className="text-sm font-medium capitalize">{pretty(a.alert_type)}</span>
                {a.phrase_flagged && <span className="rounded bg-amber-50 px-1.5 text-sm text-amber-900">“{a.phrase_flagged}”</span>}</div>
              <p className="mt-1.5 text-sm text-slate-600">{a.explanation}</p>
              {a.suggestion && <p className="mt-1 text-sm text-violet-700">Try: {a.suggestion}</p>}
            </div>
          ))}
        </Card>
      )}

      {r.knowledge_gap_flags.length > 0 && (
        <Card>
          <h3 className="flex items-center gap-2 font-semibold"><HelpCircle size={18} className="text-violet-500" /> They may not know</h3>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-600">{r.knowledge_gap_flags.map((k) => <li key={k}>{k}</li>)}</ul>
        </Card>
      )}

      {r.send_recommendation !== "send" && (
        <Card className="space-y-3 border-violet-200 bg-violet-50/50">
          <h3 className="flex items-center gap-2 font-semibold"><Sparkles size={18} className="text-violet-600" /> Suggested rewrite</h3>
          <p className="w-fit max-w-full rounded-2xl rounded-tr-sm bg-violet-600 px-4 py-2.5 text-sm text-white">{r.rewritten_message}</p>
          {r.rewrite_explanation && <p className="text-sm text-slate-600">{r.rewrite_explanation}</p>}
          <Button variant="outline" size="sm" onClick={async () => { await navigator.clipboard.writeText(r.rewritten_message); setCopied(true); }}>
            {copied ? <><Check size={14} /> Copied</> : <><Copy size={14} /> Copy rewrite</>}
          </Button>
        </Card>
      )}
    </div>
  );
}

export function Compose({ personaId, name, onDone }: { personaId: string; name: string; onDone?: () => void }) {
  const [draft, setDraft] = useState("");
  const [context, setContext] = useState("");
  const [showContext, setShowContext] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<SimResult | null>(null);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true); setError(""); setResult(null);
    try {
      setResult(await api<SimResult>("/simulate", { method: "POST", json: { persona_id: personaId, draft, context: context || null } }));
      onDone?.();
    } catch (err) { setError((err as Error).message); }
    setBusy(false);
  }

  return (
    <div className="space-y-4">
      <Card>
        <form onSubmit={submit} className="space-y-3">
          <label className="block text-sm font-medium text-slate-700" htmlFor="draft">Your message to {name}</label>
          <Textarea id="draft" rows={4} maxLength={1000} required value={draft} onChange={(e) => setDraft(e.target.value)} placeholder="Type the message you are about to send…" />
          {showContext ? (
            <Textarea aria-label="Extra context" rows={2} maxLength={300} value={context} onChange={(e) => setContext(e.target.value)} placeholder="Optional: what's going on? e.g. we argued yesterday" />
          ) : (
            <button type="button" onClick={() => setShowContext(true)} className="text-sm text-violet-700 hover:underline">+ Add context</button>
          )}
          <ErrorText>{error}</ErrorText>
          <div className="flex items-center justify-between gap-3">
            <span className="text-xs text-slate-500">{draft.length}/1000</span>
            <Button disabled={busy || !draft.trim()} className={cn(busy && "animate-pulse")}>{busy ? `Reading it as ${name}…` : <><Sparkles size={16} /> Check message</>}</Button>
          </div>
        </form>
      </Card>
      {result && <ResultView r={result} name={name} />}
    </div>
  );
}
