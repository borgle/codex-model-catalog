import { buildLlmsTxt, buildRobotsTxt, buildSitemapXml, renderHomepage, selectLang } from "./homepage.js";
import { BUILTIN_SPEC } from "./providers.data.js";

export const EFFORT_DESC: Readonly<Record<string, string>> = {
  none: "Off",
  minimal: "Minimal",
  low: "Fast",
  medium: "Balanced",
  high: "Deep",
  xhigh: "Extra high",
  max: "Maximum",
  ultra: "Ultra",
};

const ALLOWED_EFFORTS = new Set(Object.keys(EFFORT_DESC));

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

export interface TruncationPolicy {
  mode: string;
  limit: number;
}

export interface CatalogDefaults {
  timeout: number;
  cache_ttl: number;
  default_efforts: string[];
  preferred_default_effort: string;
  shell_type: string;
  apply_patch_tool_type: string;
  truncation_policy: TruncationPolicy;
  base_instructions_template: string;
}

export interface ProviderConfig {
  id: string;
  models_url: string;
  aliases: string[];
  timeout?: number;
  cache_ttl?: number;
  default_headers: Record<string, string>;
  auth_headers: string[];
  include: string[];
  exclude: string[];
  default_efforts?: string[];
  preferred_default_effort?: string;
  shell_type?: string;
  apply_patch_tool_type?: string;
  truncation_policy?: TruncationPolicy;
  base_instructions_template?: string;
  model_overrides: Record<string, Record<string, unknown>>;
}

export interface ServerConfig {
  host: string;
  port: number;
  default_provider?: string;
  cache_ttl: number;
  cache_max_entries: number;
  cors_origin?: string;
  debug: boolean;
}

export interface AppConfig {
  server: ServerConfig;
  defaults: CatalogDefaults;
  auth_headers: string[];
  providers: Record<string, ProviderConfig>;
  aliasMap: Record<string, string>;
}

export interface RawConfigDoc {
  server?: Partial<ServerConfig>;
  auth_headers?: string[];
  defaults?: Partial<CatalogDefaults>;
  providers?: Record<string, string | Record<string, unknown>>;
}

const DEFAULT_BASE_INSTRUCTIONS =
  "You are a coding agent running in Codex using {name}. Follow the user's instructions carefully.";

const DEFAULT_AUTH_HEADERS = [
  "authorization",
  "x-api-key",
  "api-key",
  "x-goog-api-key",
  "x-opencode-org-id",
  "x-org-id",
];

function rebuildAliases(config: AppConfig): void {
  const map: Record<string, string> = {};
  for (const [id, prov] of Object.entries(config.providers)) {
    map[id.toLowerCase()] = id;
    for (const alias of prov.aliases) {
      map[alias.toLowerCase()] = id;
    }
  }
  config.aliasMap = map;
}

function normalizeModelsUrl(entry: string | Record<string, unknown>): string {
  if (typeof entry === "string") {
    return entry.trim();
  }
  const modelsUrl = entry.models_url;
  if (typeof modelsUrl === "string" && modelsUrl.trim()) {
    return modelsUrl.trim();
  }
  const baseUrl = entry.base_url;
  if (typeof baseUrl === "string" && baseUrl.trim()) {
    return `${baseUrl.trim().replace(/\/+$/, "")}/models`;
  }
  throw new Error("Provider config must define either 'models_url' or 'base_url'");
}

