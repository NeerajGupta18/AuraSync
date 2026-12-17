import { ArrowRight, Brain, FileText, History, Languages, Lock, MessageCircleHeart, ShieldCheck, Sparkles, Trash2, Upload, UserCheck, Wand2 } from "lucide-react";
import { Link } from "react-router-dom";
import { AppDownload } from "../components/AppDownload";
import { Hero } from "../components/Hero";
import { Footer, PublicNav } from "../components/Nav";
import { PersonaFlipCard } from "../components/PersonaFlipCard";
import { buttonClass } from "../components/ui";

const steps = [
  { icon: Upload, title: "Export a chat", text: "In WhatsApp, open a chat → Export chat → Without media. Upload the .txt file." },
  { icon: Brain, title: "Get a persona card", text: "Key moments are retrieved from the chat and turned into a Cognitive Persona Card." },
  { icon: Sparkles, title: "Check every draft", text: "Type a message. See friction, their likely reply and a better version." },
];
const features = [
  { icon: MessageCircleHeart, title: "Predicted reaction", text: "Read how they would probably reply, in their own voice." },
  { icon: Brain, title: "Theory of Mind alerts", text: "Tone, urgency, emotional triggers and wrong assumptions, phrase by phrase." },
  { icon: Wand2, title: "Rewrites in your style", text: "A suggested version that keeps what you meant and drops the friction." },
  { icon: FileText, title: "Knowledge gaps", text: "Spot what you assume they know but they probably don't." },
  { icon: Languages, title: "Hinglish friendly", text: "Built and tested on real Indian chats: English, Hindi and Hinglish." },
  { icon: History, title: "History per person", text: "Every check is saved to that persona so you can see what worked." },
];
const privacy = [
  { icon: Trash2, text: "Uploaded chats are processed in memory and never stored. Only the persona card is saved." },
  { icon: ShieldCheck, text: "Phone numbers, emails and links are removed before any text reaches the AI." },
  { icon: Lock, text: "Each account sees only its own personas. Passwords are hashed; sessions use secure cookies." },
  { icon: UserCheck, text: "Download everything or delete your account at any time." },
];

export default function Landing() {
  return (
    <div>
      <PublicNav />
      <Hero />

      <section id="how" className="mx-auto max-w-6xl scroll-mt-20 px-4 py-20 sm:py-28">
        <p className="text-sm font-semibold tracking-wide text-violet-700 uppercase">How it works</p>
        <h2 className="mt-2 max-w-2xl text-3xl font-bold tracking-tight sm:text-4xl">Three steps from a chat history to a message that lands well.</h2>
        <ol className="relative mt-12 grid gap-8 md:grid-cols-3">
          <div aria-hidden className="absolute top-6 right-[16%] left-[16%] hidden h-px bg-gradient-to-r from-violet-300 via-fuchsia-300 to-teal-300 md:block" />
          {steps.map(({ icon: Icon, title, text }, i) => (
            <li key={title} className="relative">
              <span className="grid size-12 place-items-center rounded-2xl bg-white text-violet-700 shadow-sm ring-1 ring-slate-200"><Icon size={22} /></span>
              <p className="mt-4 text-xs font-semibold text-slate-500">STEP {i + 1}</p>
              <h3 className="font-semibold">{title}</h3>
              <p className="mt-1 text-sm text-slate-600">{text}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="border-y border-slate-200 bg-white">
        <div className="mx-auto grid max-w-6xl items-center gap-10 px-4 py-20 md:grid-cols-2">
          <div className="space-y-4">
            <p className="text-sm font-semibold tracking-wide text-violet-700 uppercase">The persona card</p>
            <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">A model of how they think, not just how they type.</h2>
            <p className="text-slate-600">Formality, stressors, triggers, interests, what they respond well to, and what they don't know yet. Every check uses this card to read your message through their eyes.</p>
            <p className="text-sm text-slate-500">Move your mouse over the card, and click it to flip.</p>
          </div>
          <PersonaFlipCard />
        </div>
      </section>

      <section id="features" className="mx-auto max-w-6xl scroll-mt-20 px-4 py-20 sm:py-28">
        <p className="text-sm font-semibold tracking-wide text-violet-700 uppercase">Features</p>
        <h2 className="mt-2 max-w-2xl text-3xl font-bold tracking-tight sm:text-4xl">Everything you wish you knew before pressing send.</h2>
        <div className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {features.map(({ icon: Icon, title, text }) => (
            <div key={title} className="group rounded-2xl border border-slate-200 bg-white p-6 transition hover:-translate-y-1 hover:border-violet-300 hover:shadow-lg">
              <span className="grid size-10 place-items-center rounded-xl bg-violet-50 text-violet-700 transition group-hover:bg-violet-600 group-hover:text-white"><Icon size={20} /></span>
              <h3 className="mt-4 font-semibold">{title}</h3>
              <p className="mt-1 text-sm text-slate-600">{text}</p>
            </div>
          ))}
        </div>
      </section>

      <section id="privacy" className="scroll-mt-16 bg-ink text-white">
        <div className="mx-auto grid max-w-6xl gap-10 px-4 py-20 md:grid-cols-2">
          <div className="space-y-4">
            <p className="text-sm font-semibold tracking-wide text-teal-300 uppercase">Privacy first</p>
            <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">Your chats are personal. We treat them that way.</h2>
            <p className="text-slate-400">A chat also contains the other person's words. Only upload chats you are allowed to analyse, and AuraSync keeps as little as possible.</p>
            <Link to="/privacy" className="inline-flex items-center gap-1 text-sm text-teal-300 hover:text-teal-200">Read the privacy details <ArrowRight size={14} /></Link>
          </div>
          <ul className="space-y-3">
            {privacy.map(({ icon: Icon, text }) => (
              <li key={text} className="flex items-start gap-3 rounded-xl border border-white/10 bg-white/5 p-4 text-sm text-slate-300"><Icon size={18} className="mt-0.5 shrink-0 text-teal-300" />{text}</li>
            ))}
          </ul>
        </div>
      </section>

      <AppDownload />

      <section className="mx-auto max-w-6xl px-4 py-20">
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-violet-600 via-fuchsia-600 to-teal-500 px-6 py-14 text-center text-white">
          <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">Send it right the first time.</h2>
          <p className="mt-3 text-violet-50">Try a demo persona now, no account needed.</p>
          <Link to="/try" className={`${buttonClass("light", "lg")} mt-6`}>Try AuraSync <ArrowRight size={18} /></Link>
        </div>
      </section>
      <Footer />
    </div>
  );
}
