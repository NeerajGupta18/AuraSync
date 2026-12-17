import "@fontsource-variable/inter";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import "./index.css";
import { AuthProvider } from "./lib/auth";
import Landing from "./pages/Landing";
import Login from "./pages/Login";
import PersonaDetail from "./pages/PersonaDetail";
import Personas from "./pages/Personas";
import Privacy from "./pages/Privacy";
import Settings from "./pages/Settings";
import Try from "./pages/Try";
import Upload from "./pages/Upload";

const NotFound = () => (
  <main className="grid min-h-screen place-items-center p-10 text-center"><div><h1 className="text-2xl font-bold">Page not found</h1><Link to="/" className="text-violet-700 underline">Go home</Link></div></main>
);

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/try" element={<Try />} />
          <Route path="/login" element={<Login />} />
          <Route path="/privacy" element={<Privacy />} />
          <Route path="/app" element={<Personas />} />
          <Route path="/app/upload" element={<Upload />} />
          <Route path="/app/personas/:id" element={<PersonaDetail />} />
          <Route path="/app/settings" element={<Settings />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  </StrictMode>,
);
