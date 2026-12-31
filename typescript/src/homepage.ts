import type { AppConfig } from "./core.js";
import { HOMEPAGE_TEMPLATE } from "./homepage.data.js";

export function escapeHtml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function normalizeLang(value: string | null | undefined): "zh" | "en" | null {
  if (!value) return null;
  const lowered = value.trim().toLowerCase();
  if (lowered.startsWith("zh")) return "zh";
  if (lowered.startsWith("en")) return "en";
  return null;
}

export function selectLang(langParam: string | null, acceptLanguage: string | null): "zh" | "en" {
  const explicit = normalizeLang(langParam);
  if (explicit !== null) return explicit;
  if (acceptLanguage) {
    for (const part of acceptLanguage.split(",")) {
      const token = part.split(";", 1)[0].trim();
      const matched = normalizeLang(token);
      if (matched !== null) return matched;
    }
  }
  return "en";
}

function providerBaseUrl(modelsUrl: string): string {
  return modelsUrl.endsWith("/models") ? modelsUrl.slice(0, -"/models".length) : modelsUrl;
}

function providerEnvKey(pid: string): string {
  const normalized = pid
    .replace(/[^A-Za-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "")
    .toUpperCase();
  return `${normalized}_API_KEY`;
}

export function renderHomepage(config: AppConfig, baseUrl: string, lang: string): string {
  const activeLang = lang === "zh" ? "zh" : "en";
  const esc = (value: string): string => escapeHtml(String(value));

  const providerIds = Object.keys(config.providers).sort();
  const defaultProvider = config.server.default_provider ?? "";
  let exampleProvider = "deepseek";
  if (defaultProvider) {
    exampleProvider = config.aliasMap[defaultProvider.toLowerCase()] ?? defaultProvider;
  } else if (config.providers.deepseek) {
    exampleProvider = "deepseek";
  } else if (providerIds.length > 0) {
    exampleProvider = providerIds[0];
  }

  const endpoint = defaultProvider
    ? `${baseUrl}/v1/models`
    : `${baseUrl}/<provider>/v1/models`;

  const items: string[] = [];
  const options: string[] = [];
  const providerMeta = new Map<string, { baseUrl: string; envKey: string }>();
  for (const pid of providerIds) {
    const provider = config.providers[pid];
    const providerBase = providerBaseUrl(provider.models_url);
    const envKey = providerEnvKey(pid);
    providerMeta.set(pid, { baseUrl: providerBase, envKey });
    let aliasSpan = "";
    let optionLabel = esc(pid);
    if (provider.aliases.length > 0) {
      const aliases = provider.aliases.map((alias) => esc(alias)).join(", ");
      aliasSpan = ` <span class="alias">${aliases}</span>`;
      optionLabel = `${optionLabel} (${aliases})`;
    }
    const selected = pid === exampleProvider ? " selected" : "";
    options.push(
      `<option value="${esc(pid)}" data-base-url="${esc(providerBase)}" ` +
        `data-env-key="${esc(envKey)}"${selected}>${optionLabel}</option>`,
    );
    const route = `${esc(baseUrl)}/${esc(pid)}/v1/models`;
    items.push(`<li><code>${esc(pid)}</code>${aliasSpan} <span class="route">${route}</span></li>`);
  }

  const exampleMeta = providerMeta.get(exampleProvider);
  const exampleBaseUrl = exampleMeta?.baseUrl ?? "";
  const exampleEnvKey = exampleMeta?.envKey ?? providerEnvKey(exampleProvider);

  const replacements: Record<string, string> = {
    "{{LANG}}": activeLang,
    "{{BASE_URL}}": esc(baseUrl),
    "{{DEFAULT_PROVIDER}}": defaultProvider ? esc(defaultProvider) : "—",
    "{{DEFAULT_ENDPOINT}}": esc(endpoint),
    "{{EXAMPLE_PROVIDER}}": esc(exampleProvider),
    "{{EXAMPLE_BASE_URL}}": esc(exampleBaseUrl),
    "{{EXAMPLE_ENV_KEY}}": esc(exampleEnvKey),
    "{{PROVIDERS_COUNT}}": String(Object.keys(config.aliasMap).length),
    "{{PROVIDER_LIST}}": items.join("\n"),
    "{{PROVIDER_OPTIONS}}": options.join("\n"),
  };

  // Single pass so placeholder-looking text inside dynamic values is never re-expanded.
  return HOMEPAGE_TEMPLATE.replace(/\{\{[A-Z_]+\}\}/g, (match) =>
    Object.prototype.hasOwnProperty.call(replacements, match) ? replacements[match] : match,
  );
}
