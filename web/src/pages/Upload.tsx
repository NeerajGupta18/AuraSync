import { Check, Download, FileText, UploadCloud } from "lucide-react";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { AppShell, PageTitle } from "../components/AppShell";
import { Button, Card, ErrorText, Field, Input, cn } from "../components/ui";
import { api } from "../lib/api";

const stages = ["Reading the chat (Phase 1 parser)", "Retrieving key moments (RAG)", "Building the persona card", "Checking the card"];

export default function Upload() {
  const navigate = useNavigate();
  const input = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [drag, setDrag] = useState(false);
  const [busy, setBusy] = useState(false);
  const [stage, setStage] = useState(0);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!busy) return;
    setStage(0);
    const t = setInterval(() => setStage((s) => Math.min(s + 1, stages.length - 1)), 2200);
    return () => clearInterval(t);
  }, [busy]);

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!file) return setError("Choose a chat file first");
    const f = new FormData(e.currentTarget);
    f.set("file", file);
    f.set("consent", f.get("consent") ? "true" : "false");
    setBusy(true); setError("");
    try {
      const res = await api<{ id: string }>("/personas/upload", { method: "POST", body: f });
      navigate(`/app/personas/${res.id}`);
    } catch (err) { setError((err as Error).message); setBusy(false); }
  }

  return (
    <AppShell>
      <PageTitle title="New persona" sub="Upload a WhatsApp chat. AuraSync builds a persona card and then forgets the chat." />
      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <Card>
          <form onSubmit={submit} className="space-y-5">
            <div
              onDragOver={(e) => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)}
              onDrop={(e) => { e.preventDefault(); setDrag(false); setFile(e.dataTransfer.files[0] ?? null); }}
              onClick={() => input.current?.click()}
              className={cn("flex cursor-pointer flex-col items-center gap-2 rounded-2xl border-2 border-dashed p-8 text-center transition", drag ? "border-violet-500 bg-violet-50" : "border-slate-300 hover:border-violet-400")}>
              {file ? <FileText className="text-violet-600" size={32} /> : <UploadCloud className="text-violet-600" size={32} />}
              <p className="font-medium">{file ? file.name : "Drop your chat .txt here, or click to choose"}</p>
              <p className="text-xs text-slate-500">WhatsApp export, up to 2 MB</p>
              <input ref={input} type="file" accept=".txt,text/plain" className="sr-only" aria-label="Chat file" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <Field label="Your name in the chat" hint="As WhatsApp shows it, e.g. You or Neeraj"><Input name="user_alias" maxLength={80} placeholder="You" /></Field>
              <Field label="Their name (optional)" hint="Leave empty to detect it"><Input name="recipient_name" maxLength={80} /></Field>
            </div>
            <label className="flex items-start gap-3 rounded-xl bg-slate-50 p-3 text-sm">
              <input type="checkbox" name="consent" required className="mt-0.5 size-4 accent-violet-600" />
              <span>I am part of this chat and may analyse it. I understand the other person's messages are sent to the AI provider (Groq), with phone numbers, emails and links removed.</span>
            </label>
            <ErrorText>{error}</ErrorText>
            {busy ? (
              <ol className="space-y-2 rounded-xl border border-violet-200 bg-violet-50/50 p-4">
                {stages.map((s, i) => (
                  <li key={s} className={cn("flex items-center gap-2 text-sm", i < stage ? "text-slate-500" : i === stage ? "font-medium text-violet-800" : "text-slate-400")}>
                    {i < stage ? <Check size={16} className="text-emerald-500" /> : <span className={cn("size-4 rounded-full border-2", i === stage ? "animate-spin border-violet-600 border-t-transparent" : "border-slate-300")} />}{s}
                  </li>
                ))}
              </ol>
            ) : <Button size="lg" className="w-full">Build persona card</Button>}
          </form>
        </Card>
        <div className="space-y-4">
          <Card>
            <h2 className="font-semibold">How to export a chat</h2>
            <ol className="mt-2 list-decimal space-y-1 pl-5 text-sm text-slate-600">
              <li>Open the chat in WhatsApp.</li>
              <li>Android: ⋮ → More → Export chat. iPhone: tap the name → Export Chat.</li>
              <li>Choose <b>Without media</b> and save the .txt file.</li>
            </ol>
          </Card>
          <Card>
            <h2 className="font-semibold">No chat handy?</h2>
            <p className="mt-1 text-sm text-slate-600">Download a made-up sample chat and upload it:</p>
            <div className="mt-3 flex flex-wrap gap-2">
              {[["arjun", "College friend"], ["meera", "Team lead"], ["riya", "Sister"]].map(([f, label]) => (
                <a key={f} href={`/demo-chats/${f}.txt`} download className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-sm hover:bg-slate-50"><Download size={14} />{label}</a>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