function mergeProvider(
  id: string,
  existing: ProviderConfig | undefined,
  entry: string | Record<string, unknown>,
): ProviderConfig {
  if (typeof entry === "string") {
    const url = normalizeModelsUrl(entry);
    if (existing) {
      return { ...existing, models_url: url };
    }
    return {
      id,
      models_url: url,
      aliases: [],
      default_headers: {},
      auth_headers: [],
      include: [],
      exclude: [],
      model_overrides: {},
    };
  }

  const hasUrl = "models_url" in entry || "base_url" in entry || !existing;
  const models_url = hasUrl ? normalizeModelsUrl(entry) : existing.models_url;
  const cfg: ProviderConfig = existing
    ? { ...existing, models_url }
    : {
        id,
        models_url,
        aliases: [],
        default_headers: {},
        auth_headers: [],
        include: [],
        exclude: [],
        model_overrides: {},
      };

  if (Array.isArray(entry.aliases)) {
    cfg.aliases = entry.aliases.map((a) => String(a).toLowerCase());
  }
  if (typeof entry.timeout === "number") cfg.timeout = entry.timeout;
  if (typeof entry.cache_ttl === "number") cfg.cache_ttl = entry.cache_ttl;
  if (entry.default_headers && typeof entry.default_headers === "object") {
    cfg.default_headers = Object.fromEntries(
      Object.entries(entry.default_headers as Record<string, unknown>).map(([k, v]) => [k, String(v)]),
    );
  }
  if (Array.isArray(entry.auth_headers)) {
    cfg.auth_headers = entry.auth_headers.map((h) => String(h).toLowerCase());
  }
  if (Array.isArray(entry.include)) {
    cfg.include = entry.include.map(String);
  }
  if (Array.isArray(entry.exclude)) {
    cfg.exclude = entry.exclude.map(String);
  }
  if (Array.isArray(entry.default_efforts)) {
    cfg.default_efforts = entry.default_efforts.map(String);
  }
  if (typeof entry.preferred_default_effort === "string") {
    cfg.preferred_default_effort = entry.preferred_default_effort;
  }
  if (typeof entry.shell_type === "string") cfg.shell_type = entry.shell_type;
  if (typeof entry.apply_patch_tool_type === "string") {
    cfg.apply_patch_tool_type = entry.apply_patch_tool_type;
  }
  if (entry.truncation_policy && typeof entry.truncation_policy === "object") {
    cfg.truncation_policy = entry.truncation_policy as TruncationPolicy;
  }
  if (typeof entry.base_instructions_template === "string") {
    cfg.base_instructions_template = entry.base_instructions_template;
  }
  if (entry.model_overrides && typeof entry.model_overrides === "object") {
    const merged: Record<string, Record<string, unknown>> = { ...cfg.model_overrides };
    for (const [modelId, ov] of Object.entries(entry.model_overrides as Record<string, unknown>)) {
      if (ov && typeof ov === "object" && !Array.isArray(ov)) {
        merged[modelId] = { ...(merged[modelId] ?? {}), ...(ov as Record<string, unknown>) };
      }
    }
    cfg.model_overrides = merged;
  }
  return cfg;
}

function applyDoc(config: AppConfig, doc: RawConfigDoc): void {
  if (doc.server && typeof doc.server === "object") {
    if (typeof doc.server.host === "string" && doc.server.host.trim()) {
      config.server.host = doc.server.host.trim();
    }
    if (typeof doc.server.port === "number") config.server.port = doc.server.port;
    if ("default_provider" in doc.server) {
      config.server.default_provider = doc.server.default_provider
        ? String(doc.server.default_provider).trim().toLowerCase()
        : undefined;
    }
    if (typeof doc.server.cache_ttl === "number") config.server.cache_ttl = doc.server.cache_ttl;
    if (typeof doc.server.cache_max_entries === "number") {
      config.server.cache_max_entries = doc.server.cache_max_entries;
    }
    if ("cors_origin" in doc.server) {
      config.server.cors_origin = doc.server.cors_origin ? String(doc.server.cors_origin).trim() : undefined;
    }
    if (typeof doc.server.debug === "boolean") config.server.debug = doc.server.debug;
  }

  if (Array.isArray(doc.auth_headers)) {
    config.auth_headers = doc.auth_headers.map((h) => String(h).toLowerCase());
  }

  if (doc.defaults && typeof doc.defaults === "object") {
    const d = doc.defaults;
    if (typeof d.timeout === "number") config.defaults.timeout = d.timeout;
    if (typeof d.cache_ttl === "number") config.defaults.cache_ttl = d.cache_ttl;
    if (Array.isArray(d.default_efforts)) config.defaults.default_efforts = d.default_efforts.map(String);
    if (typeof d.preferred_default_effort === "string") {
      config.defaults.preferred_default_effort = d.preferred_default_effort;
    }
    if (typeof d.shell_type === "string") config.defaults.shell_type = d.shell_type;
    if (typeof d.apply_patch_tool_type === "string") {
      config.defaults.apply_patch_tool_type = d.apply_patch_tool_type;
    }
    if (d.truncation_policy) {
      config.defaults.truncation_policy = { ...d.truncation_policy };
    }
    if (typeof d.base_instructions_template === "string") {
      config.defaults.base_instructions_template = d.base_instructions_template;
    }
  }

  if (doc.providers && typeof doc.providers === "object") {
    for (const [rawPid, entry] of Object.entries(doc.providers)) {
      const pid = rawPid.trim().toLowerCase();
      if (!pid) continue;
      config.providers[pid] = mergeProvider(pid, config.providers[pid], entry);
    }
  }
  rebuildAliases(config);
}

