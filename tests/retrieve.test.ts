import { describe, expect, it } from "vite-plus/test";
import { bm25 } from "../src/retrieve.js";

const chunks = [
  { text: "the cat sat on the mat", start: 0, end: 2 },
  { text: "quantum physics and wave functions", start: 2, end: 4 },
  { text: "mat colours and fabrics", start: 4, end: 6 },
];

describe("bm25", () => {
  it("ranks chunks containing query terms higher", () => {
    const results = bm25("vid", chunks, "quantum wave", 2);
    expect(results[0].text).toContain("quantum");
    expect(results[0].url).toContain("watch?v=vid&t=2");
  });

  it("returns nothing when no terms match", () => {
    expect(bm25("vid", chunks, "zzzz")).toEqual([]);
  });
});
