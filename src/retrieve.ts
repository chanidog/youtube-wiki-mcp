import { config } from "./config.js";
import { embed } from "./provider.js";
import { getEmbeddings } from "./store.js";
import type { Chunk, Evidence } from "./types.js";

function tokenize(text: string): string[] {
  return (text.toLowerCase().match(/[a-z0-9']+/g) ?? []).filter((t) => t.length > 1);
}

function evidence(videoId: string, chunk: Chunk, score: number): Evidence {
  return {
    text: chunk.text,
    start: chunk.start,
    end: chunk.end,
    url: `https://www.youtube.com/watch?v=${videoId}&t=${Math.floor(chunk.start)}`,
    score,
  };
}

export function bm25(
  videoId: string,
  chunks: Chunk[],
  question: string,
  k = config.topK,
): Evidence[] {
  if (chunks.length === 0) return [];
  const docs = chunks.map((c) => tokenize(c.text));
  const df = new Map<string, number>();
  for (const doc of docs) {
    for (const term of new Set(doc)) df.set(term, (df.get(term) ?? 0) + 1);
  }
  const n = chunks.length;
  const avgdl = docs.reduce((sum, doc) => sum + doc.length, 0) / n || 1;
  const query = [...new Set(tokenize(question))];
  const k1 = 1.5;
  const b = 0.75;
  const scored = chunks.map((chunk, i) => {
    const doc = docs[i];
    const dl = doc.length || 1;
    const tf = new Map<string, number>();
    for (const term of doc) tf.set(term, (tf.get(term) ?? 0) + 1);
    let score = 0;
    for (const term of query) {
      const f = tf.get(term);
      if (!f) continue;
      const docsWithTerm = df.get(term) ?? 0;
      const idf = Math.log(1 + (n - docsWithTerm + 0.5) / (docsWithTerm + 0.5));
      score += (idf * (f * (k1 + 1))) / (f + k1 * (1 - b + (b * dl) / avgdl));
    }
    return { chunk, score };
  });
  return scored
    .filter((s) => s.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, k)
    .map((s) => evidence(videoId, s.chunk, s.score));
}

function cosine(a: number[], b: number[]): number {
  let dot = 0;
  let na = 0;
  let nb = 0;
  for (let i = 0; i < Math.min(a.length, b.length); i++) {
    dot += a[i] * b[i];
    na += a[i] * a[i];
    nb += b[i] * b[i];
  }
  return dot / (Math.sqrt(na) * Math.sqrt(nb) + 1e-12);
}

export async function retrieve(
  videoId: string,
  question: string,
  chunks: Chunk[],
): Promise<Evidence[]> {
  if (config.retrieval === "embeddings") {
    const stored = getEmbeddings(videoId);
    if (stored && stored.length === chunks.length) {
      try {
        const [queryVector] = await embed([question]);
        if (queryVector) {
          return chunks
            .map((chunk, i) => ({ chunk, score: cosine(queryVector, stored[i]) }))
            .sort((a, b) => b.score - a.score)
            .slice(0, config.topK)
            .map((s) => evidence(videoId, s.chunk, s.score));
        }
      } catch {
        // fall through to BM25
      }
    }
  }
  return bm25(videoId, chunks, question);
}
