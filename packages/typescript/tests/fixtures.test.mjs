import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { readdirSync, readFileSync } from "node:fs";
import net from "node:net";
import { dirname, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

import { createConfig, handleRequest, ModelsCache, toCodexCatalog } from "../dist/core.js";
import { renderHomepage, selectLang } from "../dist/homepage.js";
import vercelHandler, { normalizeVercelRequest } from "../dist/adapters/vercel.js";

const here = dirname(fileURLToPath(import.meta.url));
const fixturesDir = resolve(here, "../../../spec/fixtures");

test("shared fixtures conformance", () => {
  const files = readdirSync(fixturesDir).filter((f) => f.endsWith(".json")).sort();
  assert.ok(files.length > 0, "expected at least one fixture");
  for (const file of files) {
    const fixture = JSON.parse(readFileSync(resolve(fixturesDir, file), "utf8"));
    const actual = toCodexCatalog(fixture.input, fixture.provider_config ?? {});
    assert.deepEqual(actual, fixture.expected, `mismatch in fixture ${file}`);
  }
});

test("handleRequest routes, aliases, caching, and errors", async () => {
  let calls = 0;
  const mockFetch = async (_input, init) => {
    calls += 1;
    const headers = new Headers(init?.headers);
    assert.equal(headers.get("authorization"), "Bearer secret-1");
    return new Response(JSON.stringify({ data: [{ id: "ts-model", context_window: 16000 }] }), {
      status: 200,
      headers: { "content-type": "application/json" },
    });
  };

  const cfg = createConfig({
    env: {
      DEFAULT_PROVIDER: "mock",
      MODELS_CACHE_TTL: "60",
      PROVIDER_MOCK_MODELS_URL: "https://upstream.invalid/v1/models",
    },
  });
  const cache = new ModelsCache(16);

  const health = await handleRequest(new Request("http://localhost/health"), cfg, cache, mockFetch);
  assert.equal(health.status, 200);
  assert.equal((await health.json()).ok, true);

  const r1 = await handleRequest(
    new Request("http://localhost/mock/v1/models", {
      headers: { Authorization: "Bearer secret-1" },
    }),
    cfg,
    cache,
    mockFetch,
  );
  assert.equal(r1.status, 200);
  const body1 = await r1.json();
  assert.equal(body1.models[0].slug, "ts-model");
  assert.equal(calls, 1);

  const r2 = await handleRequest(
    new Request("http://localhost/v1/models", {
      headers: { Authorization: "Bearer secret-1" },
    }),
    cfg,
    cache,
    mockFetch,
  );
  assert.equal(r2.status, 200);
  assert.equal(calls, 1);

  const r404 = await handleRequest(new Request("http://localhost/unknown/v1/models"), cfg, cache, mockFetch);
  assert.equal(r404.status, 404);
});

test("vercel edge rewrite normalization and health route", async () => {
  const req = new Request("https://example.vercel.app/api/proxy?__path=/deepseek/v1/models&foo=bar", {
    headers: { Authorization: "Bearer test" },
  });
  const normalized = normalizeVercelRequest(req);
  const parsed = new URL(normalized.url);
  assert.equal(parsed.origin, "https://example.vercel.app");
  assert.equal(parsed.pathname, "/deepseek/v1/models");
  assert.equal(parsed.search, "?foo=bar");
  assert.equal(normalized.headers.get("authorization"), "Bearer test");

  // Protocol-relative paths must not change origin.
  const spoof = normalizeVercelRequest(new Request("https://example.vercel.app/api/proxy?__path=//evil.com/x"));
  assert.equal(new URL(spoof.url).origin, "https://example.vercel.app");
  assert.equal(new URL(spoof.url).pathname, "/evil.com/x");

  const health = await vercelHandler(new Request("https://example.vercel.app/api/proxy?__path=/health"));
  assert.equal(health.status, 200);
  assert.equal((await health.json()).ok, true);
});

test("homepage root route: bilingual, dynamic, escaped, HEAD and Vercel", async () => {
  assert.equal(selectLang("ZH-cn", "en-US"), "zh");
  assert.equal(selectLang(null, "zh-CN,zh;q=0.9"), "zh");
  assert.equal(selectLang(null, "en-US,en;q=0.9,zh;q=0.8"), "en");
  assert.equal(selectLang("fr", "zh-TW"), "zh");
  assert.equal(selectLang(null, "fr-FR"), "en");

  const cfg = createConfig({ env: { DEFAULT_PROVIDER: "deepseek" } });
  cfg.providers.deepseek.aliases = ['<b>&"\''];
  const escaped = renderHomepage(cfg, 'http://x/<script>"', "en");
  assert.ok(!escaped.includes('<script>"'));
  assert.equal(escaped.split("<script>").length - 1, 1);
  assert.ok(escaped.includes("&lt;script&gt;"));
  assert.ok(escaped.includes("&lt;b&gt;&amp;&quot;&#39;"));

  const noReexpand = renderHomepage(cfg, "http://x/{{PROVIDER_LIST}}", "en");
  assert.equal(noReexpand.split("<li><code>").length - 1, 2 * Object.keys(cfg.providers).length);
  assert.ok(noReexpand.includes("http://x/{{PROVIDER_LIST}}"));

  const noDefault = createConfig({ env: {} });
  const zhHtml = renderHomepage(noDefault, "http://127.0.0.1:8787", "zh");
  assert.ok(zhHtml.includes("http://127.0.0.1:8787/&lt;provider&gt;/v1/models"));
  assert.ok(zhHtml.includes("deepseek"));

  const cache = new ModelsCache(8);
  const res = await handleRequest(
    new Request("http://localhost:8787/", { headers: { "accept-language": "zh-CN" } }),
    cfg,
    cache,
  );
  assert.equal(res.status, 200);
  assert.ok(res.headers.get("content-type").startsWith("text/html"));
  assert.equal(res.headers.get("x-content-type-options"), "nosniff");
  assert.equal(res.headers.get("vary"), "Accept-Language");
  assert.ok(res.headers.get("content-security-policy").includes("default-src 'none'"));
  const html = await res.text();
  assert.ok(html.includes("https://github.com/borgle/codex-model-catalog/issues"));
  assert.ok(html.includes('data-lang="zh"'));
  assert.ok(html.includes('data-locale="en"'));
  assert.ok(html.includes("http://localhost:8787"));
  assert.ok(html.includes("kimi"));
  assert.ok(html.includes("codexcat fetch"));
  const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map((m) => m[1]);
  assert.equal(ids.length, new Set(ids).size);

  const resEn = await handleRequest(
    new Request("http://localhost:8787/?lang=en", { headers: { "accept-language": "zh-CN" } }),
    cfg,
    cache,
  );
  assert.ok((await resEn.text()).includes('data-lang="en"'));

  const headRes = await handleRequest(new Request("http://localhost:8787/", { method: "HEAD" }), cfg, cache);
  assert.equal(headRes.status, 200);
  assert.equal(await headRes.text(), "");

  const health = await handleRequest(new Request("http://localhost:8787/health"), cfg, cache);
  assert.equal((await health.json()).ok, true);

  const vercelRoot = await vercelHandler(new Request("https://example.vercel.app/api/proxy?__path=/"));
  assert.equal(vercelRoot.status, 200);
  assert.ok(vercelRoot.headers.get("content-type").startsWith("text/html"));
  assert.ok((await vercelRoot.text()).includes("https://example.vercel.app"));
});

test("homepage provider selector drives online Codex setup and offline is supplementary", () => {
  const cfg = createConfig({ env: {} });
  cfg.providers.deepseek.aliases = ['<b>&"'];
  const html = renderHomepage(cfg, "http://127.0.0.1:8787", "en");
  assert.equal(html.split("<select data-provider-select>").length - 1, 2);
  assert.ok(
    html.includes(
      '<option value="deepseek" data-base-url="https://api.deepseek.com/v1" ' +
        'data-env-key="DEEPSEEK_API_KEY" selected>deepseek (&lt;b&gt;&amp;&quot;)</option>',
    ),
  );
  assert.ok(
    html.includes(
      '<option value="opencode-go" data-base-url="https://opencode.ai/inference/go/v1" ' +
        'data-env-key="OPENCODE_GO_API_KEY">opencode-go</option>',
    ),
  );
  assert.ok(html.includes("<span data-provider-token>deepseek</span>"));
  assert.ok(html.includes("<span data-provider-base-url>https://api.deepseek.com/v1</span>"));
  assert.ok(html.includes("<span data-provider-env-key>DEEPSEEK_API_KEY</span>"));
  const stepBlocks = html.match(/<ol class="steps">[\s\S]*?<\/ol>/g) ?? [];
  assert.equal(stepBlocks.length, 2);
  for (const block of stepBlocks) {
    assert.ok(block.includes("model_catalog_url"));
    assert.ok(!block.includes("model_catalog_json"));
    assert.ok(!block.includes("codexcat fetch"));
  }
  assert.ok(html.includes("model_catalog_json"));
  assert.ok(html.includes("codexcat fetch"));
});

test("homepage SEO metadata, JSON-LD, FAQ and crawler endpoints", async () => {
  const cfg = createConfig({ env: { DEFAULT_PROVIDER: "deepseek" } });
  const cache = new ModelsCache(8);
  const res = await handleRequest(
    new Request("http://localhost:8787/", { headers: { "accept-language": "zh-CN" } }),
    cfg,
    cache,
  );
  const html = await res.text();
  assert.ok(html.includes("<title>codexcat — Codex 模型目录转换服务"));
  assert.ok(html.includes('content="codexcat（codex-model-catalog）'));
  assert.ok(html.includes('<link rel="canonical" href="http://localhost:8787/?lang=zh">'));
  assert.ok(html.includes('<link rel="alternate" hreflang="en" href="http://localhost:8787/?lang=en">'));
  assert.ok(html.includes('<link rel="alternate" hreflang="zh-CN" href="http://localhost:8787/?lang=zh">'));
  assert.ok(html.includes('<link rel="alternate" hreflang="x-default" href="http://localhost:8787/">'));
  assert.ok(html.includes('<meta property="og:type" content="website">'));
  assert.ok(html.includes('<meta property="og:locale" content="zh_CN">'));
  assert.ok(html.includes('<meta property="og:locale:alternate" content="en_US">'));
  assert.ok(html.includes('<meta name="twitter:card" content="summary">'));
  assert.ok(html.includes('rel="icon"'));
  assert.ok(html.includes('href="/llms.txt"'));
  assert.ok(html.includes("常见问题"));
  assert.ok(html.includes("codexcat 是什么？"));
  const ldMatch = html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/);
  assert.ok(ldMatch);
  const ld = JSON.parse(ldMatch[1]);
  const app = ld["@graph"].find((item) => item["@type"] === "SoftwareApplication");
  const faq = ld["@graph"].find((item) => item["@type"] === "FAQPage");
  assert.equal(app.name, "codexcat");
  assert.equal(faq.inLanguage, "zh-CN");
  assert.ok(faq.mainEntity.length >= 5);

  const enHtml = await (
    await handleRequest(new Request("http://localhost:8787/?lang=en"), cfg, cache)
  ).text();
  assert.ok(enHtml.includes("<title>codexcat — Codex model catalog proxy"));
  assert.ok(enHtml.includes("What is codexcat?"));
  const enLd = JSON.parse(enHtml.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
  assert.equal(enLd["@graph"].find((item) => item["@type"] === "FAQPage").inLanguage, "en");

  const robots = await handleRequest(new Request("http://localhost:8787/robots.txt"), cfg, cache);
  assert.ok(robots.headers.get("content-type").startsWith("text/plain"));
  const robotsText = await robots.text();
  assert.ok(robotsText.includes("Allow: /"));
  assert.ok(robotsText.includes("Disallow: /*/v1/models"));
  assert.ok(robotsText.includes("Sitemap: http://localhost:8787/sitemap.xml"));

  const sitemap = await handleRequest(new Request("http://localhost:8787/sitemap.xml"), cfg, cache);
  assert.ok(sitemap.headers.get("content-type").startsWith("application/xml"));
  const sitemapText = await sitemap.text();
  assert.ok(sitemapText.includes("http://localhost:8787/?lang=zh"));
  assert.ok(sitemapText.includes('hreflang="zh-CN"'));

  const llms = await handleRequest(new Request("http://localhost:8787/llms.txt"), cfg, cache);
  assert.ok(llms.headers.get("content-type").startsWith("text/plain"));
  const llmsText = await llms.text();
  assert.ok(llmsText.includes("# codexcat"));
  assert.ok(llmsText.includes("model_catalog_url"));
  assert.ok(llmsText.includes("https://github.com/borgle/codex-model-catalog"));
  assert.ok(llmsText.includes("## FAQ"));

  const robotsHead = await handleRequest(
    new Request("http://localhost:8787/robots.txt", { method: "HEAD" }),
    cfg,
    cache,
  );
  assert.equal(robotsHead.status, 200);
  assert.equal(await robotsHead.text(), "");

  const vercelRobots = await vercelHandler(
    new Request("https://example.vercel.app/api/proxy?__path=/robots.txt"),
  );
  assert.equal(vercelRobots.status, 200);
  assert.ok(vercelRobots.headers.get("content-type").startsWith("text/plain"));

  const escaped = renderHomepage(cfg, "http://x/</script><script>alert(1)</script>", "en");
  assert.ok(!escaped.includes("<script>alert(1)"));
  const escapedLd = JSON.parse(
    escaped.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1],
  );
  assert.ok(escapedLd["@graph"].some((item) => item["@type"] === "SoftwareApplication"));
});

