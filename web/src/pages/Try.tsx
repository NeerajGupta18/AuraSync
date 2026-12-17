import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Compose } from "../components/Compose";
import { Footer, PublicNav } from "../components/Nav";
import { Card, ErrorText, Skeleton, buttonClass, cn } from "../components/ui";
import { api, type PersonaSummary } from "../lib/api";

export default function Try() {
  const [personas, setPersonas] = useState<PersonaSummary[]>();
  const [error, setError] = useState("");
  const [active, setActive] = useState<string>("");
  useEffect(() => {
    api<PersonaSummary[]>("/demo/personas").then((p) => { setPersonas(p); setActive(p[0]?.id ?? ""); }).catch((e) => setError(e.message));
  }, []);
  const persona = personas?.find((p) => p.id === active);

  return (
    <div className="min-h-screen">
      <PublicNav />
      <div className="bg-ink pt-24 pb-10 text-white">
        <div className="mx-auto max-w-5xl px-4">
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">Try AuraSync with a demo persona</h1>
          <p className="mt-2 text-slate-300">These people are made up. Pick one, write a message, and see how it lands.</p>
        </div>
      </div>
      <main className="mx-auto -mt-6 max-w-5xl space-y-6 px-4 pb-16">
        <ErrorText>{error}</ErrorText>
        <div className="grid gap-3 sm:grid-cols-3" role="tablist" aria-label="Demo personas">
          {!personas && [0, 1, 2].map((i) => <Skeleton key={i} className="h-28" />)}
          {personas?.map((p) => (
            <button key={p.id} role="tab" aria-selected={p.id === active} onClick={() => setActive(p.id)}
              className={cn("rounded-2xl border bg-white p-4 text-left shadow-sm transition", p.id === active ? "border-violet-500 ring-4 ring-violet-500/15" : "border-slate-200 hover:border-violet-300")}>
              <p className="font-semibold">{p.recipient_name}</p>
              <p className="text-xs text-violet-700">{p.relationship}</p>
              <p className="mt-1 line-clamp-2 text-sm text-slate-600">{p.one_line_summary}</p>
            </button>
          ))}
        </div>
        {persona && <Compose key={persona.id} personaId={persona.id} name={persona.recipient_name.split(" ")[0]!} />}
        <Card className="flex flex-wrap items-center justify-between gap-3 bg-violet-50/60">
          <p className="text-sm">Want this for the people you actually talk to? Create an account and upload a chat.</p>
          <Link to="/login?new=1" className={buttonClass("primary", "sm")}>Create free account</Link>
        </Card>
      </main>
      <Footer />
    </div>
  );
}
