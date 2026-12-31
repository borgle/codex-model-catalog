#!/usr/bin/env node
import { readFileSync } from "node:fs";
import http from "node:http";
import { createConfig, handleRequest, ModelsCache, type RawConfigDoc } from "../core.js";

function parseArgs(argv: string[]): {
  configPath?: string;
  host?: string;
  port?: number;
  defaultProvider?: string;
  cacheTtl?: number;
  corsOrigin?: string;
  debug: boolean;
  help: boolean;
} {
  const out = {
    configPath: undefined as string | undefined,
    host: undefined as string | undefined,
    port: undefined as number | undefined,
    defaultProvider: undefined as string | undefined,
    cacheTtl: undefined as number | undefined,
    corsOrigin: undefined as string | undefined,
    debug: false,
    help: false,
  };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "-h" || arg === "--help") out.help = true;
    else if (arg === "-c" || arg === "--config") out.configPath = argv[++i];
    else if (arg === "--host") out.host = argv[++i];
    else if (arg === "--port") out.port = Number.parseInt(argv[++i], 10);
    else if (arg === "--default-provider") out.defaultProvider = argv[++i];
    else if (arg === "--cache-ttl") out.cacheTtl = Number.parseInt(argv[++i], 10);
    else if (arg === "--cors-origin") out.corsOrigin = argv[++i];
    else if (arg === "--debug") out.debug = true;
  }
  return out;
}

const args = parseArgs(process.argv.slice(2));
if (args.help) {
  console.log(`codexcat (codex-model-catalog, Node.js)

Usage: codexcat [options]

Options:
  -c, --config <path>         Path to a JSON config file (or CONFIG_PATH env)
      --host <host>           Bind host (default: 127.0.0.1)
      --port <port>           Bind port (default: 8787)
      --default-provider <id> Provider used for /v1/models
      --cache-ttl <seconds>   Cache TTL in seconds (0 disables)
      --cors-origin <origin>  Optional Access-Control-Allow-Origin value
      --debug                 Include stack traces in 500 JSON responses
  -h, --help                  Show this help
`);
  process.exit(0);
}

const configPath = args.configPath ?? process.env.CONFIG_PATH;
let userDoc: RawConfigDoc | undefined;
if (configPath) {
  userDoc = JSON.parse(readFileSync(configPath, "utf8")) as RawConfigDoc;
}

const config = createConfig({ userDoc, env: process.env });
if (args.host) config.server.host = args.host;
if (args.port !== undefined) config.server.port = args.port;
if (args.defaultProvider) config.server.default_provider = args.defaultProvider.toLowerCase();
if (args.cacheTtl !== undefined) config.server.cache_ttl = args.cacheTtl;
if (args.corsOrigin) config.server.cors_origin = args.corsOrigin;
if (args.debug) config.server.debug = true;

const cache = new ModelsCache(config.server.cache_max_entries);

const server = http.createServer(async (req, res) => {
  try {
    const reqUrl = new URL(req.url ?? "/", `http://${req.headers.host ?? `${config.server.host}:${config.server.port}`}`);
    const headers = new Headers();
    for (const [k, v] of Object.entries(req.headers)) {
      if (Array.isArray(v)) headers.set(k, v.join(", "));
      else if (v !== undefined) headers.set(k, v);
    }
    const webReq = new Request(reqUrl.toString(), { method: req.method ?? "GET", headers });
    const webRes = await handleRequest(webReq, config, cache);
    res.statusCode = webRes.status;
    webRes.headers.forEach((value, key) => res.setHeader(key, value));
    const buf = Buffer.from(await webRes.arrayBuffer());
    if (!webRes.headers.has("content-length")) {
      res.setHeader("Content-Length", String(buf.length));
    }
    res.end(buf);
  } catch (err) {
    res.statusCode = 500;
    res.setHeader("Content-Type", "application/json; charset=utf-8");
    res.end(JSON.stringify({ error: err instanceof Error ? err.message : String(err) }));
  }
});

server.listen(config.server.port, config.server.host, () => {
  console.log(`listening http://${config.server.host}:${config.server.port}`);
  console.log(`providers: ${Object.keys(config.aliasMap).sort().join(", ")}`);
});
