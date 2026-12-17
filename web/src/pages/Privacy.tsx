import { Footer, PublicNav } from "../components/Nav";
import { Card } from "../components/ui";

const sections: [string, string[]][] = [
  ["What is stored", ["Your name, email and password (the password only as a hash).", "Persona cards built from chats you upload, and the messages you check with them.", "Sign-in sessions and a count of AI requests, used for rate limits."]],
  ["What is not stored", ["The chat file itself. It is read in memory to build the persona card and then discarded."]],
  ["Who else processes it", ["Groq, the AI provider: the parts of a chat needed to build a card, and the messages you check. Phone numbers, emails and links are removed first. Names and other details in the text are not.", "The hosting and database providers that run this site."]],
  ["Other people's messages", ["A chat contains the other person's words. Only upload chats you are part of and may analyse, and think about how they would feel about it."]],
  ["Your choices", ["Download all your data, delete any persona, or delete your account from Settings."]],
];

export default function Privacy() {
  return (
    <div>
      <PublicNav />
      <main className="mx-auto max-w-2xl space-y-4 px-4 pt-28 pb-16">
        <h1 className="text-3xl font-bold tracking-tight">Privacy and security</h1>
        <p className="text-sm text-slate-600">AuraSync is a student research project from MIT-WPU. Please don't upload very sensitive conversations.</p>
        {sections.map(([title, points]) => (
          <Card key={title}><h2 className="font-semibold">{title}</h2><ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700">{points.map((p) => <li key={p}>{p}</li>)}</ul></Card>
        ))}
      </main>
      <Footer />
    </div>
  );
}
