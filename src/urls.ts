const ID_RE = /^[A-Za-z0-9_-]{11}$/;

export function normalizeVideoId(input: string): string {
  const raw = (input ?? "").trim();
  if (ID_RE.test(raw)) return raw;
  let url: URL;
  try {
    url = new URL(raw);
  } catch {
    throw new Error(`Invalid YouTube URL or video ID: ${JSON.stringify(input)}`);
  }
  const host = url.hostname.toLowerCase();
  if (!host.includes("youtube.com") && !host.includes("youtu.be")) {
    throw new Error(`Invalid YouTube URL or video ID: ${JSON.stringify(input)}`);
  }
  if (url.pathname.startsWith("/watch")) {
    const v = url.searchParams.get("v");
    if (v && ID_RE.test(v)) return v;
  }
  const m = url.pathname.match(/\/(shorts|embed|v|live)\/([A-Za-z0-9_-]{11})/);
  if (m) return m[2];
  if (host.includes("youtu.be")) {
    const m2 = url.pathname.match(/^\/([A-Za-z0-9_-]{11})/);
    if (m2) return m2[1];
  }
  throw new Error(`Invalid YouTube URL or video ID: ${JSON.stringify(input)}`);
}
