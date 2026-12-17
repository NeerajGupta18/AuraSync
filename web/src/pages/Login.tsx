import { Check } from "lucide-react";
import { useState, type FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { Button, ErrorText, Field, Input, Logo } from "../components/ui";
import { api } from "../lib/api";
import { useAuth } from "../lib/auth";

export default function Login() {
  const [params] = useSearchParams();
  const [signUp, setSignUp] = useState(params.get("new") === "1");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const { refresh } = useAuth();
  const navigate = useNavigate();

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    setBusy(true); setError("");
    try {
      await api(signUp ? "/auth/signup" : "/auth/login", { method: "POST", json: Object.fromEntries(f) });
      await refresh();
      navigate("/app");
    } catch (err) { setError((err as Error).message); setBusy(false); }
  }

  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <aside className="relative hidden overflow-hidden bg-ink p-12 text-white lg:flex lg:flex-col">
        <div className="bg-dots absolute inset-0" />
        <div className="absolute -bottom-32 -left-20 size-[480px] rounded-full bg-violet-700/30 blur-3xl" />
        <Link to="/" className="relative"><Logo dark /></Link>
        <div className="relative my-auto max-w-md space-y-6">
          <h2 className="text-4xl font-bold tracking-tight">Know how your message will land before you hit send.</h2>
          <ul className="space-y-3 text-slate-300">
            {["A persona card for each person you talk to", "Friction score, likely reply and a rewrite", "Chats are never stored, only the persona"].map((t) => (
              <li key={t} className="flex items-center gap-3"><span className="grid size-6 place-items-center rounded-full bg-teal-400/20 text-teal-300"><Check size={14} /></span>{t}</li>
            ))}
          </ul>
        </div>
      </aside>
      <main className="flex items-center justify-center px-4 py-12">
        <div className="w-full max-w-sm space-y-6">
          <Link to="/" className="lg:hidden"><Logo /></Link>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">{signUp ? "Create your account" : "Welcome back"}</h1>
            <p className="text-sm text-slate-600">{signUp ? "Free. No card needed." : "Sign in to your personas."}</p>
          </div>
          <form onSubmit={submit} className="space-y-4">
            {signUp && <Field label="Your name"><Input name="name" required maxLength={80} autoComplete="name" /></Field>}
            <Field label="Email"><Input name="email" type="email" required autoComplete="email" /></Field>
            <Field label="Password" hint={signUp ? "8 characters or more" : undefined}><Input name="password" type="password" required minLength={signUp ? 8 : 1} autoComplete={signUp ? "new-password" : "current-password"} /></Field>
            <ErrorText>{error}</ErrorText>
            <Button size="lg" className="w-full" disabled={busy}>{busy ? "Please wait…" : signUp ? "Create account" : "Sign in"}</Button>
          </form>
          <Button variant="ghost" className="w-full" onClick={() => { setSignUp(!signUp); setError(""); }}>{signUp ? "I already have an account" : "New here? Create an account"}</Button>
          <p className="text-center text-sm"><a href="/get-app/android" className="text-violet-700 underline">Download the Android app</a></p>
          <p className="text-center text-xs text-slate-500">By continuing you accept how data is handled, described in <Link to="/privacy" className="underline">Privacy</Link>.</p>
        </div>
      </main>
    </div>
  );
}
