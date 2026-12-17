import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode, TextareaHTMLAttributes } from "react";

export const cn = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(" ");

const variants = {
  primary: "bg-violet-600 text-white shadow-sm shadow-violet-900/20 hover:bg-violet-700",
  outline: "border border-slate-300 bg-white text-slate-800 hover:bg-slate-50",
  ghost: "text-slate-600 hover:bg-slate-100 hover:text-slate-900",
  danger: "bg-red-600 text-white hover:bg-red-700",
  light: "bg-white text-violet-800 hover:bg-violet-50",
  glass: "border border-white/20 bg-transparent text-white hover:bg-white/10",
};
const sizes = { sm: "h-8 px-3 text-sm", md: "h-10 px-4 text-sm", lg: "h-12 px-6 text-base" };

export function Button({ variant = "primary", size = "md", className, ...p }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: keyof typeof variants; size?: keyof typeof sizes }) {
  return <button className={cn("inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-all active:scale-[0.98] disabled:pointer-events-none disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-violet-500", variants[variant], sizes[size], className)} {...p} />;
}
export const buttonClass = (variant: keyof typeof variants = "primary", size: keyof typeof sizes = "md") =>
  cn("inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-all active:scale-[0.98]", variants[variant], sizes[size]);

const field = "w-full rounded-xl border border-slate-300 bg-white px-3 text-sm shadow-xs transition placeholder:text-slate-400 focus:border-violet-500 focus:outline-none focus:ring-4 focus:ring-violet-500/15";
export const Input = ({ className, ...p }: InputHTMLAttributes<HTMLInputElement>) => <input className={cn(field, "h-11", className)} {...p} />;
export const Textarea = ({ className, ...p }: TextareaHTMLAttributes<HTMLTextAreaElement>) => <textarea className={cn(field, "py-2.5", className)} {...p} />;

export const Field = ({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) => (
  <label className="block space-y-1.5">
    <span className="text-sm font-medium text-slate-700">{label}</span>
    {children}
    {hint && <span className="block text-xs text-slate-500">{hint}</span>}
  </label>
);

export const Card = ({ className, children }: { className?: string; children: ReactNode }) => (
  <div className={cn("rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6", className)}>{children}</div>
);

export const ErrorText = ({ children }: { children?: ReactNode }) =>
  children ? <p role="alert" className="rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{children}</p> : null;

export const Skeleton = ({ className }: { className?: string }) => <div className={cn("animate-pulse rounded-2xl bg-slate-200/70", className)} />;

export const Chip = ({ children, tone = "slate" }: { children: ReactNode; tone?: "slate" | "violet" | "teal" | "red" | "amber" | "green" }) => {
  const tones = { slate: "bg-slate-100 text-slate-700", violet: "bg-violet-50 text-violet-700", teal: "bg-teal-50 text-teal-700", red: "bg-red-50 text-red-700", amber: "bg-amber-50 text-amber-800", green: "bg-emerald-50 text-emerald-700" };
  return <span className={cn("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium", tones[tone])}>{children}</span>;
};

export function Logo({ dark, className }: { dark?: boolean; className?: string }) {
  return (
    <span className={cn("inline-flex items-center gap-2 text-lg font-bold tracking-tight", dark ? "text-white" : "text-slate-900", className)}>
      <img src="/favicon.svg" alt="" className="size-8" /> AuraSync
    </span>
  );
}