function parseBool(value: string | undefined): boolean | undefined {
  if (value === undefined) return undefined;
  const v = value.trim().toLowerCase();
  if (["1", "true", "yes", "on"].includes(v)) return true;
  if (["0", "false", "no", "off"].includes(v)) return false;
  return undefined;
}

export function createConfig(options?: {
  userDoc?: RawConfigDoc;
  env?: Record<string, string | undefined>;
}): AppConfig {
  const config: AppConfig = {
    server: {
      host: "127.0.0.1",
      port: 8787,
      cache_ttl: 300,
      cache_max_entries: 256,
      debug: false,
    },
    defaults: {
      timeout: 60,
      cache_ttl: 300,
      default_efforts: ["low", "high"],
      preferred_default_effort: "high",
      shell_type: "shell_command",
      apply_patch_tool_type: "freeform",
      truncation_policy: { mode: "bytes", limit: 10000 },
      base_instructions_template: DEFAULT_BASE_INSTRUCTIONS,
    },
    auth_headers: [...DEFAULT_AUTH_HEADERS],
    providers: {},
    aliasMap: {},
  };

  applyDoc(config, BUILTIN_SPEC as unknown as RawConfigDoc);

  if (options?.userDoc) {
    applyDoc(config, options.userDoc);
  }

  const env = options?.env ?? {};
  if (env.LISTEN_HOST?.trim()) config.server.host = env.LISTEN_HOST.trim();
  if (env.LISTEN_PORT?.trim()) config.server.port = Number.parseInt(env.LISTEN_PORT, 10);
  if (env.MODELS_CACHE_TTL !== undefined && env.MODELS_CACHE_TTL.trim() !== "") {
    config.server.cache_ttl = Number.parseInt(env.MODELS_CACHE_TTL, 10);
  }
  if (env.CACHE_MAX_ENTRIES !== undefined && env.CACHE_MAX_ENTRIES.trim() !== "") {
    config.server.cache_max_entries = Number.parseInt(env.CACHE_MAX_ENTRIES, 10);
  }
  if (env.DEFAULT_PROVIDER?.trim()) {
    config.server.default_provider = env.DEFAULT_PROVIDER.trim().toLowerCase();
  }
  if (env.CORS_ORIGIN?.trim()) config.server.cors_origin = env.CORS_ORIGIN.trim();
  const dbg = parseBool(env.DEBUG);
  if (dbg !== undefined) config.server.debug = dbg;

  for (const [key, value] of Object.entries(env)) {
    if (!key.startsWith("PROVIDER_") || !key.endsWith("_MODELS_URL")) continue;
    if (typeof value !== "string") continue;
    const val = value.trim();
    if (!val) continue;
    const pid = key
      .slice("PROVIDER_".length, key.length - "_MODELS_URL".length)
      .toLowerCase()
      .replaceAll("_", "-");
    config.providers[pid] = mergeProvider(pid, config.providers[pid], val);
  }
  rebuildAliases(config);
  return config;
}

export function resolveProvider(config: AppConfig, name: string): ProviderConfig | undefined {
  const canonical = config.aliasMap[name.toLowerCase()];
  return canonical ? config.providers[canonical] : undefined;
}

