import { ArrowRight, Hand, RotateCcw, Send } from "lucide-react";
import { lazy, Suspense, useState } from "react";
import { Link } from "react-router-dom";
import { frictionColor } from "../lib/color";
import { FrictionGauge, recommendationText } from "./FrictionGauge";
import { buttonClass, cn } from "./ui";

const MindsScene = lazy(() => import("../scene/MindsScene"));

/** Example results for the demo persona "Arjun", shown without calling the AI. */
const EXAMPLES = [
  { draft: "We need to talk. Call me when you're free.", score: 8, rec: "reconsider" as const,
    reaction: "bro what happened?? 😰 is everything ok", rewrite: "Hey! Nothing serious 🙂 got 5 mins after your exam? want to plan the project" },
  { draft: "Why didn't you reply yesterday? I waited the whole evening.", score: 6, rec: "revise" as const,
    reaction: "sorry yaar exam stress 😭 my bad", rewrite: "Hey, missed you yesterday! all good with the exam prep? 🙂" },
  { draft: "Can you send the DBMS notes again? Need them tonight 🙏", score: 2, rec: "send" as const,
    reaction: "yeah wait sending 👍", rewrite: "Can you send the DBMS notes again? Need them tonight 🙏" },
];

export function Hero() {
  const [active, setActive] = useState<number | null>(null);
  const [shown, setShown] = useState<number | null>(null);
  const [sendKey, setSendKey] = useState(0);
  const ex = active === null ? null : EXAMPLES[active]!;
  const result = shown === null ? null : EXAMPLES[shown]!;

  const send = (i: number) => { setActive(i); setShown(null); setSendKey((k) => k + 1); };

  return (
    <section className="relative overflow-hidden bg-ink text-white">
      <div className="bg-dots absolute inset-0 [mask-image:radial-gradient(ellipse_at_center,black,transparent_75%)]" />
      <div className="absolute -top-48 left-1/3 h-[520px] w-[820px] rounded-full bg-violet-700/25 blur-3xl" />
      <div className="absolute -bottom-40 right-0 h-[400px] w-[600px] rounded-full bg-teal-600/15 blur-3xl" />

      <div className="relative mx-auto grid max-w-6xl items-center gap-8 px-4 pt-28 pb-16 lg:grid-cols-[1fr_1.15fr] lg:pt-32 lg:pb-24">
        <div className="space-y-6">
          <p className="motion-safe:animate-fade-up inline-flex rounded-full border border-violet-400/30 bg-violet-500/10 px-3 py-1 text-sm text-violet-200">Theory of Mind messaging assistant</p>
          <h1 className="motion-safe:animate-fade-up text-4xl font-bold tracking-tight [animation-delay:80ms] sm:text-6xl">
            Know how your message will <span className="text-gradient">land</span> before you hit send.
          </h1>
          <p className="motion-safe:animate-fade-up max-w-lg text-lg text-slate-300 [animation-delay:160ms]">
            AuraSync reads your WhatsApp chat with someone, learns how they think and feel, and checks every draft through their eyes.
          </p>
          <div className="motion-safe:animate-fade-up flex flex-wrap gap-3 [animation-delay:240ms]">
            <Link to="/try" className={buttonClass("primary", "lg")}>Try it free <ArrowRight size={18} /></Link>
            <Link to="/login?new=1" className={buttonClass("glass", "lg")}>Analyse your own chat</Link>
          </div>
          <p className="motion-safe:animate-fade-up text-sm text-slate-400 [animation-delay:320ms]">Research paper accepted at ICETCE-2026 (IEEE Delhi Section technically sponsored).</p>
        </div>

        <div className="relative">
          <div className="relative h-[340px] sm:h-[420px]" aria-label="3D view: your message travelling to the recipient's mind">
            <Suspense fallback={<div className="grid size-full place-items-center"><div className="size-32 animate-pulse rounded-full bg-violet-500/20" /></div>}>
              <MindsScene friction={shown === null ? null : result!.score} sendKey={sendKey} onArrive={() => setShown(active)} />
            </Suspense>
            <span className="pointer-events-none absolute bottom-[38%] left-[6%] text-xs font-medium text-violet-200">You</span>
            <span className="pointer-events-none absolute bottom-[30%] right-[8%] text-xs font-medium text-violet-200">Arjun&apos;s mind</span>
            <p className="pointer-events-none absolute top-2 left-2 flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs text-slate-300 backdrop-blur">
              <Hand size={13} /> <span className="pointer-coarse:hidden">Drag to look around · </span>pick a message
            </p>
          </div>

          <div className="relative rounded-2xl border border-white/10 bg-white/[0.06] p-4 backdrop-blur-xl">
            <p className="mb-2 text-xs text-slate-400">Send a message to <b className="text-slate-200">Arjun</b>, a stressed college friend</p>
            <div className="grid gap-2">
              {EXAMPLES.map((e, i) => (
                <button key={e.draft} onClick={() => send(i)}
                  className={cn("flex items-center gap-3 rounded-xl border px-3 py-2 text-left text-sm transition",
                    active === i ? "border-violet-400/60 bg-violet-500/15" : "border-white/10 hover:border-white/25 hover:bg-white/5")}>
                  <Send size={14} className="shrink-0 text-violet-300" /><span className="flex-1">{e.draft}</span>
                </button>
              ))}
            </div>
            {ex && !result && <p className="mt-3 animate-pulse text-sm text-violet-200">Simulating how Arjun reads it…</p>}
            {result && (
              <div className="motion-safe:animate-pop mt-4 grid gap-4 sm:grid-cols-[auto_1fr]">
                <div className="flex flex-col items-center">
                  <FrictionGauge score={result.score} size={130} dark />
                  <p className="mt-1 text-xs font-semibold" style={{ color: frictionColor(result.score) }}>{recommendationText[result.rec]}</p>
                </div>
                <div className="space-y-2 text-sm">
                  <p className="text-xs text-slate-400">Arjun would probably reply</p>
                  <p className="w-fit rounded-2xl rounded-tl-sm bg-white/10 px-3 py-2">{result.reaction}</p>
                  {result.rec !== "send" && (<><p className="text-xs text-slate-400">Try instead</p><p className="w-fit rounded-2xl rounded-tr-sm bg-violet-600 px-3 py-2">{result.rewrite}</p></>)}
                </div>
              </div>
            )}
            {result && <button onClick={() => { setActive(null); setShown(null); }} className="mt-3 flex items-center gap-1 text-xs text-slate-400 hover:text-white"><RotateCcw size={12} /> Reset</button>}
            <p className="mt-3 text-[11px] text-slate-500">Example results. The live check uses AI on your own text.</p>
          </div>
        </div>
      </div>
    </section>
  );
}
