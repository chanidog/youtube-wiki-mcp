import { describe, expect, it } from "vite-plus/test";
import { normalizeVideoId } from "../src/urls.js";

describe("normalizeVideoId", () => {
  it("accepts a bare id", () => {
    expect(normalizeVideoId("dQw4w9WgXcQ")).toBe("dQw4w9WgXcQ");
  });

  it("accepts a watch URL", () => {
    expect(normalizeVideoId("https://www.youtube.com/watch?v=dQw4w9WgXcQ")).toBe("dQw4w9WgXcQ");
  });

  it("accepts youtu.be with params", () => {
    expect(normalizeVideoId("https://youtu.be/rAkerV8rlow?si=abc")).toBe("rAkerV8rlow");
  });

  it("accepts shorts", () => {
    expect(normalizeVideoId("https://www.youtube.com/shorts/dQw4w9WgXcQ")).toBe("dQw4w9WgXcQ");
  });

  it("rejects non-YouTube input", () => {
    expect(() => normalizeVideoId("https://example.com/foo")).toThrow(/Invalid YouTube/);
  });
});
