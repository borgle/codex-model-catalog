import { buildLlmsTxt, buildRobotsTxt, buildSitemapXml, renderHomepage, selectLang } from "../homepage.js";
import { allRouteNames, resolveRoute, routeUrls, type AppConfig } from "./config.js";
import { toCodexCatalog } from "./convert.js";
import {
  applyCors,
  authFingerprint,
  filterRequestHeaders,
  filterResponseHeaders,
  jsonResponse,
  type ModelsCache,
} from "./http.js";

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
