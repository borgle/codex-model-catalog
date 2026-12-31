[English](README.md) | 简体中文

# codex-model-catalog (`codexcat`)

轻量、**零第三方依赖**、可自行部署的 Codex 模型清单转换服务。将 OpenAI 兼容的 `/models` 接口响应实时转换为 Codex catalog JSON。

- **仓库 / PyPI / npm / Docker 包名**：`codex-model-catalog`
- **CLI 命令**：`codexcat`（同时保留 `codex-model-catalog` 别名，方便 `uvx codex-model-catalog` / `npx codex-model-catalog` 直接运行）

## 为什么推荐自部署？（信任与安全承诺）

你不需要把 API Key 发给任何第三方搭建的公共服务。本项目从设计上保证可审计、可本机直跑：

- **零运行时依赖**：Python 版仅使用标准库；TypeScript / Node / Cloudflare Workers / Vercel Edge 版仅使用 Web 标准 API。
- **不留存、不记录密钥**：不持久化任何 API Key，不在日志中打印 `Authorization` / `X-API-Key` 等请求头。
- **默认仅监听回环地址**：本地启动默认绑定 `127.0.0.1:8787`。
- **白名单路由防 SSRF**：仅转发配置中声明的 provider，不接受任意 `?upstream=` 参数。
- **默认隐藏堆栈**：500 错误响应默认不返回 traceback（仅在显式开启 `--debug` / `DEBUG=1` 时输出）。
- **可离线静态导出**：如果完全不想常驻后台服务，可以用 `codexcat fetch` 本机直连上游生成静态 JSON。

启动后打开 `http://127.0.0.1:8787/`（或部署后的相应地址）即可看到内置使用手册首页：会按当前配置渲染服务地址、可用 provider 与 Codex 配置步骤，并支持中英文切换。

---

## 部署方式一览

### 1. Python PyPI（推荐：`uvx` / `pipx` 一行启动）

```bash
# 零污染免安装运行
uvx codex-model-catalog
# 或
pipx run codex-model-catalog

# 也可以常规安装，安装后直接用短命令 codexcat
pip install codex-model-catalog
# 如需上游返回 brotli (br) 压缩时解压支持：
pip install "codex-model-catalog[brotli]"

codexcat serve --host 127.0.0.1 --port 8787
```

### 2. Docker / Docker Compose

```bash
docker run --rm -p 127.0.0.1:8787:8787 ghcr.io/borgle/codex-model-catalog:latest
```

或使用本仓库的 [docker-compose.yml](docker-compose.yml)（默认已配置 `read_only`、非 root、`cap_drop: ALL`、仅暴露到 `127.0.0.1`）：

```bash
docker compose up -d
```

### 3. 单文件 Python 脚本（逐行审计，下载即跑）

```bash
# 从 GitHub Releases 下载 codexcat.py（附带 SHA256SUMS.txt），审阅后运行
curl -fsSLO https://github.com/borgle/codex-model-catalog/releases/latest/download/codexcat.py
python3 codexcat.py serve --port 8787
```

也可以从源码本地构建单文件版（产物输出到 `standalone/codexcat.py`，已在 `.gitignore` 中忽略）：

```bash
python3 scripts/build_standalone.py
python3 standalone/codexcat.py serve --port 8787
```

### 4. TypeScript / Node.js (`npx` / `bunx`)

```bash
npx codex-model-catalog --port 8787
# 全局安装后可直接使用 codexcat
npm install -g codex-model-catalog && codexcat --port 8787
# 或本地构建
cd packages/typescript && npm install && npm run build && npm start
```

### 5. Cloudflare Workers（部署在你自己的免费账号下）

