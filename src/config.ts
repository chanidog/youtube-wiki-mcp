import os from "node:os";
import path from "node:path";

function resolveChatUrl(base: string): string {
  if (base.endsWith("/chat/completions") || base.endsWith("/openai")) return base;
  return base.replace(/\/+$/, "") + "/chat/completions";
}

const dataDir =
  process.env.YOUTUBE_WIKI_DATA_DIR ??
  path.join(os.homedir(), ".local", "share", "youtube-wiki-mcp");

const llmBaseUrl = process.env.YOUTUBE_WIKI_LLM_BASE_URL ?? "https://text.pollinations.ai/openai";

export const config = {
  dataDir,
  storePath: path.join(dataDir, "index.json"),
  llmBaseUrl,
  chatUrl: resolveChatUrl(llmBaseUrl),
  embeddingsUrl: process.env.YOUTUBE_WIKI_EMBEDDINGS_URL ?? "",
  llmKey: process.env.YOUTUBE_WIKI_LLM_KEY ?? "",
  llmModel: process.env.YOUTUBE_WIKI_LLM_MODEL ?? "openai-fast",
  retrieval: (process.env.YOUTUBE_WIKI_RETRIEVAL ?? "bm25") as "bm25" | "embeddings",
  topK: Number(process.env.YOUTUBE_WIKI_TOP_K ?? "8"),
  chunkWords: Number(process.env.YOUTUBE_WIKI_CHUNK_WORDS ?? "300"),
};
