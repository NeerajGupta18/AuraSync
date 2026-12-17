import { Apple, Download, Smartphone } from "lucide-react";
import QRCode from "qrcode";
import { useEffect, useState } from "react";
import { buttonClass } from "./ui";

/** Android download with a QR code. Hidden inside the app itself. */
export function AppDownload() {
  const [qr, setQr] = useState("");
  const inApp = typeof navigator !== "undefined" && navigator.userAgent.includes("AuraSyncApp");
  useEffect(() => {
    QRCode.toString(`${location.origin}/get-app/android`, { type: "svg", margin: 1, errorCorrectionLevel: "M", color: { dark: "#1e1b4b", light: "#ffffff" } }).then(setQr);
  }, []);
  if (inApp) return null;

  return (
    <section id="app" className="mx-auto max-w-6xl scroll-mt-20 px-4 pt-20">
      <div className="grid items-center gap-8 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm sm:p-10 md:grid-cols-[1fr_auto]">
        <div className="space-y-4">
          <p className="text-sm font-semibold tracking-wide text-violet-700 uppercase">Get the app</p>
          <h2 className="text-3xl font-bold tracking-tight">Check messages from your phone.</h2>
          <p className="max-w-lg text-slate-600">Scan the code with your Android phone to download the app. It uses the same account and personas as the website.</p>
          <a href="/get-app/android" className={buttonClass("primary", "lg")}><Download size={18} /> Download for Android</a>
          <ol className="space-y-1 text-sm text-slate-600">
            <li className="flex gap-2"><Smartphone size={16} className="mt-0.5 shrink-0 text-violet-700" />Open the downloaded file. If Android asks, allow installs from your browser, then tap Install.</li>
            <li className="flex gap-2"><Apple size={16} className="mt-0.5 shrink-0 text-violet-700" />On iPhone, open this site in Safari, tap Share, then Add to Home Screen.</li>
          </ol>
        </div>
        <figure className="mx-auto space-y-2 text-center">
          <div role="img" aria-label="QR code to download the Android app" className="size-48 rounded-2xl border border-slate-200 p-3 shadow-sm [&>svg]:size-full" dangerouslySetInnerHTML={{ __html: qr }} />
          <figcaption className="text-xs text-slate-500">Scan to download for Android</figcaption>
        </figure>
      </div>
    </section>
  );
}
