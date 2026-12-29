import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

import { createConfig, handleRequest, ModelsCache, toCodexCatalog } from "../dist/core.js";
import vercelHandler, { normalizeVercelRequest } from "../dist/vercel.js";

const here = dirname(fileURLToPath(import.meta.url));
const fixturesDir = resolve(here, "../../spec/fixtures");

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
