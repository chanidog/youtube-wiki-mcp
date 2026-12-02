import { McpServer } from "@modelcontextprotocol/server";
import { z } from "zod";

import { fetchCaptions } from "./captions.js";
import { chunkCues, dedupCues } from "./chunks.js";
import { config } from "./config.js";
import { embed } from "./provider.js";
import { answer } from "./qa.js";
import {
  getChunks,
  getPages,
  getToc,
  getVideo,
  hasWiki,
  saveIndex,
  saveWiki,
  setState,
  upsertVideo,
  withLock,
} from "./store.js";
import type { VideoRecord } from "./types.js";
import { normalizeVideoId } from "./urls.js";
import { generateWiki } from "./wiki.js";

function errorMessage(err: unknown): string {
  return err instanceof Error ? err.message : String(err);
}

async function ensureIndexed(videoId: string, url: string): Promise<VideoRecord> {
  return withLock(videoId, async () => {
    let record = getVideo(videoId);
    if (!record) record = upsertVideo(videoId, url);
    if (
      record.state === "indexed" ||
      record.state === "wiki_ready" ||
      record.state === "wiki_generating"
    ) {
      return record;
    }
    setState(videoId, "fetching");
    try {
      const { title, cues } = await fetchCaptions(videoId);
      const chunks = chunkCues(videoId, dedupCues(cues));
      if (chunks.length === 0) throw new Error("no captions available for this video");
      let embeddings: number[][] | undefined;
      if (config.retrieval === "embeddings" && config.embeddingsUrl) {
        embeddings = await embed(chunks.map((chunk) => chunk.text));
      }
      saveIndex(videoId, chunks, title, embeddings);
    } catch (err) {
      setState(videoId, "failed", errorMessage(err));
      throw err;
    }
    return getVideo(videoId) as VideoRecord;
  });
}

async function ensureWiki(videoId: string, refresh: boolean) {
  return withLock(`${videoId}:wiki`, async () => {
    if (!refresh && hasWiki(videoId)) {
      return getToc(videoId) ?? [];
    }
    const record = getVideo(videoId);
    if (!record) throw new Error("video is not indexed");
    const chunks = getChunks(videoId);
    if (chunks.length === 0) throw new Error("no chunks available");
    setState(videoId, "wiki_generating");
    try {
      const { toc, pages } = await generateWiki(videoId, chunks);
      saveWiki(videoId, toc, pages);
      return toc;
    } catch (err) {
      setState(videoId, "failed", errorMessage(err));
      throw err;
    }
  });
}

export function buildServer(): McpServer {
  const server = new McpServer({ name: "youtube-wiki", version: "0.1.0" });

  server.registerTool(
    "ask_wiki_question",
    {
      description: "Ask a question about a YouTube video; answer grounded in its transcript.",
      inputSchema: z.object({
        video_url_or_id: z.string().describe("YouTube URL or 11-character video ID"),
        question: z.string().describe("Question to answer from the transcript"),
      }),
    },
    async ({ video_url_or_id, question }) => {
      try {
        const videoId = normalizeVideoId(video_url_or_id);
        upsertVideo(videoId, video_url_or_id);
        const record = await ensureIndexed(videoId, video_url_or_id);
        const result = await answer(videoId, question, getChunks(videoId));
        const payload = { video_id: videoId, title: record.title, ...result };
        return { content: [{ type: "text", text: JSON.stringify(payload) }] };
      } catch (err) {
        return { content: [{ type: "text", text: errorMessage(err) }], isError: true };
      }
    },
  );

  server.registerTool(
    "read_wiki_structure",
    {
      description: "Return the generated table of contents for a YouTube video.",
      inputSchema: z.object({
        video_url_or_id: z.string().describe("YouTube URL or 11-character video ID"),
        refresh: z.boolean().optional().describe("Regenerate the wiki"),
      }),
    },
    async ({ video_url_or_id, refresh }) => {
      try {
        const videoId = normalizeVideoId(video_url_or_id);
        upsertVideo(videoId, video_url_or_id);
        const record = await ensureIndexed(videoId, video_url_or_id);
        const toc = await ensureWiki(videoId, Boolean(refresh));
        const payload = { video_id: videoId, title: record.title, structure: toc };
        return { content: [{ type: "text", text: JSON.stringify(payload) }] };
      } catch (err) {
        return { content: [{ type: "text", text: errorMessage(err) }], isError: true };
      }
    },
  );

  server.registerTool(
    "read_wiki_contents",
    {
      description: "Return generated wiki pages for a YouTube video, optionally one section.",
      inputSchema: z.object({
        video_url_or_id: z.string().describe("YouTube URL or 11-character video ID"),
        section: z.string().optional().describe("Only return this section title"),
        refresh: z.boolean().optional().describe("Regenerate the wiki"),
      }),
    },
    async ({ video_url_or_id, section, refresh }) => {
      try {
        const videoId = normalizeVideoId(video_url_or_id);
        upsertVideo(videoId, video_url_or_id);
        const record = await ensureIndexed(videoId, video_url_or_id);
        await ensureWiki(videoId, Boolean(refresh));
        let pages = getPages(videoId);
        if (section) {
          pages = pages.filter((page) => page.title.toLowerCase() === section.toLowerCase());
        }
        const payload = {
          video_id: videoId,
          title: record.title,
          pages: pages.map(({ title, parent, content }) => ({ title, parent, content })),
        };
        return { content: [{ type: "text", text: JSON.stringify(payload) }] };
      } catch (err) {
        return { content: [{ type: "text", text: errorMessage(err) }], isError: true };
      }
    },
  );

  return server;
}