export function resolveRoute(path: string, config: AppConfig): ProviderConfig | undefined {
  const clean = (path.split("?", 1)[0] || "/").replace(/\/+$/, "") || "/";
  const parts = clean.split("/").filter(Boolean);
  if (config.server.default_provider && parts.join("/") === "v1/models") {
    return resolveProvider(config, config.server.default_provider);
  }
  if (config.server.default_provider && parts.join("/") === "models") {
    return resolveProvider(config, config.server.default_provider);
  }
  if (parts.length < 2) return undefined;
  const providerName = parts[0].toLowerCase();
  const rest = parts.slice(1).join("/");
  if (rest === "v1/models" || rest === "models") {
    return resolveProvider(config, providerName);
  }
  return undefined;
}

function allRouteNames(config: AppConfig): string[] {
  return Object.keys(config.aliasMap).sort();
}

function routeUrls(config: AppConfig): Record<string, string> {
  const out: Record<string, string> = {};
  for (const name of allRouteNames(config)) {
    out[name] = config.providers[config.aliasMap[name]].models_url;
  }
  return out;
}

function extractEfforts(item: Record<string, unknown>, defaultEfforts: string[]): string[] {
  const caps = item.capabilities;
  const reasoning =
    caps && typeof caps === "object" ? (caps as Record<string, unknown>).reasoning : undefined;
  if (reasoning && typeof reasoning === "object" && (reasoning as Record<string, unknown>).supported) {
    const raw = (reasoning as Record<string, unknown>).effort;
    if (Array.isArray(raw)) {
      const efforts = raw.map(String).filter((e) => ALLOWED_EFFORTS.has(e));
      if (efforts.length > 0) return efforts;
    }
  }
  const fallback = defaultEfforts.filter((e) => ALLOWED_EFFORTS.has(e));
  return fallback.length > 0 ? fallback : ["low", "high"];
}

function inputModalitiesOf(item: Record<string, unknown>): string[] {
  const modalities = item.modalities;
  const inputs =
    modalities && typeof modalities === "object"
      ? (modalities as Record<string, unknown>).input
      : undefined;
  if (Array.isArray(inputs) && inputs.some((x) => String(x).startsWith("image"))) {
    return ["text", "image"];
  }
  return ["text"];
}

function matchesFilters(slug: string, includes: RegExp[], excludes: RegExp[]): boolean {
  if (includes.length > 0 && !includes.some((r) => r.test(slug))) return false;
  if (excludes.length > 0 && excludes.some((r) => r.test(slug))) return false;
  return true;
}

