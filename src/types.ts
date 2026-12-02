export interface VideoRecord {
  id: string;
  url: string;
  title?: string;
  state: "new" | "fetching" | "indexed" | "wiki_ready" | "wiki_generating" | "failed";
  error?: string;
  updatedAt: number;
  chunks?: Chunk[];
  embeddings?: number[][];
  toc?: WikiTocItem[];
  pages?: WikiPage[];
}

export interface Chunk {
  text: string;
  start: number;
  end: number;
}

export interface WikiTocItem {
  title: string;
  purpose: string;
  parent: string | null;
}

export interface WikiPage {
  title: string;
  parent: string | null;
  content: string;
}

export interface StoreData {
  videos: Record<string, VideoRecord>;
}

export interface Evidence {
  text: string;
  start: number;
  end: number;
  url: string;
  score: number;
}
