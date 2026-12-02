import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it } from "vite-plus/test";
import {
  getChunks,
  getPages,
  getToc,
  getVideo,
  resetForTests,
  saveIndex,
  saveWiki,
  setState,
  upsertVideo,
} from "../src/store.js";

let file: string;

beforeEach(() => {
  file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "yw-store-")), "index.json");
  resetForTests(file);
});

afterEach(() => {
  fs.rmSync(path.dirname(file), { recursive: true, force: true });
});

describe("store", () => {
  it("persists videos, chunks, and wiki pages", () => {
    upsertVideo("vid", "https://youtu.be/vid");
    saveIndex("vid", [{ text: "hello", start: 0, end: 1 }], "Title");
    saveWiki(
      "vid",
      [{ title: "Intro", purpose: "intro", parent: null }],
      [{ title: "Intro", parent: null, content: "body" }],
    );

    expect(getVideo("vid")?.title).toBe("Title");
    expect(getChunks("vid")).toHaveLength(1);
    expect(getToc("vid")?.[0].title).toBe("Intro");
    expect(getPages("vid")[0].content).toBe("body");
  });

  it("reuses an existing record on re-ingest", () => {
    upsertVideo("vid", "https://youtu.be/vid");
    upsertVideo("vid", "https://youtu.be/vid?t=5");
    expect(Object.keys(JSON.parse(fs.readFileSync(file, "utf8")).videos)).toEqual(["vid"]);
  });

  it("records failed state", () => {
    upsertVideo("vid", "https://youtu.be/vid");
    setState("vid", "failed", "boom");
    expect(getVideo("vid")?.state).toBe("failed");
    expect(getVideo("vid")?.error).toBe("boom");
  });
});