export function toCodexCatalog(
  payload: unknown,
  provider?: Partial<ProviderConfig>,
  defaults?: CatalogDefaults,
): { models: Record<string, unknown>[] } {
  const baseDefaults: CatalogDefaults = defaults ?? {
    timeout: 60,
    cache_ttl: 300,
    default_efforts: ["low", "high"],
    preferred_default_effort: "high",
    shell_type: "shell_command",
    apply_patch_tool_type: "freeform",
    truncation_policy: { mode: "bytes", limit: 10000 },
    base_instructions_template: DEFAULT_BASE_INSTRUCTIONS,
  };

  let data: unknown[] = [];
  if (Array.isArray(payload)) {
    data = payload;
  } else if (payload && typeof payload === "object" && Array.isArray((payload as Record<string, unknown>).data)) {
    data = (payload as Record<string, unknown>).data as unknown[];
  }

  const defaultEfforts =
    provider?.default_efforts && provider.default_efforts.length > 0
      ? provider.default_efforts
      : baseDefaults.default_efforts;
  const preferredEffort = provider?.preferred_default_effort ?? baseDefaults.preferred_default_effort;
  const shellType = provider?.shell_type ?? baseDefaults.shell_type;
  const applyPatchToolType = provider?.apply_patch_tool_type ?? baseDefaults.apply_patch_tool_type;
  const truncationPolicy = provider?.truncation_policy ?? baseDefaults.truncation_policy;
  const instructionsTemplate =
    provider?.base_instructions_template ?? baseDefaults.base_instructions_template;
  const modelOverrides = provider?.model_overrides ?? {};
  const includes = (provider?.include ?? []).map((p) => new RegExp(p));
  const excludes = (provider?.exclude ?? []).map((p) => new RegExp(p));

  const models: Record<string, unknown>[] = [];
  for (const rawItem of data) {
    if (!rawItem || typeof rawItem !== "object" || Array.isArray(rawItem)) continue;
    const item = rawItem as Record<string, unknown>;
    const slug = item.id || item.model;
    if (!slug || typeof slug !== "string") continue;
    if (!matchesFilters(slug, includes, excludes)) continue;

    const efforts = extractEfforts(item, defaultEfforts);
    const defaultLevel = efforts.includes(preferredEffort)
      ? preferredEffort
      : efforts[efforts.length - 1];
    const name = typeof item.name === "string" && item.name ? item.name : slug;
    const description =
      typeof item.description === "string" && item.description ? item.description : name;

    const limit = item.limit;
    let ctx: unknown =
      limit && typeof limit === "object" ? (limit as Record<string, unknown>).context : undefined;
    if (ctx === undefined || ctx === null) {
      ctx = item.context_window ?? item.context_length;
    }

    const caps = item.capabilities;
    const reasoning =
      caps && typeof caps === "object" ? (caps as Record<string, unknown>).reasoning : undefined;
    const supportsReasoning = Boolean(
      reasoning && typeof reasoning === "object" && (reasoning as Record<string, unknown>).supported,
    );

    const entry: Record<string, unknown> = {
      slug,
      display_name: name,
      description,
      default_reasoning_level: defaultLevel,
      supported_reasoning_levels: efforts.map((e) => ({
        effort: e,
        description: EFFORT_DESC[e] ?? e,
      })),
      visibility: "list",
      supported_in_api: true,
      priority: models.length,
      shell_type: shellType,
      base_instructions: instructionsTemplate
        .replaceAll("{name}", name)
        .replaceAll("{slug}", slug),
      supports_reasoning_summaries: supportsReasoning,
      default_reasoning_summary: "none",
      support_verbosity: false,
      prefer_websockets: false,
      apply_patch_tool_type: applyPatchToolType,
      experimental_supported_tools: [],
      input_modalities: inputModalitiesOf(item),
      truncation_policy: { ...truncationPolicy },
    };

    if (typeof ctx === "number" && Number.isFinite(ctx) && ctx > 0) {
      const intCtx = Math.trunc(ctx);
      entry.context_window = intCtx;
      entry.max_context_window = intCtx;
    }

    const override = modelOverrides[slug];
    if (override && typeof override === "object") {
      Object.assign(entry, override);
    }

    models.push(entry);
  }

  return { models };
}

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

