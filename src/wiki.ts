import { chat } from "./provider.js";
import type { Chunk, WikiPage, WikiTocItem } from "./types.js";

export interface WikiResult {
  toc: WikiTocItem[];
  pages: WikiPage[];
}

function outline(chunks: Chunk[]): string {
  const lines = chunks.map((c) => {
    const first = c.text.split(".")[0] ?? c.text;
    return `[t=${c.start.toFixed(1)}] ${first.slice(0, 120).trim()}`;
  });
  let text = lines.join("\n");
  if (text.length > 4000) text = text.slice(0, 4000);
  return text;
}

function stripFences(text: string): string {
  const trimmed = text.trim();
  if (!trimmed.startsWith("```")) return trimmed;
  const lines = trimmed.split("\n");
  if (lines[0].startsWith("```")) lines.shift();
  if (lines.length > 0 && lines[lines.length - 1].trim().startsWith("```")) lines.pop();
  return lines.join("\n").trim();
}

function parseJson(text: string): unknown {
  const cleaned = stripFences(text);
  try {
    return JSON.parse(cleaned);
  } catch {
    const start = cleaned.indexOf("{");
    const end = cleaned.lastIndexOf("}");
    if (start >= 0 && end > start) {
      try {
        return JSON.parse(cleaned.slice(start, end + 1));
      } catch {
        return undefined;
      }
    }
    return undefined;
  }
}

function normalize(value: unknown): WikiResult | undefined {
  if (!value || typeof value !== "object") return undefined;
  const obj = value as { toc?: unknown; pages?: unknown };
  if (!Array.isArray(obj.toc)) return undefined;
  const toc: WikiTocItem[] = [];
  for (const item of obj.toc) {
    if (!item || typeof item !== "object") continue;
    const row = item as Record<string, unknown>;
    if (typeof row.title !== "string" || !row.title.trim()) continue;
    toc.push({
      title: row.title.trim(),
      purpose: typeof row.purpose === "string" ? row.purpose : "",
      parent: typeof row.parent === "string" ? row.parent : null,
    });
  }
  if (toc.length === 0) return undefined;
  if (!toc.some((item) => item.title.toLowerCase() === "glossary")) {
    toc.push({ title: "Glossary", purpose: "Key terms from the video.", parent: null });
  }
  const pages: WikiPage[] = [];
  if (Array.isArray(obj.pages)) {
    for (const item of obj.pages) {
      if (!item || typeof item !== "object") continue;
      const row = item as Record<string, unknown>;
      if (typeof row.title !== "string" || typeof row.content !== "string") continue;
      pages.push({
        title: row.title.trim(),
        parent: typeof row.parent === "string" ? row.parent : null,
        content: row.content.trim(),
      });
    }
  }
  if (pages.length === 0) {
    for (const section of toc) {
      pages.push({
        title: section.title,
        parent: section.parent,
        content: `_${section.purpose || "Transcript excerpt."}_`,
      });
    }
  }
  return { toc, pages };
}

function fallback(videoId: string, chunks: Chunk[]): WikiResult {
  const sections = Math.min(6, Math.max(2, Math.ceil(chunks.length / 2)));
  const per = Math.max(1, Math.ceil(chunks.length / sections));
  const toc: WikiTocItem[] = [];
  const pages: WikiPage[] = [];
  for (let i = 0; i < sections; i++) {
    const group = chunks.slice(i * per, (i + 1) * per);
    if (group.length === 0) continue;
    const title = `Part ${i + 1}`;
    toc.push({ title, purpose: `Transcript from ${group[0].start.toFixed(0)}s.`, parent: null });
    const lines = group.map(
      (c) =>
        `- [t=${c.start.toFixed(1)}](https://www.youtube.com/watch?v=${videoId}&t=${Math.floor(c.start)}) ${c.text.slice(0, 240)}`,
    );
    pages.push({ title, parent: null, content: lines.join("\n") });
  }
  toc.push({ title: "Glossary", purpose: "Key terms from the video.", parent: null });
  pages.push({ title: "Glossary", parent: null, content: "_Glossary generation unavailable._" });
  return { toc, pages };
}

export async function generateWiki(videoId: string, chunks: Chunk[]): Promise<WikiResult> {
  const prompt = [
    "You build a compact wiki for a YouTube video from transcript excerpts.",
    "Return ONLY valid JSON, no markdown fences, with this shape:",
    '{"toc":[{"title":"...","purpose":"...","parent":null}],"pages":[{"title":"...","content":"..."}]}',
    'Rules: max 5 sections, always include a "Glossary" section, and give each page 3-5 bullet points.',
    `Cite with markdown links like https://www.youtube.com/watch?v=${videoId}&t=SECONDS using the outline timestamps.`,
    "Keep each page under 80 words.",
    "",
    "Outline:",
    outline(chunks),
  ].join("\n");

  const { content } = await chat([
    { role: "system", content: "You produce strict JSON for a wiki generator." },
    { role: "user", content: prompt },
  ]);
  const parsed = normalize(parseJson(content));
  if (parsed) return parsed;
  return fallback(videoId, chunks);
}
