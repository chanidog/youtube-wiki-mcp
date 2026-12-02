import { fetchTranscript } from "youtube-transcript";
import type { Chunk } from "./types.js";

export interface CaptionResult {
  title?: string;
  cues: Chunk[];
}

function cleanText(text: string): string {
  return text
    .replace(/\r/g, "")
    .replace(/\n+/g, " ")
    .replace(/<[^>]+>/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

async function fetchTitle(videoId: string): Promise<string | undefined> {
  const url = `https://www.youtube.com/oembed?url=${encodeURIComponent(
    `https://www.youtube.com/watch?v=${videoId}`,
  )}&format=json`;
  const res = await fetch(url, { signal: AbortSignal.timeout(15000) });
  if (!res.ok) {
    throw new Error("video unavailable, private, or deleted");
  }
  const data = (await res.json()) as { title?: string };
  return data.title;
}

export async function fetchCaptions(videoId: string): Promise<CaptionResult> {
  const title = await fetchTitle(videoId);
  let segments: Awaited<ReturnType<typeof fetchTranscript>>;
  try {
    segments = await fetchTranscript(videoId, { lang: "en" });
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    if (/too many|rate/i.test(msg)) {
      throw new Error("YouTube rate-limited the caption request; try again later");
    }
    throw new Error("no captions available for this video");
  }
  if (!segments || segments.length === 0) {
    throw new Error("no captions available for this video");
  }
  const cues: Chunk[] = [];
  for (const s of segments) {
    const text = cleanText(s.text);
    if (!text) continue;
    const start = Math.max(0, (s.offset ?? 0) / 1000);
    const duration = Math.max(0.01, (s.duration ?? 0) / 1000);
    cues.push({ text, start, end: start + duration });
  }
  if (cues.length === 0) {
    throw new Error("no captions available for this video");
  }
  return { title, cues };
}
