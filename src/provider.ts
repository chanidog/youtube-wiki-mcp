import { config } from "./config.js";

export interface ChatMessage {
  role: "system" | "user" | "assistant";
  content: string;
}

export interface ChatResult {
  content: string;
  usage: Record<string, unknown>;
}

let chain: Promise<void> = Promise.resolve();

async function serialize<T>(fn: () => Promise<T>): Promise<T> {
  const prev = chain;
  let release!: () => void;
  const next = new Promise<void>((resolve) => {
    release = resolve;
  });
  chain = next;
  await prev;
  try {
    return await fn();
  } finally {
    release();
  }
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function retryAfterMs(res: Response): number {
  const header = res.headers.get("retry-after");
  if (!header) return 30000;
  const seconds = Number(header);
  return Number.isFinite(seconds) ? Math.min(seconds, 120) * 1000 : 30000;
}

export async function chat(messages: ChatMessage[]): Promise<ChatResult> {
  const body = JSON.stringify({ model: config.llmModel, messages });
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (config.llmKey) headers.Authorization = `Bearer ${config.llmKey}`;

  return serialize(async () => {
    let lastError: Error | undefined;
    for (let attempt = 0; attempt < 3; attempt++) {
      let res: Response;
      try {
        res = await fetch(config.chatUrl, {
          method: "POST",
          headers,
          body,
          signal: AbortSignal.timeout(120000),
        });
      } catch (err) {
        lastError = err instanceof Error ? err : new Error(String(err));
        if (attempt < 2) {
          await sleep(2000 * (attempt + 1));
          continue;
        }
        throw lastError;
      }
      if (res.status === 402 || res.status === 429 || res.status >= 500) {
        const wait = retryAfterMs(res);
        lastError = new Error(`model endpoint returned HTTP ${res.status}`);
        if (attempt < 2) {
          await sleep(wait);
          continue;
        }
        throw lastError;
      }
      if (!res.ok) {
        const text = await res.text();
        throw new Error(`model endpoint returned HTTP ${res.status}: ${text.slice(0, 300)}`);
      }
      const data = (await res.json()) as {
        choices?: Array<{ message?: { content?: string } }>;
        usage?: Record<string, unknown>;
      };
      const content = data.choices?.[0]?.message?.content ?? "";
      if (!content) throw new Error("model returned an empty response");
      return { content, usage: data.usage ?? {} };
    }
    throw lastError ?? new Error("model request failed");
  });
}

export async function embed(texts: string[]): Promise<number[][]> {
  if (!config.embeddingsUrl) {
    throw new Error("embeddings requested but YOUTUBE_WIKI_EMBEDDINGS_URL is not set");
  }
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (config.llmKey) headers.Authorization = `Bearer ${config.llmKey}`;
  const res = await fetch(config.embeddingsUrl, {
    method: "POST",
    headers,
    body: JSON.stringify({ model: config.llmModel, input: texts }),
    signal: AbortSignal.timeout(120000),
  });
  if (!res.ok) {
    throw new Error(`embeddings endpoint returned HTTP ${res.status}`);
  }
  const data = (await res.json()) as { data?: Array<{ embedding: number[] }> };
  return (data.data ?? []).map((d) => d.embedding);
}
