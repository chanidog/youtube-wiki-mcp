import { afterEach, describe, expect, it, vi } from "vite-plus/test";
import { generateWiki } from "../src/wiki.js";
import { config } from "../src/config.js";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("wiki", () => {
  it("parses a single-call JSON wiki", async () => {
    config.chatUrl = "https://example.test/openai";
    const payload = {
      toc: [
        { title: "Intro", purpose: "start", parent: null },
        { title: "Glossary", purpose: "terms", parent: null },
      ],
      pages: [
        { title: "Intro", content: "Hello https://www.youtube.com/watch?v=vid&t=0" },
        { title: "Glossary", content: "Term: hello" },
      ],
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response(
            JSON.stringify({
              choices: [{ message: { content: JSON.stringify(payload) } }],
              usage: {},
            }),
            { status: 200, headers: { "content-type": "application/json" } },
          ),
      ),
    );

    const result = await generateWiki("vid", [{ text: "hello world", start: 0, end: 2 }]);
    expect(result.toc.map((t) => t.title)).toContain("Glossary");
    expect(result.pages[0].content).toContain("watch?v=vid&t=0");
  });

  it("falls back to a transcript wiki when JSON is invalid", async () => {
    config.chatUrl = "https://example.test/openai";
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response(
            JSON.stringify({ choices: [{ message: { content: "not json" } }], usage: {} }),
            { status: 200, headers: { "content-type": "application/json" } },
          ),
      ),
    );
    const result = await generateWiki("vid", [
      { text: "hello world", start: 0, end: 2 },
      { text: "goodbye world", start: 2, end: 4 },
    ]);
    expect(result.toc.length).toBeGreaterThan(0);
    expect(result.pages[0].content).toContain("watch?v=vid&t=");
  });
});