[![Deploy to Cloudflare Workers](https://deploy.workers.cloudflare.com/button)](https://deploy.workers.cloudflare.com/?url=https://github.com/borgle/codex-model-catalog/tree/main/packages/typescript)

也可以命令行手动部署：

```bash
cd packages/typescript
npm install
npm run deploy:worker   # wrangler 会自动触发 [build] 运行 npm run build
```

或在 GitHub 仓库配置 `CLOUDFLARE_API_TOKEN` 和 `CLOUDFLARE_ACCOUNT_ID` Secrets，由 [`.github/workflows/deploy-worker.yml`](.github/workflows/deploy-worker.yml) 在手动触发或推送 `v*.*.*` tag 时自动部署（未配置 Secret 时会自动跳过，不会报错）。

可通过 [packages/typescript/wrangler.toml](packages/typescript/wrangler.toml) 配置 `DEFAULT_PROVIDER`、`MODELS_CACHE_TTL`、`CORS_ORIGIN`、`PROVIDER_*_MODELS_URL` 等环境变量。部署完成后访问 Worker 根地址即可看到同样的使用手册首页。

### 6. Vercel Edge（部署在你自己的账号下）

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/borgle/codex-model-catalog&root-directory=packages/typescript)

也可以命令行手动部署：

```bash
cd packages/typescript
npx vercel --prod
```

或在 GitHub 仓库配置 `VERCEL_TOKEN`、`VERCEL_ORG_ID`、`VERCEL_PROJECT_ID` Secrets，由 [`.github/workflows/deploy-vercel.yml`](.github/workflows/deploy-vercel.yml) 在手动触发或推送 `v*.*.*` tag 时自动部署（未配置 Secret 时会自动跳过）。

架构说明：[packages/typescript/vercel.json](packages/typescript/vercel.json) 通过 rewrite 将所有路径转发给 Edge Function [packages/typescript/api/proxy.ts](packages/typescript/api/proxy.ts)（复用 [packages/typescript/src/core.ts](packages/typescript/src/core.ts)），同样支持 `DEFAULT_PROVIDER`、`MODELS_CACHE_TTL`、`CORS_ORIGIN`、`PROVIDER_*_MODELS_URL` 等环境变量。

### 7. 静态离线生成（不常驻后台服务）

本机直连上游生成模型目录 JSON，再交给 Codex `model_catalog_json` 使用：

```bash
export DEEPSEEK_API_KEY="sk-..."
codexcat fetch --provider deepseek --api-key-env DEEPSEEK_API_KEY -o ~/.codex/models.json
```

### 8. 系统后台守护

参考 [deploy/service/codexcat.service](deploy/service/codexcat.service)（Linux `systemd` user service）与 [deploy/service/io.github.borgle.codexcat.plist](deploy/service/io.github.borgle.codexcat.plist)（macOS `launchd`）。

---

## 路由与内置 Provider

默认路由：

- `GET /`：使用手册首页（HTML，`?lang=zh|en` 切换中英文，服务端渲染当前 provider 列表、默认 provider 与访问地址）
- `GET /health`（以及 `/livez`、`/readyz`）：健康检查 JSON（支持 `HEAD`）
- `GET /robots.txt`、`GET /sitemap.xml`、`GET /llms.txt`：爬虫规则、站点地图与面向 LLM 的简介
- `GET /providers`（或 `/v1/providers`）：查看已配置 provider 及别名对应的上游 URL
- `GET /{provider}/v1/models`（或 `/{provider}/models`）：拉取并转换为 Codex catalog
- `GET /v1/models`：当设置 `--default-provider` / `DEFAULT_PROVIDER` 时启用

查看全部内置 provider 和别名：

```bash
codexcat providers
```

内置包含：`opencode-go`、`opencode`、`deepseek`、`openrouter`、`moonshot`（别名 `kimi`）、`zhipu`（别名 `glm`）、`dashscope`（别名 `qwen`）、`minimax`、`siliconflow`、`together`、`groq`、`mistral`、`xai`、`fireworks`、`openai`、`borgle`。

---

## 配置化

所有语言共用同一份 [spec/providers.json](spec/providers.json) 和 [spec/providers.schema.json](spec/providers.schema.json)。

优先级：`CLI 参数` > `环境变量` > `用户配置文件 (.json / .toml)` > `内置 providers.json`。

常用环境变量：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `LISTEN_HOST` | `127.0.0.1`（Docker 内为 `0.0.0.0`） | 监听地址 |
| `LISTEN_PORT` | `8787` | 监听端口 |
| `CONFIG_PATH` | 无 | 自定义 `.json` 或 `.toml` 配置文件路径（TOML 需 Python 3.11+） |
| `DEFAULT_PROVIDER` | 无 | 配置后支持直接访问 `/v1/models` |
| `MODELS_CACHE_TTL` | `300` | 内存缓存 TTL（秒），`0` 表示禁用 |
| `CACHE_MAX_ENTRIES` | `256` | 最大缓存条目数 |
| `CORS_ORIGIN` | 无 | 可选 `Access-Control-Allow-Origin` |
| `DEBUG` | `false` | `1`/`true` 时在 500 响应中附带 traceback |
| `PROVIDER_<ID>_MODELS_URL` | 无 | 新增或覆盖 provider 上游 URL（如 `PROVIDER_MY_RELAY_MODELS_URL` → `my-relay`） |

自定义配置示例见 [deploy/config/config.example.json](deploy/config/config.example.json) 和 [deploy/config/config.example.toml](deploy/config/config.example.toml)。

生成示例配置或 Codex 提示片段：

```bash
codexcat init --format codex --provider deepseek
codexcat init --format json > config.json
codexcat check --config config.json
```

---

## 仓库结构

```text
codex-model-catalog/
├── README.md                    # 英文默认仓库页
├── README.zh-CN.md              # 中文说明
├── LICENSE
├── Dockerfile                   # 多阶段 Python 镜像构建（context: .）
├── docker-compose.yml           # 开箱即用的安全加固 Compose 配置
├── spec/                        # 纯跨语言契约层
│   ├── providers.json           # 跨语言单一事实来源
│   ├── providers.schema.json    # JSON Schema 校验
│   └── fixtures/                # Python / TS 共用一致性测试样例
├── web/                         # 共享页面与 SEO 资产
│   ├── homepage.html            # 双语首页模板
│   └── homepage-data.json       # 多语言元信息、FAQ 与 llms.txt 简介
├── packages/
│   ├── python/                  # PyPI 包（零依赖）
│   │   ├── pyproject.toml
│   │   ├── README.md
│   │   ├── scripts/sync_spec.py # 打包前同步 spec/、web/ 与 LICENSE
│   │   ├── src/codex_model_catalog/
│   │   └── tests/
│   └── typescript/              # npm 包 + Node / Workers / Vercel Edge
│       ├── package.json
│       ├── wrangler.toml
│       ├── vercel.json
│       ├── api/proxy.ts         # Vercel Edge 入口
│       ├── scripts/sync-spec.mjs
│       ├── src/
│       │   ├── core/            # config、convert、http、router
│       │   ├── adapters/        # node、worker、vercel
│       │   ├── generated/       # 同步生成文件（gitignored）
│       │   ├── core.ts          # 统一导出入口
│       │   └── homepage.ts
│       └── tests/
├── deploy/                      # 部署与后台守护模板
│   ├── config/                  # config.example.json、config.example.toml
│   └── service/                 # systemd unit 与 macOS launchd plist
├── scripts/
│   └── build_standalone.py
└── .github/workflows/           # CI 测试 + 自动发 PyPI / npm / GHCR / Worker / Vercel / Release
```

---

## 自动化发布（GitHub Actions）

仓库已包含以下 workflows：

- [`.github/workflows/ci.yml`](.github/workflows/ci.yml)：每次 push/PR 自动跑 Python 3.10–3.13 测试、JSON Schema 校验、单文件构建验证、Node 22/24 TypeScript 构建与共享 fixture 测试、Docker 构建检查。
- [`.github/workflows/release.yml`](.github/workflows/release.yml)：推送 `vX.Y.Z` tag 时自动校验版本号一致性，然后并行发布：
  1. **PyPI**（OIDC Trusted Publishing，免长期 Token）
  2. **npm**（OIDC Trusted Publishing + `--provenance`，也预留了 `NPM_TOKEN` 注释方案）
  3. **Docker (GHCR)**（`linux/amd64` + `linux/arm64` 多架构镜像，使用内置 `GITHUB_TOKEN`）
  4. **GitHub Release**（自动附带 wheel、sdist、单文件 `codexcat.py`、`SHA256SUMS.txt`）
- [`.github/workflows/deploy-worker.yml`](.github/workflows/deploy-worker.yml)：可选自动部署 Cloudflare Worker。
- [`.github/workflows/deploy-vercel.yml`](.github/workflows/deploy-vercel.yml)：可选自动部署 Vercel Edge。

首次启用前只需在外部平台做一次绑定：

1. **PyPI**：在 PyPI 项目设置（Publishing）中添加 Trusted Publisher，绑定 `borgle/codex-model-catalog`、workflow 文件名 `release.yml`、environment 名 `pypi`。
2. **npm**：在 npm 包设置中配置 Trusted Publisher（绑定 `borgle/codex-model-catalog`、`release.yml`、environment 名 `npm`），或按 workflow 注释配置 `NPM_TOKEN` secret。
3. **GitHub**：在仓库 Settings → Environments 中创建 `pypi` 和 `npm` 环境；GHCR 无需额外配置。
4. 发版时同步修改 `packages/python/pyproject.toml`、`packages/python/src/codex_model_catalog/__init__.py`、`packages/typescript/package.json` 的版本号，然后：

```bash
git tag v0.1.0
git push origin v0.1.0
```

---

## 开发与测试

```bash
# Python 测试
python3 -m unittest discover -s packages/python/tests -v

# 同步打包资产（本地开发可选；构建 sdist/wheel 前执行）
python3 packages/python/scripts/sync_spec.py

# 重新生成单文件版
python3 scripts/build_standalone.py

# TypeScript 构建与测试
cd packages/typescript && npm install && npm test
```

## License

[MIT](LICENSE)
