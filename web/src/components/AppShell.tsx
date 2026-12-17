import { LogOut, Settings, Users } from "lucide-react";
import { useEffect, type ReactNode } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../lib/auth";
import { Logo, Skeleton, cn } from "./ui";

export function AppShell({ children }: { children: ReactNode }) {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();
  useEffect(() => { if (user === null) navigate("/login", { replace: true }); }, [user, navigate]);

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/85 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center gap-3 px-4 py-2.5">
          <Link to="/app" className="shrink-0"><Logo className="[&>img]:size-7" /></Link>
          <nav className="ml-2 flex gap-1 text-sm">
            {([["/app", "Personas", Users], ["/app/settings", "Settings", Settings]] as const).map(([to, label, Icon]) => (
              <NavLink key={to} to={to} end className={({ isActive }) => cn("flex items-center gap-1.5 rounded-lg px-3 py-1.5", isActive ? "bg-violet-50 font-medium text-violet-800" : "text-slate-600 hover:bg-slate-100")}>
                <Icon size={16} className="hidden sm:block" />{label}
              </NavLink>
            ))}
          </nav>
          <span className="ml-auto hidden truncate text-sm text-slate-500 sm:block">{user?.name}</span>
          <button aria-label="Sign out" title="Sign out" onClick={async () => { await signOut(); navigate("/"); }} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"><LogOut size={17} /></button>
        </div>
      </header>
      <main className="mx-auto max-w-6xl space-y-6 px-4 py-8">{user ? children : <Skeleton className="h-40" />}</main>
    </div>
  );
}

export function PageTitle({ title, sub, action }: { title: ReactNode; sub?: ReactNode; action?: ReactNode }) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-4">
      <div><h1 className="text-2xl font-bold tracking-tight sm:text-3xl">{title}</h1>{sub && <p className="mt-1 text-slate-600">{sub}</p>}</div>
      {action}
    </div>
  );
}
