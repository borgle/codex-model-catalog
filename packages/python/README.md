# codex-model-catalog (`codexcat`)

Self-hosted, **zero-dependency** local service that converts OpenAI-compatible `/models` responses into Codex model catalogs.

- **Zero runtime dependencies** (Python stdlib only; optional `[brotli]` extra)
- **No key storage or logging**: never persists API keys and never logs `Authorization` / `X-API-Key` headers
- **Loopback by default**: binds to `127.0.0.1:8787`
- **Allowlist-only routing**: only configured providers are reachable (no arbitrary `?upstream=` SSRF)
- **Offline mode included**: `codexcat fetch` generates a static catalog JSON directly without running a background server

## Quick Start

Requires Python >= 3.10 (TOML config files require Python >= 3.11).

```bash
# Run without installing (recommended)
uvx codex-model-catalog
# or
pipx run codex-model-catalog

# Or install and use the short CLI name
pip install codex-model-catalog
# Optional Brotli decompression support
pip install "codex-model-catalog[brotli]"

codexcat serve --host 127.0.0.1 --port 8787
```

Verify it is running, or open `http://127.0.0.1:8787/` for the built-in bilingual usage manual homepage (switch languages with `?lang=zh|en`):

```bash
curl http://127.0.0.1:8787/health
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

Or generate the snippet for any built-in provider with `codexcat init --format codex -p deepseek`.

## CLI Commands

```bash
codexcat serve --host 127.0.0.1 --port 8787   # Start local server (default)
codexcat providers                             # List built-in & configured providers
codexcat fetch -p deepseek --api-key-env DEEPSEEK_API_KEY -o ~/.codex/models.json
codexcat init --format codex -p deepseek       # Print Codex snippet / sample config
codexcat check --config config.json            # Validate configuration
```

## Endpoints

- `GET /`: usage manual / landing page (HTML, `?lang=zh|en`, server-rendered with current config)
- `GET /health` (`/livez`, `/readyz`): JSON health check (`HEAD` supported)
- `GET /robots.txt`, `GET /sitemap.xml`, `GET /llms.txt`: crawler rules, sitemap, and LLM-friendly summary
- `GET /providers` (`/v1/providers`): configured provider URLs and aliases
- `GET /{provider}/v1/models` (`/{provider}/models`): converted Codex model catalog
- `GET /v1/models`: enabled when `--default-provider` / `DEFAULT_PROVIDER` is set

Built-in providers include: `deepseek`, `openrouter`, `openai`, `xai`, `groq`, `mistral`, `together`, `fireworks`, `siliconflow`, `minimax`, `moonshot` (`kimi`), `zhipu` (`glm`), `dashscope` (`qwen`), `opencode`, `opencode-go`, `borgle`.

## Configuration

Precedence: `CLI flags` > `environment variables` > `user config file (.json / .toml)` > built-in providers.

| Env var | Default | Description |
| --- | --- | --- |
| `LISTEN_HOST` | `127.0.0.1` | Bind host |
| `LISTEN_PORT` | `8787` | Bind port |
| `CONFIG_PATH` | — | Path to custom `.json` or `.toml` config (TOML requires Python 3.11+) |
| `DEFAULT_PROVIDER` | — | Enables `/v1/models` |
| `MODELS_CACHE_TTL` | `300` | In-memory cache TTL in seconds (`0` disables) |
| `CACHE_MAX_ENTRIES` | `256` | Maximum cached entries |
| `CORS_ORIGIN` | — | Optional `Access-Control-Allow-Origin` header |
| `DEBUG` | `false` | Include tracebacks in 500 JSON responses when enabled |
| `PROVIDER_<ID>_MODELS_URL` | — | Add or override a provider's `/models` URL |

## Other Deployment Options & Docs

Docker (GHCR multi-arch), single-file auditable script (`codexcat.py` attached to GitHub Releases), Node.js / Bun / TypeScript, Cloudflare Workers, Vercel Edge, systemd/launchd templates, and English/Chinese documentation are available on GitHub:

- Repository: https://github.com/borgle/codex-model-catalog
- Issues: https://github.com/borgle/codex-model-catalog/issues
- Example configs & daemon templates: https://github.com/borgle/codex-model-catalog/tree/main/deploy

## License

[MIT](https://github.com/borgle/codex-model-catalog/blob/main/LICENSE)
