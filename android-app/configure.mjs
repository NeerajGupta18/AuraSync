// Writes capacitor.config.json. The app loads the live site, so every web deploy
// updates the app without a new APK. APP_URL sets the live address.
import { writeFileSync } from "node:fs";

const url = new URL(process.env.APP_URL || "");
if (url.protocol !== "https:") throw new Error("APP_URL must be an https address");

writeFileSync("capacitor.config.json", JSON.stringify({
  appId: "app.aurasync.android",
  appName: "AuraSync",
  webDir: "www",
  server: { url: url.origin, cleartext: false },
  // Lets the site know it is running inside the app.
  appendUserAgent: "AuraSyncApp",
  backgroundColor: "#0b0a1a",
}, null, 2));
console.log("App will load", url.origin);
