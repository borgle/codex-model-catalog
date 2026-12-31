import { DEFAULT_BASE_INSTRUCTIONS, type CatalogDefaults, type ProviderConfig } from "./config.js";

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