function filterResponseHeaders(src: Headers): Headers {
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

interface CacheEntry {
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

function applyCors(headers: Headers, origin?: string): void {
  if (!origin) return;
  headers.set("Access-Control-Allow-Origin", origin);
  headers.set("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS");
  headers.set(
    "Access-Control-Allow-Headers",
    "Authorization, Content-Type, X-API-Key, API-Key, X-Org-Id, X-OpenCode-Org-Id",
  );
}

function jsonResponse(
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

export async function handleRequest(
  request: Request,
  config: AppConfig,
  cache: ModelsCache,
  fetchImpl: typeof fetch = fetch,
): Promise<Response> {
  const url = new URL(request.url);
  const method = request.method.toUpperCase();
  const corsOrigin = config.server.cors_origin;

  if (method === "OPTIONS") {
    const headers = new Headers();
    applyCors(headers, corsOrigin);
    return new Response(null, { status: 204, headers });
  }
  if (method !== "GET" && method !== "HEAD") {
    return jsonResponse(405, { error: "method not allowed; GET/HEAD only" }, { corsOrigin });
  }
  const isHead = method === "HEAD";

  try {
    const path = url.pathname;
    if (path === "/") {
      const lang = selectLang(url.searchParams.get("lang"), request.headers.get("accept-language"));
      const body = renderHomepage(config, url.origin, lang);
      const headers = new Headers({
        "Content-Type": "text/html; charset=utf-8",
        "Content-Length": String(new TextEncoder().encode(body).byteLength),
        "Vary": "Accept-Language",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
        "Content-Security-Policy":
          "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:",
      });
      return new Response(isHead ? null : body, { status: 200, headers });
    }
    if (path === "/robots.txt" || path === "/sitemap.xml" || path === "/llms.txt") {
      const body =
        path === "/robots.txt"
          ? buildRobotsTxt(url.origin)
          : path === "/sitemap.xml"
            ? buildSitemapXml(url.origin)
            : buildLlmsTxt(url.origin);
      const contentType =
        path === "/sitemap.xml" ? "application/xml; charset=utf-8" : "text/plain; charset=utf-8";
      return new Response(isHead ? null : body, {
        status: 200,
        headers: { "Content-Type": contentType, "X-Content-Type-Options": "nosniff" },
      });
    }
    if (["/health", "/livez", "/readyz"].includes(path)) {
      return jsonResponse(
        200,
        {
          ok: true,
          providers: allRouteNames(config),
          default_provider: config.server.default_provider ?? null,
        },
        { isHead, corsOrigin },
      );
    }

    if (path === "/providers" || path === "/v1/providers") {
      return jsonResponse(200, { providers: routeUrls(config) }, { isHead, corsOrigin });
    }

    const provider = resolveRoute(path, config);
    if (!provider) {
      return jsonResponse(
        404,
        {
          error: "not found",
          hint: "use /{provider}/v1/models",
          providers: allRouteNames(config),
        },
        { isHead, corsOrigin },
      );
    }

    const reqHeaders = filterRequestHeaders(request.headers, provider.default_headers);
    const authNames = new Set([
      ...config.auth_headers.map((h) => h.toLowerCase()),
      ...provider.auth_headers.map((h) => h.toLowerCase()),
    ]);
    const cacheKey = `${provider.models_url}|${await authFingerprint(reqHeaders, authNames)}`;
    const ttl = provider.cache_ttl ?? config.server.cache_ttl;
    const timeoutMs = (provider.timeout ?? config.defaults.timeout) * 1000;

    let status: number;
    let upHeaders: Headers;
    let rawText: string;

    const cached = cache.get(cacheKey, ttl);
    if (cached) {
      status = cached.status;
      upHeaders = new Headers(cached.headers);
      rawText = cached.body;
    } else {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);
      try {
        const res = await fetchImpl(provider.models_url, {
          method: "GET",
          headers: reqHeaders,
          signal: controller.signal,
        });
        status = res.status;
        upHeaders = res.headers;
        rawText = await res.text();
      } finally {
        clearTimeout(timer);
      }
      if (status === 200) {
        cache.set(cacheKey, status, upHeaders, rawText, ttl);
      }
    }

    if (status !== 200) {
      if (!rawText.trim()) {
        return jsonResponse(
          status,
          {
            error: `upstream returned HTTP ${status} with empty body`,
            provider: provider.id,
            upstream: provider.models_url,
          },
          { isHead, corsOrigin },
        );
      }
      const headers = filterResponseHeaders(upHeaders);
      applyCors(headers, corsOrigin);
      return new Response(isHead ? null : rawText, { status, headers });
    }

    const cleanText = rawText.replace(/^\uFEFF/, "");
    const payload = JSON.parse(cleanText) as unknown;
    if (!payload || typeof payload !== "object") {
      throw new Error("upstream body is not JSON object/list");
    }
    const catalog = toCodexCatalog(payload, provider, config.defaults);
    return jsonResponse(200, catalog, { isHead, extraHeaders: upHeaders, corsOrigin });
  } catch (err) {
    const message = err instanceof Error ? `${err.name}: ${err.message}` : String(err);
    const body: Record<string, unknown> = { error: message, path: url.pathname };
    if (config.server.debug && err instanceof Error && err.stack) {
      body.traceback = err.stack;
    }
    return jsonResponse(500, body, { isHead, corsOrigin });
  }
}