test("Node adapter HEAD / mirrors GET / headers with an empty body", async () => {
  const port = await new Promise((resolvePort, rejectPort) => {
    const probe = net.createServer();
    probe.on("error", rejectPort);
    probe.listen(0, "127.0.0.1", () => {
      const assigned = probe.address().port;
      probe.close(() => resolvePort(assigned));
    });
  });
  const child = spawn(
    process.execPath,
    [resolve(here, "../dist/adapters/node.js"), "--host", "127.0.0.1", "--port", String(port)],
    {
      env: { ...process.env, LISTEN_HOST: "127.0.0.1", LISTEN_PORT: String(port), DEFAULT_PROVIDER: "deepseek" },
      stdio: ["ignore", "pipe", "pipe"],
    },
  );
  let output = "";
  await new Promise((resolveStart, rejectStart) => {
    const timer = setTimeout(() => rejectStart(new Error(`node server did not start: ${output}`)), 5000);
    child.stdout.on("data", (chunk) => {
      output += chunk.toString();
      if (output.includes("listening")) {
        clearTimeout(timer);
        resolveStart();
      }
    });
    child.once("exit", (code) => {
      clearTimeout(timer);
      rejectStart(new Error(`node server exited early (${code}): ${output}`));
    });
  });
  try {
    const base = `http://127.0.0.1:${port}/`;
    const getRes = await fetch(base, { headers: { "accept-language": "zh-CN" } });
    const getBody = await getRes.text();
    const headRes = await fetch(base, { method: "HEAD", headers: { "accept-language": "zh-CN" } });
    const headBody = await headRes.text();
    assert.equal(getRes.status, 200);
    assert.equal(headRes.status, 200);
    assert.equal(headRes.headers.get("content-type"), getRes.headers.get("content-type"));
    assert.equal(headRes.headers.get("content-security-policy"), getRes.headers.get("content-security-policy"));
    assert.equal(headRes.headers.get("vary"), getRes.headers.get("vary"));
    assert.equal(getRes.headers.get("content-length"), String(Buffer.byteLength(getBody)));
    assert.equal(headRes.headers.get("content-length"), getRes.headers.get("content-length"));
    assert.equal(headBody, "");
  } finally {
    child.kill();
  }
});
