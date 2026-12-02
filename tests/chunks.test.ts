import { describe, expect, it } from "vite-plus/test";
import { chunkCues, dedupCues } from "../src/chunks.js";

describe("chunks", () => {
  it("removes rolling duplicate windows", () => {
    const cues = [
      { text: "hello there", start: 0, end: 2 },
      { text: "hello there how are you", start: 2, end: 4 },
      { text: "how are you doing today", start: 4, end: 6 },
    ];
    const cleaned = dedupCues(cues);
    expect(cleaned.map((c) => c.text).join(" ")).toBe("hello there how are you doing today");
  });

  it("does not drop a letter when a word ends with the next word’s first letter", () => {
    const cleaned = dedupCues([
      { text: "video where I go over", start: 0, end: 1 },
      { text: "replicating the look", start: 1, end: 2 },
    ]);
    expect(cleaned.map((c) => c.text).join(" ")).toBe("video where I go over replicating the look");
  });

  it("builds chunks with timestamps and deep links", () => {
    const cues = [
      { text: "one two three", start: 0, end: 2 },
      { text: "four five six", start: 2, end: 4 },
    ];
    const chunks = chunkCues("dQw4w9WgXcQ", cues, 3);
    expect(chunks.length).toBeGreaterThan(1);
    for (const chunk of chunks) {
      expect(chunk.url).toContain("watch?v=dQw4w9WgXcQ&t=");
      expect(chunk.end).toBeGreaterThanOrEqual(chunk.start);
    }
  });
});
