import { createConfig, handleRequest, ModelsCache } from "../core.js";

const cache = new ModelsCache(128);

function readEnv(): Record<string, string | undefined> {
  const raw = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process?.env;
  return raw ?? {};
}

export function normalizeVercelRequest(request: Request): Request {
  const url = new URL(request.url);
  const rewrittenPath = url.searchParams.get("__path");
  if (rewrittenPath === null) {
    return request;
  }
  const target = new URL(url.origin);
  // Prevent protocol-relative spoofing while restoring the original pathname.
  const cleanPath = rewrittenPath.replace(/^\/+/, "/");
  target.pathname = cleanPath.startsWith("/") ? cleanPath : `/${cleanPath}`;
  const params = new URLSearchParams(url.searchParams);
  params.delete("__path");
  target.search = params.toString();

  return new Request(target.toString(), {
    method: request.method,
    headers: request.headers,
  });
}

export default async function handler(request: Request): Promise<Response> {
  const config = createConfig({ env: readEnv() });
  return handleRequest(normalizeVercelRequest(request), config, cache);
}
