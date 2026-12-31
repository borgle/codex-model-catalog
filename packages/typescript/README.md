# codex-model-catalog (`codexcat`)

Self-hosted, **zero-dependency** Codex model-catalog converter for **Node.js**, **Bun**, **Cloudflare Workers**, and **Vercel Edge**.

Converts OpenAI-compatible `/models` responses into Codex model catalog JSON using only Web Standard APIs.

- **Zero runtime dependencies** (`fetch`, `Request`, `Response`, `crypto.subtle`)
- **No key storage or logging**: never persists API keys or logs auth headers
- **Loopback by default**: binds to `127.0.0.1:8787` in Node.js mode
- **Allowlist-only routing**: only configured providers are reachable (no arbitrary `?upstream=` SSRF)

## Quick Start (Node.js / Bun)

Requires Node.js >= 20 (Node 22/24 recommended) or Bun.

```bash
# Run without installing
npx codex-model-catalog --port 8787
# or with Bun
bunx codex-model-catalog --port 8787

# Or install globally and use the short CLI name
npm install -g codex-model-catalog
codexcat --port 8787
```

Verify it is running, or open `http://127.0.0.1:8787/` for the built-in bilingual usage manual homepage (switch languages with `?lang=zh|en`):

```bash
curl http://127.0.0.1:8787/health
```

CLI options:

```text
-c, --config <path>         Path to a JSON config file (or CONFIG_PATH env)
    --host <host>           Bind host (default: 127.0.0.1)
    --port <port>           Bind port (default: 8787)
    --default-provider <id> Provider used for /v1/models
    --cache-ttl <seconds>   Cache TTL in seconds (0 disables)
    --cors-origin <origin>  Optional Access-Control-Allow-Origin value
    --debug                 Include stack traces in 500 JSON responses
```

## Configure Codex

Add the local catalog URL to `~/.codex/config.toml` (example using `deepseek`):

```toml
model_provider = "deepseek"

[model_providers.deepseek]
name = "DeepSeek"
base_url = "https://api.deepseek.com/v1"
env_key = "DEEPSEEK_API_KEY"
model_catalog_url = "http://127.0.0.1:8787/deepseek/v1/models"
wire_api = "responses"
```

Export your API key and run Codex as usual:

```bash
export DEEPSEEK_API_KEY="sk-..."
codex
```

## Programmatic Usage

Core Web Standard handler:

```ts
import { createConfig, handleRequest, ModelsCache } from "codex-model-catalog";

const config = createConfig({ env: process.env });
const cache = new ModelsCache(256);

export async function fetch(request: Request): Promise<Response> {
  return handleRequest(request, config, cache);
}
```

Ready-made edge runtime entries:

```ts
// Cloudflare Workers (wrangler.toml)
export { default } from "codex-model-catalog/worker";

// Vercel Edge Function (api/proxy.ts)
export const config = { runtime: "edge" };
export { default } from "codex-model-catalog/vercel";
```

## Endpoints

- `GET /`: usage manual / landing page (HTML, `?lang=zh|en`, server-rendered with current config)
- `GET /health` (`/livez`, `/readyz`): JSON health check (`HEAD` supported)
- `GET /robots.txt`, `GET /sitemap.xml`, `GET /llms.txt`: crawler rules, sitemap, and LLM-friendly summary
- `GET /providers` (`/v1/providers`): configured provider URLs and aliases
- `GET /{provider}/v1/models` (`/{provider}/models`): converted Codex model catalog
- `GET /v1/models`: enabled when `--default-provider` / `DEFAULT_PROVIDER` is set

Built-in providers include: `deepseek`, `openrouter`, `openai`, `xai`, `groq`, `mistral`, `together`, `fireworks`, `siliconflow`, `minimax`, `moonshot` (`kimi`), `zhipu` (`glm`), `dashscope` (`qwen`), `opencode`, `opencode-go`, `borgle`.

## Environment Variables

| Env var | Default | Description |
| --- | --- | --- |
| `LISTEN_HOST` | `127.0.0.1` | Bind host (Node.js) |
| `LISTEN_PORT` | `8787` | Bind port (Node.js) |
| `CONFIG_PATH` | — | Path to a custom `.json` config file (Node.js) |
| `DEFAULT_PROVIDER` | — | Enables `/v1/models` |
| `MODELS_CACHE_TTL` | `300` | In-memory cache TTL in seconds (`0` disables) |
| `CACHE_MAX_ENTRIES` | `256` | Maximum cached entries |
| `CORS_ORIGIN` | — | Optional `Access-Control-Allow-Origin` header |
| `DEBUG` | `false` | Include stack traces in 500 JSON responses when enabled |
| `PROVIDER_<ID>_MODELS_URL` | — | Add or override a provider's `/models` URL |

## Other Deployment Options & Docs

Python / PyPI (`uvx codex-model-catalog`), Docker (GHCR multi-arch), single-file auditable script (`codexcat.py` attached to GitHub Releases), one-click Cloudflare Workers & Vercel Edge deploy buttons, and English/Chinese documentation are available on GitHub:

- Repository: https://github.com/borgle/codex-model-catalog
- Source & deploy configs (`wrangler.toml`, `vercel.json`): https://github.com/borgle/codex-model-catalog/tree/main/packages/typescript
- Issues: https://github.com/borgle/codex-model-catalog/issues

## License

[MIT](https://github.com/borgle/codex-model-catalog/blob/main/LICENSE)
