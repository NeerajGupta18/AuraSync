import { frictionColor } from "../lib/color";

/** Half-circle gauge for a friction score from 0 to 10. */
export function FrictionGauge({ score, size = 160, dark }: { score: number; size?: number; dark?: boolean }) {
  const r = 70;
  const len = Math.PI * r;
  const color = frictionColor(score);
  return (
    <div className="relative" style={{ width: size, height: size * 0.62 }} role="img" aria-label={`Friction score ${score} out of 10`}>
      <svg viewBox="0 0 160 95" className="size-full">
        <path d="M10 85 A70 70 0 0 1 150 85" fill="none" stroke={dark ? "rgb(255 255 255 / 0.12)" : "#e2e8f0"} strokeWidth="12" strokeLinecap="round" />
        <path d="M10 85 A70 70 0 0 1 150 85" fill="none" stroke={color} strokeWidth="12" strokeLinecap="round"
          strokeDasharray={len} strokeDashoffset={len * (1 - score / 10)} style={{ transition: "stroke-dashoffset 0.9s cubic-bezier(.2,.7,.2,1), stroke 0.4s" }} />
      </svg>
      <div className="absolute inset-x-0 bottom-0 text-center">
        <span className="text-3xl font-bold tabular-nums" style={{ color }}>{score}</span>
        <span className={dark ? "text-sm text-white/50" : "text-sm text-slate-400"}>/10</span>
      </div>
    </div>
  );
}

export const recommendationText = { send: "Good to send", revise: "Worth revising", reconsider: "Reconsider sending" } as const;
