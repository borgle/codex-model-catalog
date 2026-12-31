English | [简体中文](README.zh-CN.md)

# codex-model-catalog (`codexcat`)

A lightweight, **zero-third-party-dependency**, self-hostable service that converts Codex model catalogs. It turns OpenAI-compatible `/models` responses into Codex catalog JSON in real time.

- **Repository / PyPI / npm / Docker package name:** `codex-model-catalog`
- **CLI command:** `codexcat` (the `codex-model-catalog` alias is also kept so `uvx codex-model-catalog` / `npx codex-model-catalog` work directly)

## Why self-host? (trust and security commitments)

You never need to send API keys to a third-party hosted service. This project is designed to be auditable and to run directly on your machine:

- **Zero runtime dependencies:** the Python edition uses only the standard library; the TypeScript / Node / Cloudflare Workers / Vercel Edge edition uses only Web Standard APIs.
- **No key storage or logging:** API keys are never persisted, and headers such as `Authorization` / `X-API-Key` are never logged.
- **Loopback by default:** local runs bind to `127.0.0.1:8787`.
- **Allowlist routing against SSRF:** only providers declared in configuration are forwarded; arbitrary `?upstream=` parameters are rejected.
- **Stack traces hidden by default:** 500 responses omit tracebacks unless `--debug` / `DEBUG=1` is explicitly enabled.
- **Offline static export:** if you would rather not keep a background service running, `codexcat fetch` connects to the upstream directly and writes a static JSON catalog.

