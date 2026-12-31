import type { AppConfig } from "./core/config.js";
import { HOMEPAGE_SITE_DATA, HOMEPAGE_TEMPLATE } from "./generated/homepage.data.js";

interface SiteData {
  meta: Record<"zh" | "en", { title: string; description: string }>;
  faq: Record<"zh" | "en", { q: string; a: string }[]>;
  llms_intro: string;
}

const SITE_DATA = HOMEPAGE_SITE_DATA as unknown as SiteData;

function formatInline(text: string): string {
  return escapeHtml(text).replace(/`([^`]+)`/g, "<code>$1</code>");
}

function faqHtml(items: { q: string; a: string }[]): string {
  return items
    .map(
      (item) =>
        `<div class="faq-item"><h3>${formatInline(item.q)}</h3><p>${formatInline(item.a)}</p></div>`,
    )
    .join("\n");
}

function plainFaqAnswer(text: string): string {
  return text.replaceAll("`", "");
}

export function buildRobotsTxt(baseUrl: string): string {
  return (
    "User-agent: *\n" +
    "Allow: /\n" +
    "Disallow: /health\n" +
    "Disallow: /livez\n" +
    "Disallow: /readyz\n" +
    "Disallow: /providers\n" +
    "Disallow: /v1/\n" +
    "Disallow: /*/v1/models\n" +
    "Disallow: /*/models\n" +
    `Sitemap: ${baseUrl}/sitemap.xml\n`
  );
}

export function buildSitemapXml(baseUrl: string): string {
  const base = escapeHtml(baseUrl);
  const en = `${base}/?lang=en`;
  const zh = `${base}/?lang=zh`;
  const fallback = `${base}/`;
  const alternates =
    `    <xhtml:link rel="alternate" hreflang="en" href="${en}"/>\n` +
    `    <xhtml:link rel="alternate" hreflang="zh-CN" href="${zh}"/>\n` +
    `    <xhtml:link rel="alternate" hreflang="x-default" href="${fallback}"/>\n`;
  return (
    '<?xml version="1.0" encoding="UTF-8"?>\n' +
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" ' +
    'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' +
    `  <url>\n    <loc>${en}</loc>\n${alternates}  </url>\n` +
    `  <url>\n    <loc>${zh}</loc>\n${alternates}  </url>\n` +
    "</urlset>\n"
  );
}

export function buildLlmsTxt(baseUrl: string): string {
  const intro = SITE_DATA.llms_intro.replaceAll("{{BASE_URL}}", baseUrl).trimEnd();
  const faqLines = SITE_DATA.faq.en
    .map((item) => `- ${item.q} ${plainFaqAnswer(item.a)}`)
    .join("\n");
  return `${intro}\n\n## FAQ\n\n${faqLines}\n`;
}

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

  const meta = SITE_DATA.meta[activeLang];
  const schemaLang = activeLang === "zh" ? "zh-CN" : "en";
  const canonical = `${baseUrl}/?lang=${activeLang}`;
  const jsonLd = JSON.stringify({
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "SoftwareApplication",
        name: "codexcat",
        alternateName: "codex-model-catalog",
        description: meta.description,
        url: `${baseUrl}/`,
        inLanguage: schemaLang,
        applicationCategory: "DeveloperApplication",
        operatingSystem: "Any",
        isAccessibleForFree: true,
        offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
        license: "https://opensource.org/licenses/MIT",
        codeRepository: "https://github.com/borgle/codex-model-catalog",
        sameAs: [
          "https://github.com/borgle/codex-model-catalog",
          "https://pypi.org/project/codex-model-catalog/",
          "https://www.npmjs.com/package/codex-model-catalog",
        ],
      },
      {
        "@type": "FAQPage",
        inLanguage: schemaLang,
        mainEntity: SITE_DATA.faq[activeLang].map((item) => ({
          "@type": "Question",
          name: item.q,
          acceptedAnswer: { "@type": "Answer", text: plainFaqAnswer(item.a) },
        })),
      },
    ],
  }).replace(/</g, "\\u003c");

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
    "{{TITLE}}": esc(meta.title),
    "{{DESCRIPTION}}": esc(meta.description),
    "{{CANONICAL_URL}}": esc(canonical),
    "{{URL_EN}}": esc(`${baseUrl}/?lang=en`),
    "{{URL_ZH}}": esc(`${baseUrl}/?lang=zh`),
    "{{URL_DEFAULT}}": esc(`${baseUrl}/`),
    "{{OG_LOCALE}}": activeLang === "zh" ? "zh_CN" : "en_US",
    "{{OG_LOCALE_ALT}}": activeLang === "zh" ? "en_US" : "zh_CN",
    "{{JSONLD}}": jsonLd,
    "{{FAQ_ZH}}": faqHtml(SITE_DATA.faq.zh),
    "{{FAQ_EN}}": faqHtml(SITE_DATA.faq.en),
  };

  // Single pass so placeholder-looking text inside dynamic values is never re-expanded.
  return HOMEPAGE_TEMPLATE.replace(/\{\{[A-Z_]+\}\}/g, (match) =>
    Object.prototype.hasOwnProperty.call(replacements, match) ? replacements[match] : match,
  );
}
