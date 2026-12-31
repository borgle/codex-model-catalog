const HOP_BY_HOP = new Set([
  "connection",
  "keep-alive",
  "proxy-authenticate",
  "proxy-authorization",
  "te",
  "trailers",
  "transfer-encoding",
  "upgrade",
  "host",
  "content-length",
]);

const SKIP_REQUEST_HEADERS = new Set([...HOP_BY_HOP, "accept-encoding"]);

export function filterRequestHeaders(
  src: Headers,
  defaultHeaders: Record<string, string> = {},
): Headers {
  const out = new Headers();
  for (const [k, v] of src.entries()) {
    if (!SKIP_REQUEST_HEADERS.has(k.toLowerCase())) {
      out.set(k, v);
    }
  }
  for (const [k, v] of Object.entries(defaultHeaders)) {
    if (!out.has(k) && !SKIP_REQUEST_HEADERS.has(k.toLowerCase())) {
      out.set(k, v);
    }
  }
  if (!out.has("accept")) {
    out.set("Accept", "application/json");
  }
  return out;
}

export function filterResponseHeaders(src: Headers): Headers {
  const out = new Headers();
  for (const [k, v] of src.entries()) {
    const kl = k.toLowerCase();
    if (!HOP_BY_HOP.has(kl) && kl !== "content-encoding" && kl !== "content-length") {
      out.set(k, v);
    }
  }
  return out;
}

export async function authFingerprint(headers: Headers, authHeaderNames: Set<string>): Promise<string> {
  const pairs: [string, string][] = [];
  for (const [k, v] of headers.entries()) {
    const kl = k.toLowerCase();
    if (authHeaderNames.has(kl)) {
      pairs.push([kl, v]);
    }
  }
  pairs.sort((a, b) => (a[0] === b[0] ? a[1].localeCompare(b[1]) : a[0].localeCompare(b[0])));
  const bytes = new TextEncoder().encode(JSON.stringify(pairs));
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

export interface CacheEntry {
  ts: number;
  status: number;
  headers: [string, string][];
  body: string;
}

export class ModelsCache {
  private readonly maxEntries: number;
  private readonly map = new Map<string, CacheEntry>();

  constructor(maxEntries = 256) {
    this.maxEntries = Math.max(0, maxEntries);
  }

  get(key: string, ttlSeconds: number): CacheEntry | undefined {
    if (ttlSeconds <= 0 || this.maxEntries <= 0) return undefined;
    const entry = this.map.get(key);
    if (!entry) return undefined;
    if (Date.now() - entry.ts >= ttlSeconds * 1000) {
      this.map.delete(key);
      return undefined;
    }
    this.map.delete(key);
    this.map.set(key, entry);
    return entry;
  }

  set(key: string, status: number, headers: Headers, body: string, ttlSeconds: number): void {
    if (ttlSeconds <= 0 || this.maxEntries <= 0) return;
    const now = Date.now();
    for (const [k, v] of this.map.entries()) {
      if (now - v.ts >= ttlSeconds * 1000) this.map.delete(k);
    }
    this.map.delete(key);
    this.map.set(key, {
      ts: now,
      status,
      headers: Array.from(headers.entries()),
      body,
    });
    while (this.map.size > this.maxEntries) {
      const oldest = this.map.keys().next().value;
      if (oldest !== undefined) this.map.delete(oldest);
    }
  }
}

export function applyCors(headers: Headers, origin?: string): void {
  if (!origin) return;
  headers.set("Access-Control-Allow-Origin", origin);
  headers.set("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS");
  headers.set(
    "Access-Control-Allow-Headers",
    "Authorization, Content-Type, X-API-Key, API-Key, X-Org-Id, X-OpenCode-Org-Id",
  );
}

export function jsonResponse(
  status: number,
  body: unknown,
  options?: { isHead?: boolean; extraHeaders?: Headers; corsOrigin?: string },
): Response {
  const headers = options?.extraHeaders
    ? filterResponseHeaders(options.extraHeaders)
    : new Headers();
  headers.set("Content-Type", "application/json; charset=utf-8");
  applyCors(headers, options?.corsOrigin);
  const text = JSON.stringify(body);
  return new Response(options?.isHead ? null : text, { status, headers });
}
