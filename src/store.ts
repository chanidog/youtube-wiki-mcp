import fs from "node:fs";
import path from "node:path";
import { config } from "./config.js";
import type { Chunk, StoreData, VideoRecord, WikiPage, WikiTocItem } from "./types.js";

let data: StoreData = { videos: {} };
let loaded = false;
let storePath = config.storePath;

function ensureDir(file: string): void {
  fs.mkdirSync(path.dirname(file), { recursive: true });
}

function load(): void {
  if (loaded) return;
  loaded = true;
  try {
    const raw = fs.readFileSync(storePath, "utf8");
    const parsed = JSON.parse(raw) as StoreData;
    if (parsed && typeof parsed === "object" && parsed.videos) data = parsed;
  } catch {
    data = { videos: {} };
  }
}

function save(): void {
  ensureDir(storePath);
  const tmp = `${storePath}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(data), "utf8");
  fs.renameSync(tmp, storePath);
}

export function getVideo(id: string): VideoRecord | undefined {
  load();
  return data.videos[id];
}

export function upsertVideo(id: string, url: string): VideoRecord {
  load();
  const existing = data.videos[id];
  if (existing) {
    existing.url = url;
    existing.updatedAt = Date.now();
    save();
    return existing;
  }
  const record: VideoRecord = {
    id,
    url,
    state: "new",
    updatedAt: Date.now(),
  };
  data.videos[id] = record;
  save();
  return record;
}

export function setState(id: string, state: VideoRecord["state"], error?: string): void {
  load();
  const rec = data.videos[id];
  if (!rec) return;
  rec.state = state;
  rec.error = error;
  rec.updatedAt = Date.now();
  save();
}

export function saveIndex(
  id: string,
  chunks: Chunk[],
  title?: string,
  embeddings?: number[][],
): void {
  load();
  const rec = data.videos[id];
  if (!rec) throw new Error(`unknown video ${id}`);
  rec.chunks = chunks;
  rec.embeddings = embeddings;
  rec.title = title ?? rec.title;
  rec.state = "indexed";
  rec.error = undefined;
  rec.updatedAt = Date.now();
  save();
}

export function getChunks(id: string): Chunk[] {
  load();
  return data.videos[id]?.chunks ?? [];
}

export function getEmbeddings(id: string): number[][] | undefined {
  load();
  return data.videos[id]?.embeddings;
}

export function saveWiki(id: string, toc: WikiTocItem[], pages: WikiPage[]): void {
  load();
  const rec = data.videos[id];
  if (!rec) throw new Error(`unknown video ${id}`);
  rec.toc = toc;
  rec.pages = pages;
  rec.state = "wiki_ready";
  rec.error = undefined;
  rec.updatedAt = Date.now();
  save();
}

export function getToc(id: string): WikiTocItem[] | undefined {
  load();
  return data.videos[id]?.toc;
}

export function getPages(id: string): WikiPage[] {
  load();
  return data.videos[id]?.pages ?? [];
}

export function hasWiki(id: string): boolean {
  load();
  return Boolean(data.videos[id]?.toc);
}

const tails = new Map<string, Promise<void>>();

export async function withLock<T>(id: string, fn: () => Promise<T>): Promise<T> {
  const prev = tails.get(id) ?? Promise.resolve();
  let release!: () => void;
  const next = new Promise<void>((resolve) => {
    release = resolve;
  });
  tails.set(id, next);
  await prev;
  try {
    return await fn();
  } finally {
    release();
    if (tails.get(id) === next) tails.delete(id);
  }
}

/** Test helper: point the store at a fresh file and clear in-memory state. */
export function resetForTests(file: string): void {
  storePath = file;
  data = { videos: {} };
  loaded = false;
  tails.clear();
}
