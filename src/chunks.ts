import type { Chunk } from "./types.js";
import { config } from "./config.js";

/**
 * Merge rolling auto-caption windows by the longest suffix/prefix overlap.
 * Input cues are full rolling lines; output cues are incremental new text.
 */
export function dedupCues(cues: Chunk[]): Chunk[] {
  const out: Chunk[] = [];
  let accWords: string[] = [];
  for (const cue of cues) {
    const text = cue.text.trim();
    if (!text) continue;
    const words = text.split(/\s+/).filter(Boolean);
    if (words.length === 0) continue;
    // Longest suffix of the accumulated words that equals a prefix of this cue.
    let overlap = 0;
    const max = Math.min(accWords.length, words.length);
    for (let k = max; k > 0; k--) {
      let match = true;
      for (let i = 0; i < k; i++) {
        if (accWords[accWords.length - k + i] !== words[i]) {
          match = false;
          break;
        }
      }
      if (match) {
        overlap = k;
        break;
      }
    }
    const newWords = words.slice(overlap);
    if (newWords.length > 0) {
      out.push({ text: newWords.join(" "), start: cue.start, end: cue.end });
      accWords = accWords.concat(newWords);
    }
  }
  return out;
}

export function chunkCues(
  videoId: string,
  cues: Chunk[],
  targetWords = config.chunkWords,
): Array<Chunk & { url: string }> {
  const chunks: Array<Chunk & { url: string }> = [];
  let parts: string[] = [];
  let start: number | null = null;
  let end: number | null = null;
  let words = 0;
  for (const cue of cues) {
    const cueWords = cue.text.split(/\s+/).filter(Boolean);
    if (start === null) start = cue.start;
    if (words > 0 && words + cueWords.length > targetWords) {
      chunks.push({
        text: parts.join(" "),
        start,
        end: end ?? start,
        url: `https://www.youtube.com/watch?v=${videoId}&t=${Math.floor(start)}`,
      });
      parts = [];
      start = cue.start;
      words = 0;
    }
    parts.push(cue.text);
    end = cue.end;
    words += cueWords.length;
  }
  if (parts.length > 0 && start !== null) {
    chunks.push({
      text: parts.join(" "),
      start,
      end: end ?? start,
      url: `https://www.youtube.com/watch?v=${videoId}&t=${Math.floor(start)}`,
    });
  }
  return chunks;
}
