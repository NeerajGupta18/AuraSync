import { Link } from "react-router-dom";
import { useAuth } from "../lib/auth";
import { Logo, buttonClass } from "./ui";

export function PublicNav() {
  const { user } = useAuth();
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-white/10 bg-ink/70 backdrop-blur-lg">
      <div className="mx-auto flex max-w-6xl items-center gap-6 px-4 py-3">
        <Link to="/"><Logo dark /></Link>
        <nav className="hidden gap-6 text-sm text-slate-300 md:flex">
          <a href="/#how" className="hover:text-white">How it works</a>
          <a href="/#features" className="hover:text-white">Features</a>
          <a href="/#privacy" className="hover:text-white">Privacy</a>
          <Link to="/try" className="hover:text-white">Try it</Link>
          <a href="/#app" className="hover:text-white">Get the app</a>
        </nav>
        <div className="ml-auto flex items-center gap-2">
          {user ? <Link to="/app" className={buttonClass("primary", "sm")}>Open app</Link> : (<>
            <Link to="/login" className="px-3 text-sm text-slate-300 hover:text-white">Sign in</Link>
            <Link to="/login?new=1" className={buttonClass("primary", "sm")}>Get started</Link>
          </>)}
        </div>
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-4 px-4 py-8 text-sm text-slate-500">
        <Logo className="text-base" />
        <span>Built by Neeraj Gupta, Krishna Renuse, Soham Satpute and Pratiyush Sharma, MIT-WPU.</span>
        <nav className="ml-auto flex gap-4">
          <Link to="/privacy" className="hover:text-slate-800">Privacy</Link>
          <a href="https://github.com/NeerajGupta18/AuraSync" className="hover:text-slate-800">GitHub</a>
        </nav>
      </div>
    </footer>
  );
}
