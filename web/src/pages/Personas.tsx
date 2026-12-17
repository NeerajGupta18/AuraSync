import { Plus, Sparkles } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { AppShell, PageTitle } from "../components/AppShell";
import { Chip, ErrorText, Skeleton, buttonClass } from "../components/ui";
import { api, type PersonaSummary } from "../lib/api";

const initials = (n: string) => n.split(/\s+/).map((w) => w[0]).slice(0, 2).join("").toUpperCase();
const gradients = ["from-violet-500 to-fuchsia-500", "from-teal-500 to-cyan-500", "from-amber-500 to-rose-500", "from-indigo-500 to-violet-500"];

export function PersonaTile({ p, i }: { p: PersonaSummary; i: number }) {
  return (
    <Link to={`/app/personas/${p.id}`} className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-violet-300 hover:shadow-md">
      <div className="flex items-center gap-3">
        <span className={`grid size-11 shrink-0 place-items-center rounded-xl bg-gradient-to-br ${gradients[i % gradients.length]} font-semibold text-white`}>{initials(p.recipient_name)}</span>
        <div className="min-w-0">
          <p className="truncate font-semibold">{p.recipient_name}</p>
          <p className="text-xs text-slate-500">{p.demo ? p.relationship : `${p.source_message_count} messages`}</p>
        </div>
      </div>
      <p className="mt-3 line-clamp-2 text-sm text-slate-600">{p.one_line_summary}</p>
      <div className="mt-3 flex gap-1.5"><Chip tone="violet">{p.formality.replace("_", " ")}</Chip><Chip>{p.confidence} confidence</Chip>{p.demo && <Chip tone="teal">demo</Chip>}</div>
    </Link>
  );
}

export default function Personas() {
  const [mine, setMine] = useState<PersonaSummary[]>();
  const [demo, setDemo] = useState<PersonaSummary[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    api<PersonaSummary[]>("/personas").then(setMine).catch((e) => setError(e.message));
    api<PersonaSummary[]>("/demo/personas").then(setDemo).catch(() => {});
  }, []);

  return (
    <AppShell>
      <PageTitle title="Your personas" sub="One card for each person you talk to. Open one to check a message."
        action={<Link to="/app/upload" className={buttonClass()}><Plus size={16} /> New persona</Link>} />
      <ErrorText>{error}</ErrorText>
      {!mine ? <div className="grid gap-4 sm:grid-cols-3">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-40" />)}</div>
        : mine.length === 0 ? (
          <div className="flex flex-col items-center gap-3 rounded-2xl border border-dashed border-slate-300 bg-white/60 p-10 text-center">
            <span className="grid size-12 place-items-center rounded-2xl bg-violet-50 text-violet-700"><Sparkles size={22} /></span>
            <p className="font-medium">No personas yet</p>
            <p className="max-w-sm text-sm text-slate-600">Upload a WhatsApp chat to build your first persona card, or practise with a demo persona below.</p>
            <Link to="/app/upload" className={buttonClass()}>Upload a chat</Link>
          </div>
        ) : <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{mine.map((p, i) => <PersonaTile key={p.id} p={p} i={i} />)}</div>}

      {demo.length > 0 && (<>
        <h2 className="pt-4 text-lg font-semibold">Practise with demo personas</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{demo.map((p, i) => <PersonaTile key={p.id} p={p} i={i + 1} />)}</div>
      </>)}
    </AppShell>
  );
}
