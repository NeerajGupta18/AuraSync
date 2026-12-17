import { Check, X } from "lucide-react";
import { useEffect, useRef, useState, type PointerEvent } from "react";

/** A persona card built from CSS 3D faces. Drag to tilt it, click to flip it. */
export function PersonaFlipCard() {
  const [flipped, setFlipped] = useState(false);
  const [tilt, setTilt] = useState({ x: 0, y: 0 });
  const idle = useRef(true);
  useEffect(() => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let f = 0;
    const tick = (t: number) => { if (idle.current) setTilt({ x: Math.sin(t / 1700) * 6, y: Math.sin(t / 2300) * 12 }); f = requestAnimationFrame(tick); };
    f = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(f);
  }, []);
  const move = (e: PointerEvent<HTMLDivElement>) => {
    const r = e.currentTarget.getBoundingClientRect();
    idle.current = false;
    setTilt({ x: -((e.clientY - r.top) / r.height - 0.5) * 20, y: ((e.clientX - r.left) / r.width - 0.5) * 26 });
  };

  const face = "absolute inset-0 rounded-3xl p-6 [backface-visibility:hidden] shadow-2xl";
  return (
    <div className="flex justify-center py-4 [perspective:1200px]">
      <div onPointerMove={move} onPointerLeave={() => { idle.current = true; }} onClick={() => setFlipped(!flipped)}
        role="button" aria-label="Persona card. Click to flip." tabIndex={0} onKeyDown={(e) => e.key === "Enter" && setFlipped(!flipped)}
        className="relative h-[400px] w-[300px] cursor-pointer [transform-style:preserve-3d] transition-transform duration-700"
        style={{ transform: `rotateX(${tilt.x}deg) rotateY(${tilt.y + (flipped ? 180 : 0)}deg)` }}>
        <div className={`${face} bg-gradient-to-br from-violet-600 via-fuchsia-600 to-teal-500 text-white`}>
          <p className="text-xs font-semibold tracking-widest text-white/70 uppercase">Cognitive Persona Card</p>
          <div className="mt-6 grid size-16 place-items-center rounded-2xl bg-white/20 text-2xl font-bold">R</div>
          <p className="mt-4 text-2xl font-bold">Riya</p>
          <p className="text-sm text-white/80">Younger sister · 480 messages</p>
          <p className="mt-4 text-sm leading-relaxed">A warm, playful younger sister under exam pressure who wants support, not advice.</p>
          <div className="mt-5 flex flex-wrap gap-1.5 text-xs">
            {["very casual", "emoji", "board exams", "K-dramas"].map((t) => <span key={t} className="rounded-full bg-white/20 px-2.5 py-1">{t}</span>)}
          </div>
          <p className="absolute bottom-5 text-xs text-white/70">Click to flip</p>
        </div>
        <div className={`${face} bg-white text-slate-800 [transform:rotateY(180deg)]`}>
          <p className="text-xs font-semibold tracking-widest text-violet-600 uppercase">When you message Riya</p>
          <p className="mt-4 text-sm font-semibold">Do</p>
          <ul className="mt-1 space-y-1.5 text-sm">{["Be warm and encouraging", "Keep the inside jokes", "Ask before giving advice"].map((d) => <li key={d} className="flex gap-2"><Check size={16} className="text-emerald-500" />{d}</li>)}</ul>
          <p className="mt-4 text-sm font-semibold">Avoid</p>
          <ul className="mt-1 space-y-1.5 text-sm">{["Comparing her marks", "Lecturing her", "One-word replies"].map((d) => <li key={d} className="flex gap-2"><X size={16} className="text-red-500" />{d}</li>)}</ul>
          <p className="mt-4 text-sm font-semibold">Current mood</p>
          <p className="text-sm text-slate-600">Tired from studying, wants encouragement</p>
        </div>
      </div>
    </div>
  );
}
