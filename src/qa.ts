import { config } from "./config.js";
import { chat } from "./provider.js";
import { retrieve } from "./retrieve.js";
import type { Chunk, Evidence } from "./types.js";

export interface AnswerResult {
  answer: string;
  evidence: Evidence[];
  usage: Record<string, unknown>;
}

export async function answer(
  videoId: string,
  question: string,
  chunks: Chunk[],
): Promise<AnswerResult> {
  const evidence = await retrieve(videoId, question, chunks);
  if (evidence.length === 0) {
    return {
      answer: "I could not find relevant content in the transcript to answer this question.",
      evidence: [],
      usage: {},
    };
  }

  let context = "";
  for (const item of evidence) {
    const line = `[t=${item.start.toFixed(1)}] ${item.text}`;
    if (context.length + line.length > 12000) break;
    context += (context ? "\n" : "") + line;
  }

  const { content, usage } = await chat([
    {
      role: "system",
      content:
        "You answer questions about a YouTube video using only the provided transcript excerpts. " +
        `Cite sources with deep links like https://www.youtube.com/watch?v=${videoId}&t=12. ` +
        "If the answer is not in the excerpts, say you cannot answer from the transcript.",
    },
    {
      role: "user",
      content: `Transcript excerpts:\n${context}\n\nQuestion: ${question}`,
    },
  ]);

  return {
    answer: content.replace(/watch\?v=ID&/g, `watch?v=${videoId}&`).trim(),
    evidence,
    usage,
  };
}

export const defaultTopK = config.topK;
