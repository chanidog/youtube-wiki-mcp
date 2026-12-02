import { afterEach, describe, expect, it, vi } from "vite-plus/test";

vi.mock("youtube-transcript", () => ({
  fetchTranscript: vi.fn(async () => [
    { text: "hello\nworld", duration: 2000, offset: 1000, lang: "en" },
    { text: "second line", duration: 1000, offset: 3000, lang: "en" },
  ]),
}));

import { fetchTranscript } from "youtube-transcript";
import { fetchCaptions } from "../src/captions.js";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.mocked(fetchTranscript).mockClear();
});

describe("captions", () => {
  it("maps segments to seconds and normalizes text", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(
        async () =>
          new Response(JSON.stringify({ title: "A title" }), {
            status: 200,
            headers: { "content-type": "application/json" },
          }),
      ),
    );
    const result = await fetchCaptions("dQw4w9WgXcQ");
    expect(result.title).toBe("A title");
    expect(result.cues[0]).toEqual({ text: "hello world", start: 1, end: 3 });
  });

  it("reports unavailable videos from oEmbed", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response("", { status: 404 })),
    );
    await expect(fetchCaptions("dQw4w9WgXcQ")).rejects.toThrow(/unavailable/);
  });

  it("reports missing captions", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(JSON.stringify({ title: "ok" }), { status: 200 })),
    );
    vi.mocked(fetchTranscript).mockResolvedValueOnce([]);
    await expect(fetchCaptions("dQw4w9WgXcQ")).rejects.toThrow(/no captions/);
  });
});
