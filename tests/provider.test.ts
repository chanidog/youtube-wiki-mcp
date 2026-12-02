import { afterEach, describe, expect, it, vi } from "vite-plus/test";
import { chat } from "../src/provider.js";
import { config } from "../src/config.js";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("provider", () => {
  it("retries on 402 and then returns the answer", async () => {
    config.chatUrl = "https://example.test/openai";
    const responses = [
      new Response("", { status: 402, headers: { "retry-after": "0" } }),
      new Response(
        JSON.stringify({ choices: [{ message: { content: "OK" } }], usage: { total_tokens: 3 } }),
        { status: 200, headers: { "content-type": "application/json" } },
      ),
    ];
    const fetchMock = vi.fn(async () => responses.shift() as Response);
    vi.stubGlobal("fetch", fetchMock);

    const result = await chat([{ role: "user", content: "hi" }]);
    expect(result.content).toBe("OK");
    expect(result.usage.total_tokens).toBe(3);
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it("throws on non-retryable 400", async () => {
    config.chatUrl = "https://example.test/openai";
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response("bad", { status: 400 })),
    );
    await expect(chat([{ role: "user", content: "hi" }])).rejects.toThrow(/400/);
  });
});
