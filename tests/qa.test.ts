import { afterEach, describe, expect, it, vi } from "vite-plus/test";
import { answer } from "../src/qa.js";
import { config } from "../src/config.js";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("qa", () => {
  it("returns a cited answer and evidence", async () => {
    config.chatUrl = "https://example.test/openai";
    config.retrieval = "bm25";
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response(
            JSON.stringify({
              choices: [{ message: { content: "The cat sat on the mat [t=0.0]." } }],
              usage: { total_tokens: 10 },
            }),
            { status: 200, headers: { "content-type": "application/json" } },
          ),
      ),
    );
    const result = await answer("vid", "where did the cat sit?", [
      { text: "the cat sat on the mat", start: 0, end: 2 },
      { text: "unrelated text", start: 2, end: 4 },
    ]);
    expect(result.answer).toContain("cat");
    expect(result.evidence[0].url).toContain("watch?v=vid&t=0");
    expect(result.usage.total_tokens).toBe(10);
  });

  it("refuses when nothing matches", async () => {
    const result = await answer("vid", "zzzz", [{ text: "hello world", start: 0, end: 1 }]);
    expect(result.answer).toMatch(/could not find/i);
    expect(result.evidence).toEqual([]);
  });
});
