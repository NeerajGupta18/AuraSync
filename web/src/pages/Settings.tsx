import { Download } from "lucide-react";
import { useState } from "react";
import { AppShell, PageTitle } from "../components/AppShell";
import { Button, Card, ErrorText, Input } from "../components/ui";
import { api } from "../lib/api";

export default function Settings() {
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function download() {
    try {
      const data = await api("/account/export");
      const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
      Object.assign(document.createElement("a"), { href: url, download: "aurasync-data.json" }).click();
      URL.revokeObjectURL(url);
    } catch (e) { setError((e as Error).message); }
  }
  async function remove() {
    if (!confirm("Permanently delete your account, personas and history? This cannot be undone.")) return;
    try { await api("/account/delete", { method: "POST", json: { password } }); location.assign("/"); }
    catch (e) { setError((e as Error).message); }
  }

  return (
    <AppShell>
      <PageTitle title="Settings" sub="Your data and your account." />
      <Card className="space-y-3">
        <h2 className="font-semibold">Download your data</h2>
        <p className="text-sm text-slate-600">All persona cards and message checks, as a JSON file.</p>
        <Button variant="outline" onClick={download}><Download size={16} /> Download my data</Button>
      </Card>
      <Card className="space-y-3">
        <h2 className="font-semibold">Delete account</h2>
        <p className="text-sm text-slate-600">Removes your account, every persona card and all history. Enter your password to confirm.</p>
        <div className="flex max-w-md gap-2">
          <Input type="password" aria-label="Password to delete account" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} />
          <Button variant="danger" disabled={!password} onClick={remove}>Delete</Button>
        </div>
        <ErrorText>{error}</ErrorText>
      </Card>
    </AppShell>
  );
}
