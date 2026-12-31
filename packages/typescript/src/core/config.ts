import { BUILTIN_SPEC } from "../generated/providers.data.js";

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

export const DEFAULT_BASE_INSTRUCTIONS =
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

export function allRouteNames(config: AppConfig): string[] {
  return Object.keys(config.aliasMap).sort();
}

export function routeUrls(config: AppConfig): Record<string, string> {
  const out: Record<string, string> = {};
  for (const name of allRouteNames(config)) {
    out[name] = config.providers[config.aliasMap[name]].models_url;
  }
  return out;
}