After starting the service, open `http://127.0.0.1:8787/` (or your deployment's URL) for the built-in usage manual homepage. It is rendered from the current configuration with your service address, available providers, and Codex setup steps, and supports Chinese/English switching.

---

## Deployment options at a glance

### 1. Python PyPI (recommended: one-line start with `uvx` / `pipx`)

```bash
# Run without installing anything
uvx codex-model-catalog
# or
pipx run codex-model-catalog

# Or install normally and use the short `codexcat` command
pip install codex-model-catalog
# Optional Brotli decompression when the upstream returns brotli (br) content:
pip install "codex-model-catalog[brotli]"

codexcat serve --host 127.0.0.1 --port 8787
```

### 2. Docker / Docker Compose

```bash
docker run --rm -p 127.0.0.1:8787:8787 ghcr.io/borgle/codex-model-catalog:latest
```

Or use this repository's [docker-compose.yml](docker-compose.yml) (preconfigured with `read_only`, non-root, `cap_drop: ALL`, and only exposed on `127.0.0.1`):

```bash
docker compose up -d
```

### 3. Single-file Python script (line-by-line auditable, download and run)

```bash
# Download codexcat.py (and SHA256SUMS.txt) from GitHub Releases, review it, then run
curl -fsSLO https://github.com/borgle/codex-model-catalog/releases/latest/download/codexcat.py
python3 codexcat.py serve --port 8787
```

You can also build the single-file edition locally from source (output is gitignored at `standalone/codexcat.py`):

```bash
python3 scripts/build_standalone.py
python3 standalone/codexcat.py serve --port 8787
```

### 4. TypeScript / Node.js (`npx` / `bunx`)

```bash
npx codex-model-catalog --port 8787
# After a global install you can use the short `codexcat` command
npm install -g codex-model-catalog && codexcat --port 8787
# Or build locally
cd packages/typescript && npm install && npm run build && npm start
```

### 5. Cloudflare Workers (deploy under your own free account)

[![Deploy to Cloudflare Workers](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/borgle/codex-model-catalog/tree/main/packages/typescript)

Or deploy manually from the command line:

```bash
cd packages/typescript
npm install
npm run deploy:worker   # wrangler automatically runs [build] -> npm run build
```

Alternatively, configure `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` secrets in the GitHub repository so [`.github/workflows/deploy-worker.yml`](.github/workflows/deploy-worker.yml) deploys automatically on manual dispatch or when a `v*.*.*` tag is pushed (it skips cleanly when the secrets are not configured).

Configure variables such as `DEFAULT_PROVIDER`, `MODELS_CACHE_TTL`, `CORS_ORIGIN`, and `PROVIDER_*_MODELS_URL` in [packages/typescript/wrangler.toml](packages/typescript/wrangler.toml). After deployment, open the root URL of your Worker for the same usage manual homepage.

### 6. Vercel Edge (deploy under your own account)

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/borgle/codex-model-catalog&root-directory=packages/typescript)

Or deploy manually from the command line:

```bash
cd packages/typescript
npx vercel --prod
```

Alternatively, configure `VERCEL_TOKEN`, `VERCEL_ORG_ID`, and `VERCEL_PROJECT_ID` secrets in the GitHub repository so [`.github/workflows/deploy-vercel.yml`](.github/workflows/deploy-vercel.yml) deploys automatically on manual dispatch or when a `v*.*.*` tag is pushed (it skips cleanly when the secrets are not configured).

Architecture note: [packages/typescript/vercel.json](packages/typescript/vercel.json) rewrites all paths to the Edge Function [packages/typescript/api/proxy.ts](packages/typescript/api/proxy.ts) (which reuses [packages/typescript/src/core.ts](packages/typescript/src/core.ts)) and supports the same `DEFAULT_PROVIDER`, `MODELS_CACHE_TTL`, `CORS_ORIGIN`, and `PROVIDER_*_MODELS_URL` environment variables.

### 7. Static offline generation (no background service)

Connect to the upstream directly from your machine to produce a model catalog JSON for Codex's `model_catalog_json`:

```bash
export DEEPSEEK_API_KEY="sk-..."
codexcat fetch --provider deepseek --api-key-env DEEPSEEK_API_KEY -o ~/.codex/models.json
```

### 8. Background daemon

See [deploy/service/codexcat.service](deploy/service/codexcat.service) (Linux `systemd` user service) and [deploy/service/io.github.borgle.codexcat.plist](deploy/service/io.github.borgle.codexcat.plist) (macOS `launchd`).

---

## Routes and built-in providers

Default routes:

- `GET /`: usage manual homepage (HTML, `?lang=zh|en` to switch languages, server-rendered with the current provider list, default provider, and service address)
- `GET /health` (plus `/livez`, `/readyz`): JSON health check (`HEAD` supported)
- `GET /robots.txt`, `GET /sitemap.xml`, `GET /llms.txt`: crawler rules, sitemap, and LLM-friendly summary
- `GET /providers` (or `/v1/providers`): configured providers, aliases, and their upstream URLs
- `GET /{provider}/v1/models` (or `/{provider}/models`): fetch and convert into a Codex catalog
- `GET /v1/models`: enabled when `--default-provider` / `DEFAULT_PROVIDER` is set

List all built-in providers and aliases:

```bash
codexcat providers
```

Built-in providers include: `opencode-go`, `opencode`, `deepseek`, `openrouter`, `moonshot` (alias `kimi`), `zhipu` (alias `glm`), `dashscope` (alias `qwen`), `minimax`, `siliconflow`, `together`, `groq`, `mistral`, `xai`, `fireworks`, `openai`, `borgle`.

---

## Configuration

All languages share the same [spec/providers.json](spec/providers.json) and [spec/providers.schema.json](spec/providers.schema.json).

Precedence: `CLI flags` > `environment variables` > `user config file (.json / .toml)` > `built-in providers.json`.

Common environment variables:

| Variable | Default | Description |
| --- | --- | --- |
| `LISTEN_HOST` | `127.0.0.1` (`0.0.0.0` in Docker) | Listen address |
| `LISTEN_PORT` | `8787` | Listen port |
| `CONFIG_PATH` | none | Path to a custom `.json` or `.toml` config file (TOML requires Python 3.11+) |
| `DEFAULT_PROVIDER` | none | Enables direct `/v1/models` access |
| `MODELS_CACHE_TTL` | `300` | In-memory cache TTL in seconds (`0` disables) |
| `CACHE_MAX_ENTRIES` | `256` | Maximum cache entries |
| `CORS_ORIGIN` | none | Optional `Access-Control-Allow-Origin` |
| `DEBUG` | `false` | Include tracebacks in 500 responses when `1`/`true` |
| `PROVIDER_<ID>_MODELS_URL` | none | Add or override a provider's upstream URL (e.g. `PROVIDER_MY_RELAY_MODELS_URL` → `my-relay`) |

See [deploy/config/config.example.json](deploy/config/config.example.json) and [deploy/config/config.example.toml](deploy/config/config.example.toml) for sample custom configs.

Generate a sample config or a Codex snippet:

```bash
codexcat init --format codex --provider deepseek
codexcat init --format json > config.json
codexcat check --config config.json
```

---

## Repository structure

```text
codex-model-catalog/
├── README.md                    # English default repo page
├── README.zh-CN.md              # Chinese documentation
├── LICENSE
├── Dockerfile                   # Multi-stage Python image build (context: .)
├── docker-compose.yml           # Ready-to-run hardened Compose file
├── spec/                        # Pure cross-language contract layer
│   ├── providers.json           # Single source of truth shared across languages
│   ├── providers.schema.json    # JSON Schema validation
│   └── fixtures/                # Shared Python / TS conformance fixtures
├── web/                         # Shared landing-page & SEO assets
│   ├── homepage.html            # Bilingual homepage template
│   └── homepage-data.json       # Localized metadata, FAQ & llms.txt intro
├── packages/
│   ├── python/                  # PyPI package (zero dependencies)
│   │   ├── pyproject.toml
│   │   ├── README.md
│   │   ├── scripts/sync_spec.py # Syncs spec/, web/, and LICENSE for packaging
│   │   ├── src/codex_model_catalog/
│   │   └── tests/
│   └── typescript/              # npm package + Node / Workers / Vercel Edge
│       ├── package.json
│       ├── wrangler.toml
│       ├── vercel.json
│       ├── api/proxy.ts         # Vercel Edge entrypoint
│       ├── scripts/sync-spec.mjs
│       ├── src/
│       │   ├── core/            # config, convert, http, router
│       │   ├── adapters/        # node, worker, vercel
│       │   ├── generated/       # Synced data modules (gitignored)
│       │   ├── core.ts          # Public barrel export
│       │   └── homepage.ts
│       └── tests/
├── deploy/                      # Deployment & daemon templates
│   ├── config/                  # config.example.json, config.example.toml
│   └── service/                 # systemd unit & macOS launchd plist
├── scripts/
│   └── build_standalone.py
└── .github/workflows/           # CI + auto release to PyPI / npm / GHCR / Worker / Vercel / Release
```

---

## Automated releases (GitHub Actions)

The repository includes these workflows:

- [`.github/workflows/ci.yml`](.github/workflows/ci.yml): on every push/PR, runs Python 3.10–3.13 tests, JSON Schema validation, single-file build checks, Node 22/24 TypeScript builds and shared fixture tests, and a Docker build check.
- [`.github/workflows/release.yml`](.github/workflows/release.yml): on a `vX.Y.Z` tag, validates version consistency, then publishes in parallel:
  1. **PyPI** (OIDC Trusted Publishing, no long-lived token)
  2. **npm** (OIDC Trusted Publishing + `--provenance`, with a commented `NPM_TOKEN` fallback)
  3. **Docker (GHCR)** (`linux/amd64` + `linux/arm64` multi-arch image using the built-in `GITHUB_TOKEN`)
  4. **GitHub Release** (automatically attaches the wheel, sdist, single-file `codexcat.py`, and `SHA256SUMS.txt`)
- [`.github/workflows/deploy-worker.yml`](.github/workflows/deploy-worker.yml): optional automatic Cloudflare Worker deployment.
- [`.github/workflows/deploy-vercel.yml`](.github/workflows/deploy-vercel.yml): optional automatic Vercel Edge deployment.

One-time external setup before enabling releases:

1. **PyPI:** add a Trusted Publisher in the PyPI project settings (Publishing), bound to `borgle/codex-model-catalog`, workflow filename `release.yml`, environment name `pypi`.
2. **npm:** configure a Trusted Publisher in the npm package settings (bound to `borgle/codex-model-catalog`, `release.yml`, environment name `npm`), or configure an `NPM_TOKEN` secret as noted in the workflow comments.
3. **GitHub:** create `pypi` and `npm` environments under repository Settings → Environments; GHCR needs no extra setup.
4. When releasing, update the version in `packages/python/pyproject.toml`, `packages/python/src/codex_model_catalog/__init__.py`, and `packages/typescript/package.json`, then:

```bash
git tag v0.1.0
git push origin v0.1.0
```

---

## Development and testing

```bash
# Python tests
python3 -m unittest discover -s packages/python/tests -v

# Sync packaging assets (optional for local dev; required before building sdist/wheel)
python3 packages/python/scripts/sync_spec.py

# Rebuild the single-file edition
python3 scripts/build_standalone.py

# TypeScript build and tests
cd packages/typescript && npm install && npm test
```

## License

[MIT](LICENSE)
