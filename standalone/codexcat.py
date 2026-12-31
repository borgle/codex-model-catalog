#!/usr/bin/env python3
"""
Standalone single-file build of codex-model-catalog (codexcat).
Generated from src/codex_model_catalog + spec data files by scripts/build_standalone.py.
Zero third-party dependencies. Runs on Python 3.10+ (TOML configs require 3.11+).
"""

from __future__ import annotations

__version__ = "0.1.3"

BUILTIN_CONFIG = {
  "$schema": "./providers.schema.json",
  "version": 1,
  "auth_headers": [
    "authorization",
    "x-api-key",
    "api-key",
    "x-goog-api-key",
    "x-opencode-org-id",
    "x-org-id"
  ],
  "defaults": {
    "timeout": 60,
    "cache_ttl": 300,
    "default_efforts": [
      "low",
      "high"
    ],
    "preferred_default_effort": "high",
    "shell_type": "shell_command",
    "apply_patch_tool_type": "freeform",
    "truncation_policy": {
      "mode": "bytes",
      "limit": 10000
    },
    "base_instructions_template": "You are a coding agent running in Codex using {name}. Follow the user's instructions carefully."
  },
  "providers": {
    "opencode-go": {
      "models_url": "https://opencode.ai/inference/go/v1/models"
    },
    "opencode": {
      "models_url": "https://opencode.ai/inference/v1/models"
    },
    "deepseek": {
      "models_url": "https://api.deepseek.com/v1/models"
    },
    "openrouter": {
      "models_url": "https://openrouter.ai/api/v1/models"
    },
    "moonshot": {
      "models_url": "https://api.moonshot.cn/v1/models",
      "aliases": [
        "kimi"
      ]
    },
    "zhipu": {
      "models_url": "https://open.bigmodel.cn/api/paas/v4/models",
      "aliases": [
        "glm"
      ]
    },
    "dashscope": {
      "models_url": "https://dashscope.aliyuncs.com/compatible-mode/v1/models",
      "aliases": [
        "qwen"
      ]
    },
    "minimax": {
      "models_url": "https://api.minimax.chat/v1/models"
    },
    "siliconflow": {
      "models_url": "https://api.siliconflow.cn/v1/models"
    },
    "together": {
      "models_url": "https://api.together.xyz/v1/models"
    },
    "groq": {
      "models_url": "https://api.groq.com/openai/v1/models"
    },
    "mistral": {
      "models_url": "https://api.mistral.ai/v1/models"
    },
    "xai": {
      "models_url": "https://api.x.ai/v1/models"
    },
    "fireworks": {
      "models_url": "https://api.fireworks.ai/inference/v1/models"
    },
    "openai": {
      "models_url": "https://api.openai.com/v1/models"
    },
    "borgle": {
      "models_url": "https://api.borgle.io/v1/models"
    }
  }
}

EMBEDDED_HOMEPAGE_TEMPLATE = '<!doctype html>\n<html lang="{{LANG}}" data-lang="{{LANG}}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta name="color-scheme" content="light dark">\n<meta name="description" content="{{DESCRIPTION}}">\n<meta name="robots" content="index,follow">\n<link rel="canonical" href="{{CANONICAL_URL}}">\n<link rel="alternate" hreflang="en" href="{{URL_EN}}">\n<link rel="alternate" hreflang="zh-CN" href="{{URL_ZH}}">\n<link rel="alternate" hreflang="x-default" href="{{URL_DEFAULT}}">\n<link rel="alternate" type="text/plain" title="llms.txt" href="/llms.txt">\n<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 32 32\'%3E%3Crect width=\'32\' height=\'32\' rx=\'8\' fill=\'%230b1a24\'/%3E%3Cpath d=\'M8.5 10.5l5 5.5-5 5.5\' fill=\'none\' stroke=\'%237e96ff\' stroke-width=\'2.2\' stroke-linecap=\'round\' stroke-linejoin=\'round\'/%3E%3Cpath d=\'M16.5 21.5h7\' fill=\'none\' stroke=\'%23ff6a2b\' stroke-width=\'2.2\' stroke-linecap=\'round\'/%3E%3C/svg%3E">\n<meta name="theme-color" content="#0b1a24">\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="codexcat">\n<meta property="og:title" content="{{TITLE}}">\n<meta property="og:description" content="{{DESCRIPTION}}">\n<meta property="og:url" content="{{CANONICAL_URL}}">\n<meta property="og:locale" content="{{OG_LOCALE}}">\n<meta property="og:locale:alternate" content="{{OG_LOCALE_ALT}}">\n<meta name="twitter:card" content="summary">\n<meta name="twitter:title" content="{{TITLE}}">\n<meta name="twitter:description" content="{{DESCRIPTION}}">\n<title>{{TITLE}}</title>\n<script type="application/ld+json">{{JSONLD}}</script>\n<style>\n:root {\n  --paper: #f2f5f7;\n  --surface: #ffffff;\n  --surface-2: #e8eef2;\n  --ink: #0b1b24;\n  --ink-2: #334a56;\n  --muted: #5b707c;\n  --line: #d3dfe5;\n  --line-strong: #b8c9d2;\n  --cobalt: #2342e8;\n  --cobalt-ink: #ffffff;\n  --cobalt-soft: #e6eaff;\n  --signal: #ff6a2b;\n  --ok: #0c8a5a;\n  --ok-soft: #ddf5ea;\n  --code-bg: #0b1a24;\n  --code-surface: #102633;\n  --code-ink: #e8f0f5;\n  --code-muted: #93abb8;\n  --code-line: #214252;\n  --hero-bg: #0b1a24;\n  --hero-ink: #f4f8fa;\n  --hero-muted: #9ab0bc;\n  --hero-line: rgba(154, 176, 188, 0.16);\n  --radius: 16px;\n  --radius-sm: 10px;\n  --shadow: 0 18px 50px rgba(8, 25, 35, 0.1);\n  --font-sans: system-ui, -apple-system, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;\n  --font-mono: ui-monospace, "Cascadia Code", "SF Mono", Consolas, "Liberation Mono", monospace;\n}\n@media (prefers-color-scheme: dark) {\n  :root {\n    --paper: #08141b;\n    --surface: #0e1f29;\n    --surface-2: #132a36;\n    --ink: #eaf2f6;\n    --ink-2: #b9cbd5;\n    --muted: #8fa6b3;\n    --line: #213b49;\n    --line-strong: #2e4f60;\n    --cobalt: #7e96ff;\n    --cobalt-ink: #08141b;\n    --cobalt-soft: #172845;\n    --signal: #ff8a55;\n    --ok: #4ad28f;\n    --ok-soft: #103327;\n    --shadow: 0 18px 50px rgba(0, 0, 0, 0.35);\n  }\n}\n* { box-sizing: border-box; }\nhtml { scroll-behavior: smooth; }\nbody {\n  margin: 0;\n  background: var(--paper);\n  color: var(--ink);\n  font: 16px/1.65 var(--font-sans);\n  -webkit-font-smoothing: antialiased;\n}\na { color: var(--cobalt); text-underline-offset: 0.18em; }\na:focus-visible, button:focus-visible, select:focus-visible, input:focus-visible, summary:focus-visible {\n  outline: 3px solid var(--signal);\n  outline-offset: 2px;\n}\n::selection { background: var(--cobalt); color: var(--cobalt-ink); }\n.sr-only {\n  position: absolute;\n  width: 1px;\n  height: 1px;\n  margin: -1px;\n  padding: 0;\n  overflow: hidden;\n  clip: rect(0 0 0 0);\n  white-space: nowrap;\n  border: 0;\n}\n.skip {\n  position: absolute;\n  left: -9999px;\n  top: 0;\n  z-index: 20;\n  background: var(--surface);\n  color: var(--ink);\n  padding: 0.55rem 0.9rem;\n  border-radius: 0 0 8px 0;\n}\n.skip:focus { left: 0; }\n\n.wrap { width: min(1160px, calc(100% - 40px)); margin: 0 auto; }\n@media (max-width: 640px) { .wrap { width: calc(100% - 28px); } }\n\n/* Top bar */\n.topbar {\n  position: sticky;\n  top: 0;\n  z-index: 10;\n  background: color-mix(in srgb, var(--paper) 88%, transparent);\n  backdrop-filter: blur(10px);\n  border-bottom: 1px solid var(--line);\n}\n.topbar-inner {\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  gap: 16px;\n  min-height: 64px;\n  flex-wrap: wrap;\n  padding: 10px 0;\n}\n.brand {\n  display: inline-flex;\n  align-items: center;\n  gap: 10px;\n  color: var(--ink);\n  text-decoration: none;\n  font: 700 1.05rem/1 var(--font-mono);\n  letter-spacing: -0.01em;\n}\n.brand svg { display: block; }\n.brand small {\n  font: 500 0.78rem/1 var(--font-sans);\n  color: var(--muted);\n  letter-spacing: 0;\n}\n.topnav { display: flex; align-items: center; gap: 18px; font-size: 0.9rem; flex-wrap: wrap; }\n.topnav a { text-decoration: none; color: var(--ink-2); }\n.topnav a:hover { color: var(--cobalt); }\n.langs { display: inline-flex; align-items: center; gap: 6px; color: var(--muted); }\n.langs a { color: var(--muted); padding: 2px 2px; }\nhtml[data-lang="zh"] a[data-lang-link="zh"],\nhtml[data-lang="en"] a[data-lang-link="en"] {\n  color: var(--ink);\n  font-weight: 700;\n  box-shadow: inset 0 -2px 0 var(--signal);\n}\nhtml[data-lang="zh"] [data-locale="en"],\nhtml[data-lang="en"] [data-locale="zh"] { display: none; }\n\n/* Hero */\n.hero {\n  position: relative;\n  overflow: hidden;\n  color: var(--hero-ink);\n  background-color: var(--hero-bg);\n  background-image:\n    radial-gradient(ellipse 60% 70% at 88% 0%, rgba(255, 106, 43, 0.2), transparent 60%),\n    radial-gradient(ellipse 50% 60% at 0% 100%, rgba(35, 66, 232, 0.24), transparent 60%),\n    linear-gradient(var(--hero-line) 1px, transparent 1px),\n    linear-gradient(90deg, var(--hero-line) 1px, transparent 1px);\n  background-size: auto, auto, 48px 48px, 48px 48px;\n}\n.hero-inner { padding: clamp(44px, 6vw, 84px) 0 clamp(32px, 4vw, 48px); }\n.hero-grid {\n  display: grid;\n  grid-template-columns: minmax(0, 1.12fr) minmax(320px, 0.88fr);\n  gap: clamp(28px, 5vw, 64px);\n  align-items: center;\n}\n.hero-status {\n  display: inline-flex;\n  align-items: center;\n  gap: 9px;\n  margin: 0 0 22px;\n  padding: 5px 12px 5px 10px;\n  border: 1px solid rgba(154, 176, 188, 0.28);\n  border-radius: 999px;\n  background: rgba(255, 255, 255, 0.05);\n  font: 500 0.78rem/1.2 var(--font-mono);\n  color: var(--hero-muted);\n  letter-spacing: 0.01em;\n}\n.hero-status .dot {\n  width: 8px;\n  height: 8px;\n  border-radius: 50%;\n  background: #4ad28f;\n  box-shadow: 0 0 0 4px rgba(74, 210, 143, 0.16);\n}\n.hero h1 {\n  margin: 0 0 18px;\n  font: 750 clamp(2.1rem, 4.6vw, 3.55rem) / 1.12 var(--font-sans);\n  letter-spacing: -0.025em;\n  text-wrap: balance;\n  color: var(--hero-ink);\n}\n.hero-lede {\n  max-width: 52ch;\n  margin: 0;\n  color: var(--hero-muted);\n  font-size: clamp(0.98rem, 1.2vw, 1.08rem);\n  line-height: 1.75;\n}\n.nowrap { white-space: nowrap; }\n.hero-lede code {\n  font: 0.88em var(--font-mono);\n  color: var(--hero-ink);\n  background: rgba(255, 255, 255, 0.08);\n  border: 1px solid rgba(154, 176, 188, 0.2);\n  border-radius: 5px;\n  padding: 0.08em 0.36em;\n}\n.hero-card {\n  min-width: 0;\n  padding: 20px 20px 18px;\n  border: 1px solid rgba(154, 176, 188, 0.26);\n  border-radius: var(--radius);\n  background: rgba(16, 38, 51, 0.82);\n  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.28);\n  backdrop-filter: blur(8px);\n}\n.hero-card-head {\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  gap: 10px;\n  margin-bottom: 14px;\n  color: var(--hero-muted);\n  font: 600 0.76rem/1.2 var(--font-mono);\n}\n.hero-card-head span:last-child { color: #4ad28f; }\n.endpoint-box {\n  display: flex;\n  align-items: stretch;\n  gap: 0;\n  margin-bottom: 14px;\n  border: 1px solid var(--code-line);\n  border-radius: var(--radius-sm);\n  background: var(--code-bg);\n  overflow: hidden;\n}\n.endpoint-box code {\n  flex: 1;\n  min-width: 0;\n  padding: 11px 13px;\n  font: 500 0.84rem/1.5 var(--font-mono);\n  color: var(--code-ink);\n  overflow-wrap: anywhere;\n  word-break: break-word;\n}\n.copy {\n  flex: none;\n  display: inline-flex;\n  align-items: center;\n  justify-content: center;\n  border: 1px solid var(--code-line);\n  border-radius: 6px;\n  background: transparent;\n  color: var(--code-ink);\n  font: 600 0.72rem/1 var(--font-sans);\n  padding: 0.36rem 0.6rem;\n  cursor: pointer;\n  white-space: nowrap;\n}\n.copy:hover { background: rgba(255, 255, 255, 0.09); border-color: #3a6478; }\n.endpoint-box .copy { border: 0; border-left: 1px solid var(--code-line); border-radius: 0; }\n.endpoint-box .copy:hover { background: rgba(255, 255, 255, 0.08); }\n.hero-stats {\n  display: grid;\n  grid-template-columns: 1fr 1fr;\n  gap: 1px;\n  margin: 0 0 14px;\n  border: 1px solid rgba(154, 176, 188, 0.18);\n  border-radius: var(--radius-sm);\n  background: rgba(154, 176, 188, 0.18);\n  overflow: hidden;\n}\n.hero-stats div { padding: 10px 12px; background: rgba(11, 26, 36, 0.55); min-width: 0; }\n.hero-stats dt { margin: 0 0 3px; font-size: 0.72rem; color: var(--hero-muted); }\n.hero-stats dd { margin: 0; font: 600 0.86rem/1.4 var(--font-mono); color: var(--hero-ink); overflow-wrap: anywhere; }\n.hero-links { display: flex; flex-wrap: wrap; gap: 6px 14px; margin: 0; font-size: 0.78rem; color: var(--hero-muted); }\n.hero-links a { color: #a9c2ff; text-decoration: none; }\n.hero-links a:hover { text-decoration: underline; }\n\n/* Flow strip inside hero */\n.flow {\n  display: flex;\n  align-items: center;\n  gap: 14px;\n  margin-top: clamp(32px, 4vw, 46px);\n  padding-top: 24px;\n  border-top: 1px solid rgba(154, 176, 188, 0.18);\n}\n.flow-node {\n  display: flex;\n  align-items: center;\n  gap: 10px;\n  min-width: 0;\n  padding: 10px 13px;\n  border: 1px solid rgba(154, 176, 188, 0.22);\n  border-radius: var(--radius-sm);\n  background: rgba(255, 255, 255, 0.04);\n}\n.flow-node svg { flex: none; opacity: 0.9; }\n.flow-node strong { display: block; font: 600 0.84rem/1.25 var(--font-mono); color: var(--hero-ink); white-space: nowrap; }\n.flow-node span { display: block; font-size: 0.76rem; line-height: 1.35; color: var(--hero-muted); }\n.flow-node--hot { border-color: rgba(255, 106, 43, 0.55); background: rgba(255, 106, 43, 0.09); }\n.flow-node--hot strong { color: #ffb796; }\n.flow-arrow {\n  flex: 1;\n  height: 0;\n  min-width: 24px;\n  border-top: 1px dashed rgba(154, 176, 188, 0.4);\n  position: relative;\n}\n.flow-arrow::after {\n  content: "";\n  position: absolute;\n  right: 0;\n  top: -4px;\n  width: 7px;\n  height: 7px;\n  border-top: 1px solid rgba(154, 176, 188, 0.6);\n  border-right: 1px solid rgba(154, 176, 188, 0.6);\n  transform: rotate(45deg);\n}\n\n/* Main sections */\nmain { padding-bottom: 72px; }\n.section { padding: clamp(44px, 6vw, 76px) 0 0; }\n.section-head { margin-bottom: 24px; }\n.section-head--split {\n  display: flex;\n  align-items: flex-end;\n  justify-content: space-between;\n  gap: 18px 28px;\n  flex-wrap: wrap;\n}\n.section h2 {\n  margin: 0 0 8px;\n  font: 750 clamp(1.45rem, 2.6vw, 2rem) / 1.2 var(--font-sans);\n  letter-spacing: -0.02em;\n  color: var(--ink);\n}\n.section-lede { max-width: 62ch; margin: 0; color: var(--muted); font-size: 0.95rem; }\n\n/* Runbook / steps */\n.control-bar {\n  display: flex;\n  align-items: center;\n  gap: 12px 18px;\n  flex-wrap: wrap;\n  padding: 14px 16px;\n  margin-bottom: 26px;\n  border: 1px solid var(--line);\n  border-radius: var(--radius);\n  background: var(--surface);\n  box-shadow: var(--shadow);\n}\n.picker { display: inline-flex; align-items: center; gap: 10px; font-size: 0.85rem; color: var(--muted); }\n.picker select {\n  min-width: 12rem;\n  max-width: 100%;\n  padding: 9px 32px 9px 12px;\n  border: 1px solid var(--line-strong);\n  border-radius: var(--radius-sm);\n  background: var(--surface) url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'12\' height=\'8\' viewBox=\'0 0 12 8\'%3E%3Cpath d=\'M1 1l5 5 5-5\' fill=\'none\' stroke=\'%235b707c\' stroke-width=\'1.5\'/%3E%3C/svg%3E") no-repeat right 11px center;\n  color: var(--ink);\n  font: 600 0.88rem/1.2 var(--font-mono);\n  appearance: none;\n  cursor: pointer;\n}\n.meta-chips { display: flex; flex-wrap: wrap; gap: 8px; min-width: 0; }\n.chip {\n  display: inline-flex;\n  align-items: center;\n  gap: 6px;\n  min-width: 0;\n  padding: 4px 9px;\n  border-radius: 999px;\n  background: var(--surface-2);\n  border: 1px solid var(--line);\n  font-size: 0.74rem;\n  color: var(--muted);\n}\n.chip code {\n  font: 600 0.74rem/1.3 var(--font-mono);\n  color: var(--ink-2);\n  overflow-wrap: anywhere;\n  background: none;\n  border: 0;\n  padding: 0;\n}\n.control-hint { margin: 0 0 0 auto; font-size: 0.78rem; color: var(--muted); }\n.steps {\n  list-style: none;\n  counter-reset: step;\n  display: grid;\n  gap: 34px;\n  margin: 0;\n  padding: 0;\n}\n.steps > li {\n  counter-increment: step;\n  display: grid;\n  grid-template-columns: 40px minmax(0, 1fr);\n  gap: 0 18px;\n  position: relative;\n}\n.steps > li::before {\n  content: counter(step);\n  grid-column: 1;\n  width: 36px;\n  height: 36px;\n  display: grid;\n  place-items: center;\n  border: 1px solid var(--line-strong);\n  border-radius: 50%;\n  background: var(--surface);\n  color: var(--cobalt);\n  font: 700 0.86rem/1 var(--font-mono);\n  position: relative;\n  z-index: 1;\n  box-shadow: 0 0 0 4px var(--paper);\n}\n.steps > li:not(:last-child)::after {\n  content: "";\n  position: absolute;\n  left: 18px;\n  top: 36px;\n  bottom: -34px;\n  width: 1px;\n  background: var(--line-strong);\n}\n.step-body { grid-column: 2; min-width: 0; padding-top: 3px; }\n.step-body h3 { margin: 0 0 8px; font: 700 1.08rem/1.35 var(--font-sans); color: var(--ink); }\n.step-body p { margin: 0 0 4px; max-width: 68ch; color: var(--ink-2); font-size: 0.94rem; }\n.step-body p code, .step-body li code {\n  font: 0.86em var(--font-mono);\n  color: var(--ink);\n  background: var(--surface-2);\n  border: 1px solid var(--line);\n  border-radius: 5px;\n  padding: 0.06em 0.32em;\n}\n.stack { display: grid; gap: 12px; }\n\n/* Code cards */\n.code-card {\n  margin: 14px 0 0;\n  border: 1px solid #1c3a4a;\n  border-radius: var(--radius-sm);\n  background: var(--code-bg);\n  box-shadow: 0 14px 34px rgba(7, 22, 31, 0.16);\n  overflow: hidden;\n}\n.code-head {\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  gap: 10px;\n  padding: 8px 10px 8px 14px;\n  background: var(--code-surface);\n  border-bottom: 1px solid var(--code-line);\n}\n.code-title { font: 500 0.74rem/1.3 var(--font-mono); color: var(--code-muted); overflow-wrap: anywhere; }\n.code-card pre {\n  margin: 0;\n  padding: 15px 18px 17px;\n  overflow-x: auto;\n  font: 0.86rem/1.7 var(--font-mono);\n  color: var(--code-ink);\n  tab-size: 2;\n}\n.code-card pre code {\n  padding: 0;\n  border: 0;\n  background: none;\n  font: inherit;\n  color: inherit;\n  white-space: pre;\n}\n.code-card .code-comment { color: var(--code-muted); }\n.code-card .copy { border-color: var(--code-line); color: var(--code-ink); background: rgba(255, 255, 255, 0.04); }\n.code-card .copy:hover { background: rgba(255, 255, 255, 0.1); }\n\n/* Offline details */\n.offline {\n  margin: 30px 0 0 58px;\n  border: 1px solid var(--line);\n  border-radius: var(--radius);\n  background: var(--surface);\n  overflow: hidden;\n}\n.offline summary {\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  gap: 10px 16px;\n  flex-wrap: wrap;\n  padding: 14px 18px;\n  cursor: pointer;\n  list-style: none;\n  font-weight: 650;\n  font-size: 0.92rem;\n  color: var(--ink);\n}\n.offline summary::-webkit-details-marker { display: none; }\n.offline summary::before {\n  content: "+";\n  display: inline-grid;\n  place-items: center;\n  width: 22px;\n  height: 22px;\n  margin-right: 10px;\n  border: 1px solid var(--line-strong);\n  border-radius: 6px;\n  font: 600 0.9rem/1 var(--font-mono);\n  color: var(--cobalt);\n}\n.offline[open] summary::before { content: "−"; }\n.offline summary .offline-title { flex: 1; }\n.offline summary .offline-hint { font-weight: 400; font-size: 0.78rem; color: var(--muted); }\n.offline-body { padding: 0 18px 18px; border-top: 1px solid var(--line); }\n.offline-body p { margin: 14px 0 0; color: var(--ink-2); font-size: 0.9rem; }\n.offline-body p code {\n  font: 0.86em var(--font-mono);\n  background: var(--surface-2);\n  border: 1px solid var(--line);\n  border-radius: 5px;\n  padding: 0.06em 0.32em;\n}\n\n/* Provider catalog */\n.filter-wrap { display: inline-flex; }\n.filter {\n  width: min(260px, 70vw);\n  padding: 9px 12px;\n  border: 1px solid var(--line-strong);\n  border-radius: var(--radius-sm);\n  background: var(--surface);\n  color: var(--ink);\n  font: 0.86rem/1.2 var(--font-sans);\n}\n.filter::placeholder { color: var(--muted); }\n.providers {\n  list-style: none;\n  display: grid;\n  grid-template-columns: repeat(2, minmax(0, 1fr));\n  gap: 8px;\n  margin: 0;\n  padding: 0;\n}\n.providers li {\n  display: grid;\n  grid-template-columns: minmax(0, auto) minmax(0, 1fr);\n  grid-template-areas: "name route" "alias route";\n  align-items: center;\n  gap: 2px 12px;\n  min-width: 0;\n  padding: 10px 13px;\n  border: 1px solid var(--line);\n  border-radius: var(--radius-sm);\n  background: var(--surface);\n  cursor: pointer;\n  transition: border-color 120ms ease, background-color 120ms ease;\n}\n.providers li:hover { border-color: var(--line-strong); }\n.providers li.is-selected { border-color: var(--cobalt); background: var(--cobalt-soft); }\n.providers li[hidden] { display: none; }\n.providers code {\n  grid-area: name;\n  font: 650 0.86rem/1.3 var(--font-mono);\n  color: var(--ink);\n  background: none;\n  border: 0;\n  padding: 0;\n}\n.providers .alias { grid-area: alias; font-size: 0.72rem; color: var(--muted); }\n.providers .alias:empty { display: none; }\n.providers .route {\n  grid-area: route;\n  font: 0.72rem/1.4 var(--font-mono);\n  color: var(--muted);\n  overflow-wrap: anywhere;\n  text-align: right;\n}\n\n/* Panels & tables */\n.panel {\n  border: 1px solid var(--line);\n  border-radius: var(--radius);\n  background: var(--surface);\n  overflow: hidden;\n}\n.panel-head {\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  gap: 10px;\n  padding: 12px 16px;\n  border-bottom: 1px solid var(--line);\n  background: var(--surface-2);\n  font: 650 0.82rem/1.3 var(--font-mono);\n  color: var(--ink-2);\n}\n.table-wrap { overflow-x: auto; }\ntable { width: 100%; border-collapse: collapse; font-size: 0.88rem; }\nth, td { text-align: left; padding: 10px 14px; border-bottom: 1px solid var(--line); vertical-align: top; }\ntr:last-child td { border-bottom: 0; }\nth { font-size: 0.74rem; font-weight: 650; color: var(--muted); background: var(--surface-2); white-space: nowrap; }\ntd:first-child code { white-space: nowrap; }\ntd code, .ref-note code, .trust-list code {\n  font: 0.86em var(--font-mono);\n  background: var(--surface-2);\n  border: 1px solid var(--line);\n  border-radius: 5px;\n  padding: 0.05em 0.32em;\n}\n.ref-grid {\n  display: grid;\n  grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr);\n  gap: 20px;\n  align-items: start;\n}\n.ref-side { display: grid; gap: 14px; min-width: 0; }\n.ref-side .code-card { margin: 0; }\n.ref-side h3 { margin: 0; font: 650 0.9rem/1.3 var(--font-sans); color: var(--ink-2); }\n\n/* Deploy & trust */\n.deploy-grid {\n  display: grid;\n  grid-template-columns: repeat(3, minmax(0, 1fr));\n  gap: 14px;\n}\n.deploy-card {\n  display: flex;\n  flex-direction: column;\n  gap: 12px;\n  min-width: 0;\n  padding: 16px;\n  border: 1px solid var(--line);\n  border-radius: var(--radius);\n  background: var(--surface);\n}\n.deploy-card h3 { margin: 0; display: flex; align-items: center; gap: 9px; font: 700 0.95rem/1.3 var(--font-sans); }\n.deploy-badge {\n  display: inline-grid;\n  place-items: center;\n  width: 30px;\n  height: 30px;\n  border-radius: 8px;\n  background: var(--cobalt-soft);\n  color: var(--cobalt);\n  font: 700 0.7rem/1 var(--font-mono);\n}\n.deploy-card .code-card { margin: 0; }\n.deploy-card .code-card pre code { white-space: pre-wrap; overflow-wrap: anywhere; }\n.deploy-note { margin: 0; color: var(--muted); font-size: 0.82rem; }\n.deploy-note code { overflow-wrap: anywhere; }\n.deploy-more { margin: 14px 0 0; color: var(--muted); font-size: 0.86rem; }\n.deploy-more code { font: 0.86em var(--font-mono); color: var(--ink-2); background: var(--surface-2); border: 1px solid var(--line); border-radius: 5px; padding: 0.05em 0.32em; }\n.trust-list {\n  list-style: none;\n  display: grid;\n  grid-template-columns: repeat(2, minmax(0, 1fr));\n  gap: 10px 28px;\n  margin: 0;\n  padding: 0;\n}\n.trust-list li {\n  position: relative;\n  padding: 0 0 0 20px;\n  color: var(--ink-2);\n  font-size: 0.9rem;\n  line-height: 1.65;\n}\n.trust-list li::before {\n  content: "";\n  position: absolute;\n  left: 2px;\n  top: 0.62em;\n  width: 7px;\n  height: 7px;\n  border-radius: 2px;\n  background: var(--cobalt);\n  transform: rotate(45deg);\n}\n.trust-list strong { color: var(--ink); }\n.faq-list {\n  display: grid;\n  grid-template-columns: repeat(2, minmax(0, 1fr));\n  gap: 14px;\n}\n.faq-item {\n  padding: 16px 18px;\n  border: 1px solid var(--line);\n  border-radius: var(--radius);\n  background: var(--surface);\n  min-width: 0;\n}\n.faq-item h3 { margin: 0 0 6px; font: 650 0.95rem/1.4 var(--font-sans); color: var(--ink); }\n.faq-item p { margin: 0; color: var(--ink-2); font-size: 0.88rem; line-height: 1.65; overflow-wrap: anywhere; }\n.faq-item code {\n  font: 0.85em var(--font-mono);\n  background: var(--surface-2);\n  border: 1px solid var(--line);\n  border-radius: 5px;\n  padding: 0.05em 0.3em;\n}\n\n/* Footer */\nfooter { border-top: 1px solid var(--line); background: var(--surface); }\n.footer-inner {\n  display: flex;\n  align-items: center;\n  justify-content: space-between;\n  gap: 12px 24px;\n  flex-wrap: wrap;\n  padding: 22px 0;\n  font-size: 0.82rem;\n  color: var(--muted);\n}\n.footer-inner nav { display: flex; flex-wrap: wrap; gap: 8px 16px; }\n.footer-inner a { color: var(--ink-2); text-decoration: none; }\n.footer-inner a:hover { color: var(--cobalt); text-decoration: underline; }\n\n@media (max-width: 960px) {\n  .hero-grid { grid-template-columns: 1fr; }\n  .hero-card { max-width: 560px; }\n  .ref-grid { grid-template-columns: 1fr; }\n  .deploy-grid { grid-template-columns: 1fr; }\n}\n@media (max-width: 720px) {\n  .flow { flex-direction: column; align-items: stretch; gap: 8px; }\n  .flow-node { width: 100%; }\n  .flow-arrow { width: 1px; height: 16px; min-width: 0; margin-left: 24px; border-top: 0; border-left: 1px dashed rgba(154, 176, 188, 0.45); }\n  .flow-arrow::after { right: auto; left: -4px; top: auto; bottom: 0; transform: rotate(135deg); }\n  .providers { grid-template-columns: 1fr; }\n  .trust-list { grid-template-columns: 1fr; }\n  .faq-list { grid-template-columns: 1fr; }\n  .offline { margin-left: 0; }\n  .control-hint { margin-left: 0; flex-basis: 100%; }\n}\n@media (max-width: 640px) {\n  .steps > li { grid-template-columns: 32px minmax(0, 1fr); gap: 0 12px; }\n  .steps > li::before { width: 30px; height: 30px; font-size: 0.78rem; }\n  .steps > li::after { left: 15px; top: 30px; }\n  .code-card pre code { white-space: pre-wrap; overflow-wrap: anywhere; }\n  .hero-stats { grid-template-columns: 1fr; }\n  .providers li { grid-template-columns: 1fr; grid-template-areas: "name" "alias" "route"; }\n  .providers .route { text-align: left; }\n}\n@media (prefers-reduced-motion: reduce) {\n  * { scroll-behavior: auto !important; transition: none !important; animation: none !important; }\n}\n</style>\n</head>\n<body>\n<a class="skip" href="#main">跳到正文 / Skip to content</a>\n<header class="topbar">\n  <div class="wrap topbar-inner">\n    <a class="brand" href="/">\n      <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">\n        <rect width="32" height="32" rx="8" fill="#0b1a24"/>\n        <path d="M8.5 10.5l5 5.5-5 5.5" fill="none" stroke="#7e96ff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>\n        <path d="M16.5 21.5h7" fill="none" stroke="#ff6a2b" stroke-width="2.2" stroke-linecap="round"/>\n      </svg>\n      codexcat <small>codex-model-catalog</small>\n    </a>\n    <nav class="topnav" aria-label="Site">\n      <span class="langs"><a href="?lang=zh" data-lang-link="zh" lang="zh-CN">中文</a><span aria-hidden="true">/</span><a href="?lang=en" data-lang-link="en" lang="en">English</a></span>\n      <a href="https://github.com/borgle/codex-model-catalog" rel="noopener">GitHub</a>\n      <a href="https://github.com/borgle/codex-model-catalog/issues" rel="noopener">Issues</a>\n    </nav>\n  </div>\n</header>\n\n<main id="main">\n\n<section data-locale="zh" lang="zh-CN">\n  <div class="hero">\n    <div class="wrap hero-inner">\n      <div class="hero-grid">\n        <div>\n          <p class="hero-status"><span class="dot" aria-hidden="true"></span>HTTP 服务运行中</p>\n          <h1>把 OpenAI <span class="nowrap">兼容的&nbsp;/models</span> <span class="nowrap">变成</span> Codex 模型目录</h1>\n          <p class="hero-lede"><code>codexcat</code> 是一个可自行部署、零运行时依赖的转换服务。Codex 启动时按 <code>model_catalog_url</code> 请求本服务，本服务带上你的密钥转发上游 <code>/models</code>，并实时转换成 Codex 能读的目录 JSON。</p>\n        </div>\n        <aside class="hero-card" aria-label="当前服务状态">\n          <div class="hero-card-head"><span>当前服务</span><span>● 运行中</span></div>\n          <div class="endpoint-box">\n            <code>{{BASE_URL}}</code>\n            <button class="copy" type="button">复制</button>\n          </div>\n          <dl class="hero-stats">\n            <div><dt>默认 provider</dt><dd>{{DEFAULT_PROVIDER}}</dd></div>\n            <div><dt>可用路由</dt><dd>{{PROVIDERS_COUNT}}</dd></div>\n          </dl>\n          <dl class="hero-stats" style="grid-template-columns:1fr">\n            <div><dt>默认端点</dt><dd>{{DEFAULT_ENDPOINT}}</dd></div>\n          </dl>\n          <p class="hero-links"><a href="/providers">/providers</a>（上游地址） · <a href="/health">/health</a>（健康检查 JSON）</p>\n        </aside>\n      </div>\n      <div class="flow" aria-label="请求流程">\n        <div class="flow-node">\n          <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="4" width="19" height="16" rx="3" fill="none" stroke="#9ab0bc" stroke-width="1.5"/><path d="M7 9.5l3 2.5-3 2.5M12.5 15H17" fill="none" stroke="#7e96ff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>\n          <div><strong>Codex CLI</strong><span>带 API Key 请求目录</span></div>\n        </div>\n        <div class="flow-arrow" aria-hidden="true"></div>\n        <div class="flow-node flow-node--hot">\n          <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10" fill="none" stroke="#ffb796" stroke-width="1.6" stroke-linecap="round"/><circle cx="19" cy="17" r="2" fill="#ff6a2b"/></svg>\n          <div><strong>codexcat</strong><span>转发 /models 并转换目录</span></div>\n        </div>\n        <div class="flow-arrow" aria-hidden="true"></div>\n        <div class="flow-node">\n          <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 18a4 4 0 010-8 5.5 5.5 0 0110.4-1.5A3.5 3.5 0 0118 18H7z" fill="none" stroke="#9ab0bc" stroke-width="1.5" stroke-linejoin="round"/></svg>\n          <div><strong>上游 provider</strong><span>OpenAI 兼容 /models</span></div>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <div class="wrap">\n    <section class="section" aria-labelledby="zh-runbook">\n      <div class="section-head">\n        <h2 id="zh-runbook">三步接入 Codex</h2>\n        <p class="section-lede">先在 <code>~/.codex/config.toml</code> 把目录地址指向本服务，再设置 API Key 并启动 Codex。下方示例会跟随所选 provider 同步更新。</p>\n      </div>\n      <div class="control-bar">\n        <label class="picker">示例 provider <select data-provider-select>{{PROVIDER_OPTIONS}}</select></label>\n        <div class="meta-chips">\n          <span class="chip">base_url <code data-provider-base-url>{{EXAMPLE_BASE_URL}}</code></span>\n          <span class="chip">env_key <code data-provider-env-key>{{EXAMPLE_ENV_KEY}}</code></span>\n        </div>\n        <p class="control-hint">切换后下方配置与命令同步更新</p>\n      </div>\n      <ol class="steps">\n        <li>\n          <div class="step-body">\n            <h3>把 Codex 的模型目录地址指向本服务</h3>\n            <p>在 <code>~/.codex/config.toml</code> 中配置该 provider：<code>base_url</code> 仍指向真实上游，<code>env_key</code> 是保存 API Key 的环境变量名，<code>model_catalog_url</code> 指向本服务的 <code>/<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>/v1/models</code>。Codex 会用同一把 API Key 请求这里，由本服务转发上游并返回转换后的目录。<code>model</code> 请换成该 provider 支持的模型 slug。</p>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">~/.codex/config.toml</span><button class="copy" type="button">复制</button></figcaption>\n              <pre><code>model = "your-model"\nmodel_provider = "<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>"\n\n[model_providers.<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>]\nname = "<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>"\nbase_url = "<span data-provider-base-url>{{EXAMPLE_BASE_URL}}</span>"\nenv_key = "<span data-provider-env-key>{{EXAMPLE_ENV_KEY}}</span>"\nmodel_catalog_url = "{{BASE_URL}}/<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>/v1/models"</code></pre>\n            </figure>\n          </div>\n        </li>\n        <li>\n          <div class="step-body">\n            <h3>设置 API Key 环境变量并启动 Codex</h3>\n            <p>把上游 API Key 放进 <code data-provider-env-key>{{EXAMPLE_ENV_KEY}}</code>，然后重新启动 <code>codex</code>；启动时它会自动请求上面的 <code>model_catalog_url</code>。</p>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">复制</button></figcaption>\n              <pre><code>export <span data-provider-env-key>{{EXAMPLE_ENV_KEY}}</span>="sk-..."\ncodex</code></pre>\n            </figure>\n          </div>\n        </li>\n        <li>\n          <div class="step-body">\n            <h3>验证服务返回的目录</h3>\n            <p>手动请求一次，确认 Codex 会拿到什么。模型目录默认缓存 <code>300</code> 秒（<code>MODELS_CACHE_TTL</code>）；想立即刷新可把缓存 TTL 设为 <code>0</code> 或等待过期后再请求。</p>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">curl</span><button class="copy" type="button">复制</button></figcaption>\n              <pre><code>curl -H "Authorization: Bearer $<span data-provider-env-key>{{EXAMPLE_ENV_KEY}}</span>" \\\n  "{{BASE_URL}}/<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>/v1/models"</code></pre>\n            </figure>\n          </div>\n        </li>\n      </ol>\n      <details class="offline">\n        <summary><span class="offline-title">补充：离线生成（可选）</span><span class="offline-hint">不运行 HTTP 服务时</span></summary>\n        <div class="offline-body">\n          <p>如果不想常驻 HTTP 服务，也可以在本机直接生成静态模型目录，并在 <code>~/.codex/config.toml</code> 用 <code>model_catalog_json</code> 指向该文件：</p>\n          <div class="stack">\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">复制</button></figcaption>\n              <pre><code>codexcat fetch --provider <span data-provider-token>{{EXAMPLE_PROVIDER}}</span> --api-key-env <span data-provider-env-key>{{EXAMPLE_ENV_KEY}}</span> -o ~/.codex/models.json</code></pre>\n            </figure>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">~/.codex/config.toml</span><button class="copy" type="button">复制</button></figcaption>\n              <pre><code>model_catalog_json = "/absolute/path/to/.codex/models.json"</code></pre>\n            </figure>\n          </div>\n        </div>\n      </details>\n    </section>\n\n    <section class="section provider-catalog" aria-labelledby="zh-providers">\n      <div class="section-head section-head--split">\n        <div>\n          <h2 id="zh-providers">可用 provider</h2>\n          <p class="section-lede">内置与自定义 provider 共 {{PROVIDERS_COUNT}} 条路由（含别名）。点击任意一项可切换上方示例；也可按名称或别名筛选。</p>\n        </div>\n        <label class="filter-wrap"><span class="sr-only">筛选 provider</span><input class="filter" type="search" data-provider-filter placeholder="筛选 provider…" autocomplete="off"></label>\n      </div>\n      <ul class="providers">{{PROVIDER_LIST}}</ul>\n    </section>\n\n    <section class="section" aria-labelledby="zh-config">\n      <div class="section-head">\n        <h2 id="zh-config">配置参考</h2>\n        <p class="section-lede">优先级：<code>CLI 参数</code> &gt; <code>环境变量</code> &gt; <code>配置文件 (.json / .toml)</code> &gt; 内置 providers。</p>\n      </div>\n      <div class="ref-grid">\n        <div class="panel">\n          <div class="panel-head">环境变量</div>\n          <div class="table-wrap">\n            <table>\n              <thead><tr><th>变量</th><th>默认值</th><th>说明</th></tr></thead>\n              <tbody>\n                <tr><td><code>LISTEN_HOST</code></td><td><code>127.0.0.1</code></td><td>监听地址（Docker 镜像内为 <code>0.0.0.0</code>）</td></tr>\n                <tr><td><code>LISTEN_PORT</code></td><td><code>8787</code></td><td>监听端口</td></tr>\n                <tr><td><code>CONFIG_PATH</code></td><td>—</td><td>自定义 JSON / TOML 配置文件路径（TOML 需 Python 3.11+）</td></tr>\n                <tr><td><code>DEFAULT_PROVIDER</code></td><td>—</td><td>配置后可直接访问 <code>/v1/models</code></td></tr>\n                <tr><td><code>MODELS_CACHE_TTL</code></td><td><code>300</code></td><td>内存缓存 TTL（秒），<code>0</code> 表示禁用</td></tr>\n                <tr><td><code>CORS_ORIGIN</code></td><td>—</td><td>可选 <code>Access-Control-Allow-Origin</code></td></tr>\n                <tr><td><code>DEBUG</code></td><td><code>false</code></td><td>为 true 时在 500 响应中附带堆栈</td></tr>\n                <tr><td><code>PROVIDER_&lt;ID&gt;_MODELS_URL</code></td><td>—</td><td>新增或覆盖 provider 的上游 <code>/models</code> 地址</td></tr>\n              </tbody>\n            </table>\n          </div>\n        </div>\n        <div class="ref-side">\n          <div>\n            <h3>自定义 provider 配置示例</h3>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">config.json</span><button class="copy" type="button">复制</button></figcaption>\n              <pre><code>{\n  "server": { "default_provider": "my-relay" },\n  "providers": {\n    "my-relay": {\n      "base_url": "https://relay.example.com/v1",\n      "aliases": ["relay"],\n      "exclude": ["embedding", "tts"]\n    }\n  }\n}</code></pre>\n            </figure>\n          </div>\n          <div>\n            <h3>常用命令</h3>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">复制</button></figcaption>\n              <pre><code>codexcat providers\ncodexcat init --format codex\ncodexcat check --config config.json</code></pre>\n            </figure>\n          </div>\n        </div>\n      </div>\n    </section>\n\n    <section class="section" aria-labelledby="zh-deploy">\n      <div class="section-head">\n        <h2 id="zh-deploy">其他部署方式</h2>\n      </div>\n      <div class="deploy-grid">\n        <div class="deploy-card">\n          <h3><span class="deploy-badge">py</span>Python / PyPI</h3>\n          <figure class="code-card">\n            <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">复制</button></figcaption>\n            <pre><code>uvx codex-model-catalog</code></pre>\n          </figure>\n          <p class="deploy-note">或 <code>pipx run codex-model-catalog</code>，无需安装。</p>\n        </div>\n        <div class="deploy-card">\n          <h3><span class="deploy-badge">dk</span>Docker</h3>\n          <figure class="code-card">\n            <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">复制</button></figcaption>\n            <pre><code>docker compose up -d</code></pre>\n          </figure>\n          <p class="deploy-note">或直接运行镜像 <code>ghcr.io/borgle/codex-model-catalog:latest</code>；Compose 默认只读、非 root、仅映射到本机回环。</p>\n        </div>\n        <div class="deploy-card">\n          <h3><span class="deploy-badge">js</span>Node.js</h3>\n          <figure class="code-card">\n            <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">复制</button></figcaption>\n            <pre><code>npx codex-model-catalog --port 8787</code></pre>\n          </figure>\n          <p class="deploy-note">同样支持 Cloudflare Workers、Vercel Edge 与单文件脚本。</p>\n        </div>\n      </div>\n      <p class="deploy-more">Cloudflare Workers / Vercel Edge：在仓库 <code>typescript/</code> 目录用 Wrangler 或 Vercel 部署到自己的账号；也可以直接运行单文件脚本 <code>standalone/codexcat.py</code>。</p>\n    </section>\n\n    <section class="section" aria-labelledby="zh-faq">\n      <div class="section-head">\n        <h2 id="zh-faq">常见问题</h2>\n      </div>\n      <div class="faq-list">{{FAQ_ZH}}</div>\n    </section>\n\n    <section class="section" aria-labelledby="zh-trust">\n      <div class="section-head">\n        <h2 id="zh-trust">信任与安全</h2>\n      </div>\n      <ul class="trust-list">\n        <li><strong>零运行时依赖：</strong>Python 版只用标准库，TS 版只用 Web 标准 API。</li>\n        <li><strong>不存储、不记录密钥：</strong>不持久化 API Key，不在日志中打印认证请求头。</li>\n        <li><strong>默认只监听回环地址：</strong><code>127.0.0.1:8787</code>；Docker 内为 <code>0.0.0.0</code>，但 compose 只映射到本机回环。</li>\n        <li><strong>白名单路由防 SSRF：</strong>只转发配置中声明的 provider，不接受任意上游地址。</li>\n        <li><strong>默认隐藏堆栈：</strong>仅开启 <code>DEBUG</code> / <code>--debug</code> 时返回 traceback。</li>\n        <li><strong>可离线静态导出：</strong><code>codexcat fetch</code> 无需常驻后台服务。</li>\n      </ul>\n    </section>\n  </div>\n</section>\n\n<section data-locale="en" lang="en">\n  <div class="hero">\n    <div class="wrap hero-inner">\n      <div class="hero-grid">\n        <div>\n          <p class="hero-status"><span class="dot" aria-hidden="true"></span>HTTP service running</p>\n          <h1>Turn OpenAI-compatible /models into a Codex model catalog</h1>\n          <p class="hero-lede"><code>codexcat</code> is a self-hosted, zero-runtime-dependency proxy. When Codex starts it requests this service through <code>model_catalog_url</code>; the service forwards your key to the upstream <code>/models</code> endpoint and returns a catalog Codex can read.</p>\n        </div>\n        <aside class="hero-card" aria-label="Current service status">\n          <div class="hero-card-head"><span>This service</span><span>● Running</span></div>\n          <div class="endpoint-box">\n            <code>{{BASE_URL}}</code>\n            <button class="copy" type="button">Copy</button>\n          </div>\n          <dl class="hero-stats">\n            <div><dt>Default provider</dt><dd>{{DEFAULT_PROVIDER}}</dd></div>\n            <div><dt>Available routes</dt><dd>{{PROVIDERS_COUNT}}</dd></div>\n          </dl>\n          <dl class="hero-stats" style="grid-template-columns:1fr">\n            <div><dt>Default endpoint</dt><dd>{{DEFAULT_ENDPOINT}}</dd></div>\n          </dl>\n          <p class="hero-links"><a href="/providers">/providers</a> (upstream URLs) · <a href="/health">/health</a> (health JSON)</p>\n        </aside>\n      </div>\n      <div class="flow" aria-label="Request flow">\n        <div class="flow-node">\n          <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="4" width="19" height="16" rx="3" fill="none" stroke="#9ab0bc" stroke-width="1.5"/><path d="M7 9.5l3 2.5-3 2.5M12.5 15H17" fill="none" stroke="#7e96ff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>\n          <div><strong>Codex CLI</strong><span>Requests the catalog with its API key</span></div>\n        </div>\n        <div class="flow-arrow" aria-hidden="true"></div>\n        <div class="flow-node flow-node--hot">\n          <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h10" fill="none" stroke="#ffb796" stroke-width="1.6" stroke-linecap="round"/><circle cx="19" cy="17" r="2" fill="#ff6a2b"/></svg>\n          <div><strong>codexcat</strong><span>Forwards /models and converts the catalog</span></div>\n        </div>\n        <div class="flow-arrow" aria-hidden="true"></div>\n        <div class="flow-node">\n          <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 18a4 4 0 010-8 5.5 5.5 0 0110.4-1.5A3.5 3.5 0 0118 18H7z" fill="none" stroke="#9ab0bc" stroke-width="1.5" stroke-linejoin="round"/></svg>\n          <div><strong>Upstream provider</strong><span>OpenAI-compatible /models</span></div>\n        </div>\n      </div>\n    </div>\n  </div>\n\n  <div class="wrap">\n    <section class="section" aria-labelledby="en-runbook">\n      <div class="section-head">\n        <h2 id="en-runbook">Connect Codex in three steps</h2>\n        <p class="section-lede">Point <code>~/.codex/config.toml</code> at this service, export your API key, and start Codex. The examples update with the selected provider.</p>\n      </div>\n      <div class="control-bar">\n        <label class="picker">Example provider <select data-provider-select>{{PROVIDER_OPTIONS}}</select></label>\n        <div class="meta-chips">\n          <span class="chip">base_url <code data-provider-base-url>{{EXAMPLE_BASE_URL}}</code></span>\n          <span class="chip">env_key <code data-provider-env-key>{{EXAMPLE_ENV_KEY}}</code></span>\n        </div>\n        <p class="control-hint">Switching updates the config and commands below</p>\n      </div>\n      <ol class="steps">\n        <li>\n          <div class="step-body">\n            <h3>Point Codex at this service for its model catalog</h3>\n            <p>In <code>~/.codex/config.toml</code>, configure this provider: <code>base_url</code> still points at the real upstream, <code>env_key</code> names the environment variable holding your API key, and <code>model_catalog_url</code> points at this service\'s <code>/<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>/v1/models</code>. Codex requests that URL with the same API key, and this service forwards it upstream and returns the converted catalog. Replace <code>model</code> with a model slug supported by the provider.</p>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">~/.codex/config.toml</span><button class="copy" type="button">Copy</button></figcaption>\n              <pre><code>model = "your-model"\nmodel_provider = "<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>"\n\n[model_providers.<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>]\nname = "<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>"\nbase_url = "<span data-provider-base-url>{{EXAMPLE_BASE_URL}}</span>"\nenv_key = "<span data-provider-env-key>{{EXAMPLE_ENV_KEY}}</span>"\nmodel_catalog_url = "{{BASE_URL}}/<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>/v1/models"</code></pre>\n            </figure>\n          </div>\n        </li>\n        <li>\n          <div class="step-body">\n            <h3>Set the API key and start Codex</h3>\n            <p>Export the upstream API key as <code data-provider-env-key>{{EXAMPLE_ENV_KEY}}</code>, then restart <code>codex</code>; it fetches the <code>model_catalog_url</code> above on startup.</p>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">Copy</button></figcaption>\n              <pre><code>export <span data-provider-env-key>{{EXAMPLE_ENV_KEY}}</span>="sk-..."\ncodex</code></pre>\n            </figure>\n          </div>\n        </li>\n        <li>\n          <div class="step-body">\n            <h3>Verify the catalog this service returns</h3>\n            <p>Request it once by hand to see what Codex receives. Catalogs are cached for <code>300</code> seconds by default (<code>MODELS_CACHE_TTL</code>); set the cache TTL to <code>0</code> or wait for it to expire to refresh immediately.</p>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">curl</span><button class="copy" type="button">Copy</button></figcaption>\n              <pre><code>curl -H "Authorization: Bearer $<span data-provider-env-key>{{EXAMPLE_ENV_KEY}}</span>" \\\n  "{{BASE_URL}}/<span data-provider-token>{{EXAMPLE_PROVIDER}}</span>/v1/models"</code></pre>\n            </figure>\n          </div>\n        </li>\n      </ol>\n      <details class="offline">\n        <summary><span class="offline-title">Optional: offline generation</span><span class="offline-hint">When you are not running the HTTP service</span></summary>\n        <div class="offline-body">\n          <p>If you would rather skip the HTTP service, generate a static catalog locally and point <code>model_catalog_json</code> in <code>~/.codex/config.toml</code> at that file:</p>\n          <div class="stack">\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">Copy</button></figcaption>\n              <pre><code>codexcat fetch --provider <span data-provider-token>{{EXAMPLE_PROVIDER}}</span> --api-key-env <span data-provider-env-key>{{EXAMPLE_ENV_KEY}}</span> -o ~/.codex/models.json</code></pre>\n            </figure>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">~/.codex/config.toml</span><button class="copy" type="button">Copy</button></figcaption>\n              <pre><code>model_catalog_json = "/absolute/path/to/.codex/models.json"</code></pre>\n            </figure>\n          </div>\n        </div>\n      </details>\n    </section>\n\n    <section class="section provider-catalog" aria-labelledby="en-providers">\n      <div class="section-head section-head--split">\n        <div>\n          <h2 id="en-providers">Available providers</h2>\n          <p class="section-lede">Built-in and configured providers expose {{PROVIDERS_COUNT}} routes including aliases. Click any entry to select it above, or filter by name or alias.</p>\n        </div>\n        <label class="filter-wrap"><span class="sr-only">Filter providers</span><input class="filter" type="search" data-provider-filter placeholder="Filter providers…" autocomplete="off"></label>\n      </div>\n      <ul class="providers">{{PROVIDER_LIST}}</ul>\n    </section>\n\n    <section class="section" aria-labelledby="en-config">\n      <div class="section-head">\n        <h2 id="en-config">Configuration reference</h2>\n        <p class="section-lede">Precedence: <code>CLI flags</code> &gt; <code>environment variables</code> &gt; <code>config file (.json / .toml)</code> &gt; built-in providers.</p>\n      </div>\n      <div class="ref-grid">\n        <div class="panel">\n          <div class="panel-head">Environment variables</div>\n          <div class="table-wrap">\n            <table>\n              <thead><tr><th>Variable</th><th>Default</th><th>Purpose</th></tr></thead>\n              <tbody>\n                <tr><td><code>LISTEN_HOST</code></td><td><code>127.0.0.1</code></td><td>Bind address (<code>0.0.0.0</code> inside the Docker image)</td></tr>\n                <tr><td><code>LISTEN_PORT</code></td><td><code>8787</code></td><td>Bind port</td></tr>\n                <tr><td><code>CONFIG_PATH</code></td><td>—</td><td>Path to a custom JSON / TOML config (TOML requires Python 3.11+)</td></tr>\n                <tr><td><code>DEFAULT_PROVIDER</code></td><td>—</td><td>Enables direct <code>/v1/models</code></td></tr>\n                <tr><td><code>MODELS_CACHE_TTL</code></td><td><code>300</code></td><td>In-memory cache TTL in seconds (<code>0</code> disables)</td></tr>\n                <tr><td><code>CORS_ORIGIN</code></td><td>—</td><td>Optional <code>Access-Control-Allow-Origin</code></td></tr>\n                <tr><td><code>DEBUG</code></td><td><code>false</code></td><td>Include tracebacks in 500 responses when true</td></tr>\n                <tr><td><code>PROVIDER_&lt;ID&gt;_MODELS_URL</code></td><td>—</td><td>Add or override a provider\'s upstream <code>/models</code> URL</td></tr>\n              </tbody>\n            </table>\n          </div>\n        </div>\n        <div class="ref-side">\n          <div>\n            <h3>Custom provider config example</h3>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">config.json</span><button class="copy" type="button">Copy</button></figcaption>\n              <pre><code>{\n  "server": { "default_provider": "my-relay" },\n  "providers": {\n    "my-relay": {\n      "base_url": "https://relay.example.com/v1",\n      "aliases": ["relay"],\n      "exclude": ["embedding", "tts"]\n    }\n  }\n}</code></pre>\n            </figure>\n          </div>\n          <div>\n            <h3>Useful commands</h3>\n            <figure class="code-card">\n              <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">Copy</button></figcaption>\n              <pre><code>codexcat providers\ncodexcat init --format codex\ncodexcat check --config config.json</code></pre>\n            </figure>\n          </div>\n        </div>\n      </div>\n    </section>\n\n    <section class="section" aria-labelledby="en-deploy">\n      <div class="section-head">\n        <h2 id="en-deploy">Other deployment options</h2>\n      </div>\n      <div class="deploy-grid">\n        <div class="deploy-card">\n          <h3><span class="deploy-badge">py</span>Python / PyPI</h3>\n          <figure class="code-card">\n            <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">Copy</button></figcaption>\n            <pre><code>uvx codex-model-catalog</code></pre>\n          </figure>\n          <p class="deploy-note">Or <code>pipx run codex-model-catalog</code> without installing.</p>\n        </div>\n        <div class="deploy-card">\n          <h3><span class="deploy-badge">dk</span>Docker</h3>\n          <figure class="code-card">\n            <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">Copy</button></figcaption>\n            <pre><code>docker compose up -d</code></pre>\n          </figure>\n          <p class="deploy-note">Or run the image <code>ghcr.io/borgle/codex-model-catalog:latest</code> directly; the Compose file is read-only, non-root, and loopback-only.</p>\n        </div>\n        <div class="deploy-card">\n          <h3><span class="deploy-badge">js</span>Node.js</h3>\n          <figure class="code-card">\n            <figcaption class="code-head"><span class="code-title">shell</span><button class="copy" type="button">Copy</button></figcaption>\n            <pre><code>npx codex-model-catalog --port 8787</code></pre>\n          </figure>\n          <p class="deploy-note">Also available for Cloudflare Workers, Vercel Edge, and as a single-file script.</p>\n        </div>\n      </div>\n      <p class="deploy-more">Cloudflare Workers / Vercel Edge: deploy the <code>typescript/</code> directory to your own account with Wrangler or Vercel, or run the single-file <code>standalone/codexcat.py</code> directly.</p>\n    </section>\n\n    <section class="section" aria-labelledby="en-faq">\n      <div class="section-head">\n        <h2 id="en-faq">FAQ</h2>\n      </div>\n      <div class="faq-list">{{FAQ_EN}}</div>\n    </section>\n\n    <section class="section" aria-labelledby="en-trust">\n      <div class="section-head">\n        <h2 id="en-trust">Trust and security</h2>\n      </div>\n      <ul class="trust-list">\n        <li><strong>Zero runtime dependencies:</strong> the Python edition uses the standard library only; the TypeScript edition uses Web Standard APIs only.</li>\n        <li><strong>No key storage or logging:</strong> API keys are never persisted and auth headers are never logged.</li>\n        <li><strong>Loopback by default:</strong> <code>127.0.0.1:8787</code>; the Docker image listens on <code>0.0.0.0</code>, but the compose file only maps it to loopback.</li>\n        <li><strong>Allowlist routing (SSRF-safe):</strong> only providers declared in configuration are reachable; arbitrary upstream URLs are rejected.</li>\n        <li><strong>Stack traces hidden by default:</strong> tracebacks are returned only with <code>DEBUG</code> / <code>--debug</code>.</li>\n        <li><strong>Offline static export:</strong> <code>codexcat fetch</code> needs no background service.</li>\n      </ul>\n    </section>\n  </div>\n</section>\n\n</main>\n<footer>\n  <div class="wrap footer-inner">\n    <span>codex-model-catalog · MIT License</span>\n    <nav aria-label="Project links">\n      <a href="https://github.com/borgle/codex-model-catalog" rel="noopener">GitHub</a>\n      <a href="https://pypi.org/project/codex-model-catalog/" rel="noopener">PyPI</a>\n      <a href="https://www.npmjs.com/package/codex-model-catalog" rel="noopener">npm</a>\n      <a href="https://github.com/borgle/codex-model-catalog/pkgs/container/codex-model-catalog" rel="noopener">GHCR</a>\n      <a href="/llms.txt">llms.txt</a>\n    </nav>\n  </div>\n</footer>\n<script>\nfunction applyProvider(value) {\n  var selects = document.querySelectorAll("[data-provider-select]");\n  var option = null;\n  selects.forEach(function (select) {\n    select.value = value;\n    for (var i = 0; i < select.options.length; i += 1) {\n      if (select.options[i].value === value) option = select.options[i];\n    }\n  });\n  if (!option) return;\n  var baseUrl = option.getAttribute("data-base-url") || "";\n  var envKey = option.getAttribute("data-env-key") || "";\n  document.querySelectorAll("[data-provider-token]").forEach(function (token) {\n    token.textContent = value;\n  });\n  document.querySelectorAll("[data-provider-base-url]").forEach(function (token) {\n    token.textContent = baseUrl;\n  });\n  document.querySelectorAll("[data-provider-env-key]").forEach(function (token) {\n    token.textContent = envKey;\n  });\n  document.querySelectorAll(".providers li").forEach(function (item) {\n    var code = item.querySelector("code");\n    item.classList.toggle("is-selected", !!code && code.textContent === value);\n  });\n}\ndocument.addEventListener("change", function (event) {\n  var select = event.target.closest("[data-provider-select]");\n  if (!select) return;\n  applyProvider(select.value);\n});\ndocument.addEventListener("click", function (event) {\n  var button = event.target.closest(".copy");\n  if (button) {\n    var snippet = button.closest(".code-card, .endpoint-box");\n    var target = snippet && snippet.querySelector("code");\n    if (target) {\n      try {\n        if (navigator.clipboard && navigator.clipboard.writeText) {\n          var original = button.textContent;\n          navigator.clipboard.writeText(target.textContent || "").then(function () {\n            button.textContent = document.documentElement.lang.indexOf("zh") === 0 ? "已复制" : "Copied";\n            setTimeout(function () { button.textContent = original; }, 1500);\n          }).catch(function () {});\n        }\n      } catch (_error) {}\n    }\n    return;\n  }\n  var item = event.target.closest(".providers li");\n  if (!item) return;\n  var code = item.querySelector("code");\n  if (code) applyProvider(code.textContent || "");\n});\ndocument.addEventListener("input", function (event) {\n  var input = event.target.closest("[data-provider-filter]");\n  if (!input) return;\n  var scope = input.closest(".provider-catalog");\n  if (!scope) return;\n  var query = input.value.trim().toLowerCase();\n  scope.querySelectorAll(".providers li").forEach(function (item) {\n    item.hidden = query !== "" && item.textContent.toLowerCase().indexOf(query) === -1;\n  });\n});\nvar initialSelect = document.querySelector("[data-provider-select]");\nif (initialSelect) applyProvider(initialSelect.value);\n</script>\n</body>\n</html>\n'

EMBEDDED_HOMEPAGE_DATA = {
  "meta": {
    "zh": {
      "title": "codexcat — Codex 模型目录转换服务 | OpenAI 兼容 /models",
      "description": "codexcat（codex-model-catalog）把 OpenAI 兼容的 /models 响应转换成 Codex 模型目录。三步配置 model_catalog_url，零运行时依赖、可自部署，不存储或记录 API Key。"
    },
    "en": {
      "title": "codexcat — Codex model catalog proxy for OpenAI-compatible /models",
      "description": "codexcat (codex-model-catalog) converts OpenAI-compatible /models responses into Codex model catalogs. Configure model_catalog_url in three steps — self-hosted, zero dependencies, no API key storage."
    }
  },
  "faq": {
    "zh": [
      {
        "q": "codexcat 是什么？",
        "a": "一个零运行时依赖、可自行部署的服务，把 OpenAI 兼容的 `/models` 响应转换成 Codex 模型目录 JSON。"
      },
      {
        "q": "Codex 如何加载模型目录？",
        "a": "在 `~/.codex/config.toml` 的 `[model_providers.<id>]` 中设置 `model_catalog_url` 指向本服务的 `/{provider}/v1/models`；Codex 启动时会带同一把 API Key 请求该 URL。"
      },
      {
        "q": "codexcat 会代理对话请求吗？",
        "a": "不会。它只提供 `/models` 目录转换与健康检查；对话请求的 `base_url` 仍指向真实上游 provider。"
      },
      {
        "q": "会保存或记录我的 API Key 吗？",
        "a": "不会。服务不持久化 API Key，也不在日志中打印 `Authorization`、`X-API-Key` 等认证请求头。"
      },
      {
        "q": "怎么添加自定义 provider？",
        "a": "用 `CONFIG_PATH` 指向 JSON/TOML 配置文件，或设置 `PROVIDER_<ID>_MODELS_URL` 环境变量；配置支持 `aliases`、`include` / `exclude`、`default_efforts` 等字段。"
      },
      {
        "q": "model_catalog_url 和 model_catalog_json 有什么区别？",
        "a": "`model_catalog_url` 让 Codex 从运行中的 HTTP 服务实时获取目录；`model_catalog_json` 指向本地静态文件，适合配合 `codexcat fetch` 离线生成。"
      }
    ],
    "en": [
      {
        "q": "What is codexcat?",
        "a": "A self-hosted, zero-runtime-dependency service that converts OpenAI-compatible `/models` responses into Codex model catalog JSON."
      },
      {
        "q": "How does Codex load a model catalog?",
        "a": "Set `model_catalog_url` in `[model_providers.<id>]` inside `~/.codex/config.toml` to this service's `/{provider}/v1/models`; Codex requests that URL with the provider's API key on startup."
      },
      {
        "q": "Does codexcat proxy chat requests?",
        "a": "No. It only converts `/models` catalogs and serves health checks; the provider's `base_url` for chat requests still points at the real upstream API."
      },
      {
        "q": "Does it store or log my API key?",
        "a": "No. API keys are never persisted, and auth headers such as `Authorization` and `X-API-Key` are never logged."
      },
      {
        "q": "How do I add a custom provider?",
        "a": "Point `CONFIG_PATH` at a JSON/TOML config file, or set `PROVIDER_<ID>_MODELS_URL`; fields include `aliases`, `include` / `exclude`, and `default_efforts`."
      },
      {
        "q": "What is the difference between model_catalog_url and model_catalog_json?",
        "a": "`model_catalog_url` lets Codex fetch the catalog live from the running HTTP service; `model_catalog_json` points at a local static file, useful with offline `codexcat fetch`."
      }
    ]
  },
  "llms_intro": "# codexcat (codex-model-catalog)\n\n> Self-hosted, zero-runtime-dependency proxy that converts OpenAI-compatible /models responses into Codex model catalogs.\n\n- Homepage (English): {{BASE_URL}}/?lang=en\n- Homepage (中文): {{BASE_URL}}/?lang=zh\n- Source: https://github.com/borgle/codex-model-catalog\n- PyPI: https://pypi.org/project/codex-model-catalog/\n- npm: https://www.npmjs.com/package/codex-model-catalog\n- Docker image: ghcr.io/borgle/codex-model-catalog:latest\n\n## How Codex uses it\n\nSet `model_catalog_url` in `~/.codex/config.toml` under `[model_providers.<id>]` to `{{BASE_URL}}/<provider>/v1/models`. Codex requests that URL with the provider API key; codexcat forwards the request to the upstream `/models` endpoint and returns a Codex model catalog. Chat requests still go directly to the provider `base_url`.\n\n## Endpoints\n\n- `GET /` — bilingual HTML usage manual and landing page\n- `GET /health`, `/livez`, `/readyz` — JSON health check\n- `GET /providers` — configured providers and upstream URLs\n- `GET /{provider}/v1/models` — converted Codex model catalog\n- `GET /robots.txt`, `/sitemap.xml`, `/llms.txt` — crawler and agent metadata\n\n## Built-in providers\n\ndeepseek, openrouter, openai, xai, groq, mistral, together, fireworks, siliconflow, minimax, moonshot (kimi), zhipu (glm), dashscope (qwen), opencode, opencode-go, borgle — plus custom providers via config.\n\n## Security\n\n- Zero runtime dependencies (Python stdlib / Web Standard APIs)\n- No API key storage and no auth header logging\n- Loopback by default (127.0.0.1:8787)\n- Allowlist routing against SSRF\n\n## Offline option\n\n`codexcat fetch --provider <provider> --api-key-env <ENV> -o ~/.codex/models.json`, then set `model_catalog_json` in `~/.codex/config.toml`.\n"
}

# --- config.py ---
import json
import os
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

DEFAULT_BASE_INSTRUCTIONS_TEMPLATE = (
    "You are a coding agent running in Codex using {name}. "
    "Follow the user's instructions carefully."
)
DEFAULT_AUTH_HEADERS: tuple[str, ...] = (
    "authorization",
    "x-api-key",
    "api-key",
    "x-goog-api-key",
    "x-opencode-org-id",
    "x-org-id",
)


@dataclass
class CatalogDefaults:
    timeout: float = 60.0
    cache_ttl: int = 300
    default_efforts: list[str] = field(default_factory=lambda: ["low", "high"])
    preferred_default_effort: str = "high"
    shell_type: str = "shell_command"
    apply_patch_tool_type: str = "freeform"
    truncation_policy: dict[str, Any] = field(
        default_factory=lambda: {"mode": "bytes", "limit": 10000}
    )
    base_instructions_template: str = DEFAULT_BASE_INSTRUCTIONS_TEMPLATE


@dataclass
class ProviderConfig:
    id: str
    models_url: str
    aliases: list[str] = field(default_factory=list)
    timeout: float | None = None
    cache_ttl: int | None = None
    default_headers: dict[str, str] = field(default_factory=dict)
    auth_headers: list[str] = field(default_factory=list)
    include: list[str] = field(default_factory=list)
    exclude: list[str] = field(default_factory=list)
    default_efforts: list[str] | None = None
    preferred_default_effort: str | None = None
    shell_type: str | None = None
    apply_patch_tool_type: str | None = None
    truncation_policy: dict[str, Any] | None = None
    base_instructions_template: str | None = None
    model_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)


@dataclass
class ServerConfig:
    host: str = "127.0.0.1"
    port: int = 8787
    default_provider: str | None = None
    cache_ttl: int = 300
    cache_max_entries: int = 256
    cors_origin: str | None = None
    debug: bool = False


@dataclass
class AppConfig:
    server: ServerConfig
    defaults: CatalogDefaults
    auth_headers: list[str]
    providers: dict[str, ProviderConfig]
    _alias_map: dict[str, str] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        self.rebuild_aliases()

    def rebuild_aliases(self) -> None:
        alias_map: dict[str, str] = {}
        for pid, cfg in self.providers.items():
            key = pid.lower()
            alias_map[key] = pid
            for alias in cfg.aliases:
                alias_map[alias.lower()] = pid
        self._alias_map = alias_map

    def resolve_provider(self, name: str) -> ProviderConfig | None:
        canonical = self._alias_map.get(name.lower())
        if canonical is None:
            return None
        return self.providers.get(canonical)

    def all_route_names(self) -> list[str]:
        return sorted(self._alias_map.keys())

    def route_urls(self) -> dict[str, str]:
        return {name: self.providers[pid].models_url for name, pid in sorted(self._alias_map.items())}

    def effective_auth_headers(self, provider: ProviderConfig | None = None) -> set[str]:
        headers = {h.lower() for h in self.auth_headers}
        if provider:
            headers.update(h.lower() for h in provider.auth_headers)
        return headers


def _load_builtin_raw() -> dict[str, Any]:
    return json.loads(json.dumps(BUILTIN_CONFIG))

def _load_user_file(path: str | Path) -> dict[str, Any]:
    file_path = Path(path).expanduser()
    if not file_path.is_file():
        raise FileNotFoundError(f"Config file not found: {file_path}")
    suffix = file_path.suffix.lower()
    raw_text = file_path.read_text(encoding="utf-8")
    if suffix == ".json":
        data = json.loads(raw_text)
    elif suffix == ".toml":
        try:
            import tomllib
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "TOML config files require Python 3.11+ (stdlib tomllib). "
                "Use a .json config file on Python 3.10."
            ) from exc
        data = tomllib.loads(raw_text)
    else:
        raise ValueError(f"Unsupported config format '{suffix}'. Use .json or .toml.")
    if not isinstance(data, dict):
        raise ValueError(f"Config root must be an object/table: {file_path}")
    return data


def _normalize_models_url(entry: str | dict[str, Any]) -> str:
    if isinstance(entry, str):
        return entry.strip()
    if not isinstance(entry, dict):
        raise ValueError(f"Invalid provider config entry: {entry!r}")
    models_url = entry.get("models_url")
    if isinstance(models_url, str) and models_url.strip():
        return models_url.strip()
    base_url = entry.get("base_url")
    if isinstance(base_url, str) and base_url.strip():
        base = base_url.strip().rstrip("/")
        return f"{base}/models"
    raise ValueError("Provider config must define either 'models_url' or 'base_url'")


def _merge_defaults(target: CatalogDefaults, raw: dict[str, Any]) -> None:
    if "timeout" in raw:
        target.timeout = float(raw["timeout"])
    if "cache_ttl" in raw:
        target.cache_ttl = int(raw["cache_ttl"])
    if "default_efforts" in raw and isinstance(raw["default_efforts"], list):
        target.default_efforts = [str(e) for e in raw["default_efforts"]]
    if "preferred_default_effort" in raw and isinstance(raw["preferred_default_effort"], str):
        target.preferred_default_effort = raw["preferred_default_effort"]
    if "shell_type" in raw and isinstance(raw["shell_type"], str):
        target.shell_type = raw["shell_type"]
    if "apply_patch_tool_type" in raw and isinstance(raw["apply_patch_tool_type"], str):
        target.apply_patch_tool_type = raw["apply_patch_tool_type"]
    if "truncation_policy" in raw and isinstance(raw["truncation_policy"], dict):
        target.truncation_policy = dict(raw["truncation_policy"])
    if "base_instructions_template" in raw and isinstance(raw["base_instructions_template"], str):
        target.base_instructions_template = raw["base_instructions_template"]


def _merge_provider(pid: str, existing: ProviderConfig | None, entry: str | dict[str, Any]) -> ProviderConfig:
    if isinstance(entry, str):
        url = _normalize_models_url(entry)
        if existing:
            existing.models_url = url
            return existing
        return ProviderConfig(id=pid, models_url=url)

    url = (
        _normalize_models_url(entry)
        if ("models_url" in entry or "base_url" in entry or existing is None)
        else existing.models_url
    )
    cfg = existing or ProviderConfig(id=pid, models_url=url)
    cfg.models_url = url
    if "aliases" in entry and isinstance(entry["aliases"], list):
        cfg.aliases = [str(a).lower() for a in entry["aliases"]]
    if "timeout" in entry:
        cfg.timeout = float(entry["timeout"])
    if "cache_ttl" in entry:
        cfg.cache_ttl = int(entry["cache_ttl"])
    if "default_headers" in entry and isinstance(entry["default_headers"], dict):
        cfg.default_headers = {str(k): str(v) for k, v in entry["default_headers"].items()}
    if "auth_headers" in entry and isinstance(entry["auth_headers"], list):
        cfg.auth_headers = [str(h).lower() for h in entry["auth_headers"]]
    if "include" in entry and isinstance(entry["include"], list):
        cfg.include = [str(p) for p in entry["include"]]
    if "exclude" in entry and isinstance(entry["exclude"], list):
        cfg.exclude = [str(p) for p in entry["exclude"]]
    if "default_efforts" in entry and isinstance(entry["default_efforts"], list):
        cfg.default_efforts = [str(e) for e in entry["default_efforts"]]
    if "preferred_default_effort" in entry and isinstance(entry["preferred_default_effort"], str):
        cfg.preferred_default_effort = entry["preferred_default_effort"]
    if "shell_type" in entry and isinstance(entry["shell_type"], str):
        cfg.shell_type = entry["shell_type"]
    if "apply_patch_tool_type" in entry and isinstance(entry["apply_patch_tool_type"], str):
        cfg.apply_patch_tool_type = entry["apply_patch_tool_type"]
    if "truncation_policy" in entry and isinstance(entry["truncation_policy"], dict):
        cfg.truncation_policy = dict(entry["truncation_policy"])
    if "base_instructions_template" in entry and isinstance(entry["base_instructions_template"], str):
        cfg.base_instructions_template = entry["base_instructions_template"]
    if "model_overrides" in entry and isinstance(entry["model_overrides"], dict):
        merged = dict(cfg.model_overrides)
        for model_id, override in entry["model_overrides"].items():
            if isinstance(override, dict):
                merged[str(model_id)] = {**merged.get(str(model_id), {}), **override}
        cfg.model_overrides = merged
    return cfg


def _parse_bool(value: str | None) -> bool | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    if normalized in ("1", "true", "yes", "on"):
        return True
    if normalized in ("0", "false", "no", "off"):
        return False
    return None


def _apply_doc(config: AppConfig, doc: dict[str, Any]) -> None:
    if isinstance(doc.get("server"), dict):
        srv = doc["server"]
        if isinstance(srv.get("host"), str) and srv["host"].strip():
            config.server.host = srv["host"].strip()
        if "port" in srv:
            config.server.port = int(srv["port"])
        if "default_provider" in srv:
            dp = srv["default_provider"]
            config.server.default_provider = str(dp).strip().lower() if dp else None
        if "cache_ttl" in srv:
            config.server.cache_ttl = int(srv["cache_ttl"])
        if "cache_max_entries" in srv:
            config.server.cache_max_entries = int(srv["cache_max_entries"])
        if "cors_origin" in srv:
            co = srv["cors_origin"]
            config.server.cors_origin = str(co).strip() if co else None
        if "debug" in srv:
            config.server.debug = bool(srv["debug"])

    if isinstance(doc.get("auth_headers"), list):
        config.auth_headers = [str(h).lower() for h in doc["auth_headers"]]

    if isinstance(doc.get("defaults"), dict):
        _merge_defaults(config.defaults, doc["defaults"])

    if isinstance(doc.get("providers"), dict):
        for raw_pid, entry in doc["providers"].items():
            pid = str(raw_pid).strip().lower()
            if not pid:
                continue
            config.providers[pid] = _merge_provider(pid, config.providers.get(pid), entry)
    config.rebuild_aliases()


def load_config(
    config_path: str | Path | None = None,
    *,
    env: dict[str, str] | None = None,
    include_env: bool = True,
) -> AppConfig:
    """Load configuration with precedence: env > user config file > built-in providers.json."""
    environ = os.environ if env is None else env

    defaults = CatalogDefaults()
    server = ServerConfig()
    config = AppConfig(
        server=server,
        defaults=defaults,
        auth_headers=list(DEFAULT_AUTH_HEADERS),
        providers={},
    )

    _apply_doc(config, _load_builtin_raw())

    resolved_path = config_path or (environ.get("CONFIG_PATH") if include_env else None)
    if resolved_path:
        _apply_doc(config, _load_user_file(resolved_path))

    if include_env:
        if environ.get("LISTEN_HOST"):
            config.server.host = environ["LISTEN_HOST"].strip()
        if environ.get("LISTEN_PORT"):
            config.server.port = int(environ["LISTEN_PORT"])
        if environ.get("MODELS_CACHE_TTL") is not None and environ.get("MODELS_CACHE_TTL", "").strip() != "":
            config.server.cache_ttl = int(environ["MODELS_CACHE_TTL"])
        if environ.get("CACHE_MAX_ENTRIES") is not None and environ.get("CACHE_MAX_ENTRIES", "").strip() != "":
            config.server.cache_max_entries = int(environ["CACHE_MAX_ENTRIES"])
        if environ.get("DEFAULT_PROVIDER"):
            config.server.default_provider = environ["DEFAULT_PROVIDER"].strip().lower()
        if environ.get("CORS_ORIGIN"):
            config.server.cors_origin = environ["CORS_ORIGIN"].strip()
        dbg = _parse_bool(environ.get("DEBUG"))
        if dbg is not None:
            config.server.debug = dbg

        for key, value in environ.items():
            if not key.startswith("PROVIDER_") or not key.endswith("_MODELS_URL"):
                continue
            val = value.strip()
            if not val:
                continue
            pid = key[len("PROVIDER_") : -len("_MODELS_URL")].lower().replace("_", "-")
            config.providers[pid] = _merge_provider(pid, config.providers.get(pid), val)
        config.rebuild_aliases()

    return config

# --- convert.py ---
import re
from typing import Any


EFFORT_DESC: dict[str, str] = {
    "none": "Off",
    "minimal": "Minimal",
    "low": "Fast",
    "medium": "Balanced",
    "high": "Deep",
    "xhigh": "Extra high",
    "max": "Maximum",
    "ultra": "Ultra",
}
ALLOWED_EFFORTS = set(EFFORT_DESC)


def extract_efforts(
    item: dict[str, Any],
    default_efforts: list[str],
) -> list[str]:
    caps = item.get("capabilities")
    reasoning = caps.get("reasoning") if isinstance(caps, dict) else None
    if isinstance(reasoning, dict) and reasoning.get("supported"):
        raw = reasoning.get("effort")
        if isinstance(raw, list):
            efforts = [str(x) for x in raw if str(x) in ALLOWED_EFFORTS]
            if efforts:
                return efforts
    fallback = [e for e in default_efforts if e in ALLOWED_EFFORTS]
    return fallback or ["low", "high"]


def input_modalities_of(item: dict[str, Any]) -> list[str]:
    modalities = item.get("modalities")
    inputs = modalities.get("input") if isinstance(modalities, dict) else None
    if isinstance(inputs, list) and any(str(x).startswith("image") for x in inputs):
        return ["text", "image"]
    return ["text"]


def _matches_filters(
    slug: str,
    include_patterns: list[re.Pattern[str]],
    exclude_patterns: list[re.Pattern[str]],
) -> bool:
    if include_patterns and not any(p.search(slug) for p in include_patterns):
        return False
    if exclude_patterns and any(p.search(slug) for p in exclude_patterns):
        return False
    return True


def to_codex_catalog(
    payload: dict[str, Any] | list[Any],
    *,
    provider: ProviderConfig | None = None,
    defaults: CatalogDefaults | None = None,
) -> dict[str, Any]:
    base_defaults = defaults or CatalogDefaults()

    if isinstance(payload, list):
        data = payload
    elif isinstance(payload, dict) and isinstance(payload.get("data"), list):
        data = payload["data"]
    else:
        data = []

    default_efforts = (
        provider.default_efforts
        if provider and provider.default_efforts
        else base_defaults.default_efforts
    )
    preferred_effort = (
        provider.preferred_default_effort
        if provider and provider.preferred_default_effort
        else base_defaults.preferred_default_effort
    )
    shell_type = (
        provider.shell_type
        if provider and provider.shell_type
        else base_defaults.shell_type
    )
    apply_patch_tool_type = (
        provider.apply_patch_tool_type
        if provider and provider.apply_patch_tool_type
        else base_defaults.apply_patch_tool_type
    )
    truncation_policy = (
        provider.truncation_policy
        if provider and provider.truncation_policy
        else base_defaults.truncation_policy
    )
    instructions_template = (
        provider.base_instructions_template
        if provider and provider.base_instructions_template
        else base_defaults.base_instructions_template
    )
    model_overrides = provider.model_overrides if provider else {}
    include_patterns = [re.compile(p) for p in (provider.include if provider else [])]
    exclude_patterns = [re.compile(p) for p in (provider.exclude if provider else [])]

    models: list[dict[str, Any]] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        slug = item.get("id") or item.get("model")
        if not slug or not isinstance(slug, str):
            continue
        if not _matches_filters(slug, include_patterns, exclude_patterns):
            continue

        efforts = extract_efforts(item, default_efforts)
        default_level = preferred_effort if preferred_effort in efforts else efforts[-1]
        name = item.get("name") or slug
        description = item.get("description") or name

        limit = item.get("limit")
        ctx = limit.get("context") if isinstance(limit, dict) else None
        if ctx is None:
            ctx = item.get("context_window") or item.get("context_length")

        caps = item.get("capabilities")
        reasoning = caps.get("reasoning") if isinstance(caps, dict) else None
        supports_reasoning = bool(isinstance(reasoning, dict) and reasoning.get("supported"))

        entry: dict[str, Any] = {
            "slug": slug,
            "display_name": name,
            "description": description,
            "default_reasoning_level": default_level,
            "supported_reasoning_levels": [
                {"effort": e, "description": EFFORT_DESC.get(e, e)} for e in efforts
            ],
            "visibility": "list",
            "supported_in_api": True,
            "priority": len(models),
            "shell_type": shell_type,
            "base_instructions": instructions_template.format(name=name, slug=slug),
            "supports_reasoning_summaries": supports_reasoning,
            "default_reasoning_summary": "none",
            "support_verbosity": False,
            "prefer_websockets": False,
            "apply_patch_tool_type": apply_patch_tool_type,
            "experimental_supported_tools": [],
            "input_modalities": input_modalities_of(item),
            "truncation_policy": dict(truncation_policy),
        }
        if isinstance(ctx, (int, float)) and not isinstance(ctx, bool) and ctx > 0:
            entry["context_window"] = int(ctx)
            entry["max_context_window"] = int(ctx)

        override = model_overrides.get(slug)
        if isinstance(override, dict):
            entry.update(override)

        models.append(entry)

    return {"models": models}

# --- http_client.py ---
import gzip
import hashlib
import json
import ssl
import threading
import time
import urllib.error
import urllib.request
import zlib
from collections import OrderedDict
from collections.abc import Iterable, Mapping
from typing import Any

HOP_BY_HOP = frozenset(
    {
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailers",
        "transfer-encoding",
        "upgrade",
        "host",
        "content-length",
    }
)

# urllib does not automatically decompress responses, so drop Accept-Encoding.
SKIP_REQUEST_HEADERS = HOP_BY_HOP | {"accept-encoding"}


def filter_request_headers(
    src: Mapping[str, str] | Iterable[tuple[str, str]],
    default_headers: Mapping[str, str] | None = None,
) -> dict[str, str]:
    out: dict[str, str] = {}
    items = src.items() if hasattr(src, "items") else src
    present_lower: set[str] = set()
    for k, v in items:
        kl = k.lower()
        if kl in SKIP_REQUEST_HEADERS:
            continue
        out[k] = v
        present_lower.add(kl)
    if default_headers:
        for k, v in default_headers.items():
            if k.lower() not in present_lower and k.lower() not in SKIP_REQUEST_HEADERS:
                out[k] = v
                present_lower.add(k.lower())
    if "accept" not in present_lower:
        out["Accept"] = "application/json"
    return out


def filter_response_headers(src: Mapping[str, str]) -> dict[str, str]:
    skip = HOP_BY_HOP | {"content-encoding", "content-length"}
    return {k: v for k, v in src.items() if k.lower() not in skip}


def decode_content_encoding(raw: bytes, headers: Mapping[str, str]) -> bytes:
    """Decompress gzip/deflate/br payloads when urllib did not."""
    encodings: list[str] = []
    for key, value in headers.items():
        if key.lower() == "content-encoding":
            encodings = [x.strip().lower() for x in value.split(",") if x.strip()]
            break
    for enc in reversed(encodings):
        if enc in ("gzip", "x-gzip"):
            try:
                raw = gzip.decompress(raw)
            except (OSError, EOFError, zlib.error):
                raw = zlib.decompress(raw, zlib.MAX_WBITS | 16)
        elif enc == "deflate":
            try:
                raw = zlib.decompress(raw)
            except zlib.error:
                raw = zlib.decompress(raw, -zlib.MAX_WBITS)
        elif enc == "br":
            try:
                import brotli
            except ImportError as exc:
                raise RuntimeError(
                    "upstream returned brotli (br) body; install with "
                    "'pip install codex-model-catalog[brotli]'"
                ) from exc
            raw = brotli.decompress(raw)
        elif enc == "identity":
            continue
        else:
            raise RuntimeError(f"unsupported Content-Encoding: {enc}")
    return raw


def fetch_upstream(
    url: str,
    req_headers: dict[str, str],
    timeout: float = 60.0,
) -> tuple[int, dict[str, str], bytes]:
    req = urllib.request.Request(url, headers=req_headers, method="GET")
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
            headers = {k: v for k, v in resp.headers.items()}
            return resp.status, headers, decode_content_encoding(resp.read(), headers)
    except urllib.error.HTTPError as exc:
        body = exc.read()
        headers = {k: v for k, v in exc.headers.items()} if exc.headers else {}
        return exc.code, headers, decode_content_encoding(body, headers)


def auth_fingerprint(req_headers: Mapping[str, str], auth_header_names: set[str]) -> str:
    """Stable, order-independent SHA-256 fingerprint of auth-relevant headers."""
    normalized = sorted(
        (k.lower(), v) for k, v in req_headers.items() if k.lower() in auth_header_names
    )
    serialized = json.dumps(normalized, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


class ModelsCache:
    """Thread-safe bounded TTL/LRU cache storing raw upstream responses per (url, auth_hash)."""

    def __init__(self, max_entries: int = 256) -> None:
        self.max_entries = max(0, max_entries)
        self._lock = threading.Lock()
        self._entries: OrderedDict[tuple[str, str], tuple[float, int, dict[str, str], bytes]] = (
            OrderedDict()
        )

    def get(
        self,
        key: tuple[str, str],
        ttl: int,
    ) -> tuple[int, dict[str, str], bytes] | None:
        if ttl <= 0 or self.max_entries <= 0:
            return None
        now = time.monotonic()
        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                return None
            ts, status, headers, raw = entry
            if now - ts >= ttl:
                self._entries.pop(key, None)
                return None
            self._entries.move_to_end(key)
            return status, headers, raw

    def set(
        self,
        key: tuple[str, str],
        status: int,
        headers: dict[str, str],
        raw: bytes,
        ttl: int,
    ) -> None:
        if ttl <= 0 or self.max_entries <= 0:
            return
        now = time.monotonic()
        with self._lock:
            # Prune expired entries opportunistically on write.
            expired = [k for k, v in self._entries.items() if now - v[0] >= ttl]
            for k in expired:
                self._entries.pop(k, None)
            self._entries[key] = (now, status, headers, raw)
            self._entries.move_to_end(key)
            while len(self._entries) > self.max_entries:
                self._entries.popitem(last=False)

    def __len__(self) -> int:
        with self._lock:
            return len(self._entries)

# --- homepage.py ---
import html
import json
import re
from importlib import resources
from pathlib import Path


_PLACEHOLDER_RE = re.compile(r"\{\{[A-Z_]+\}\}")


def _normalize_lang(value: str | None) -> str | None:
    if not value:
        return None
    lowered = value.strip().lower()
    if lowered.startswith("zh"):
        return "zh"
    if lowered.startswith("en"):
        return "en"
    return None


def select_lang(lang_param: str | None, accept_language: str | None) -> str:
    """Pick ``zh`` or ``en`` from ``?lang=`` first, then Accept-Language order, default ``en``."""
    explicit = _normalize_lang(lang_param)
    if explicit is not None:
        return explicit
    if accept_language:
        for part in accept_language.split(","):
            token = part.split(";", 1)[0].strip()
            matched = _normalize_lang(token)
            if matched is not None:
                return matched
    return "en"


def _provider_base_url(models_url: str) -> str:
    if models_url.endswith("/models"):
        return models_url[: -len("/models")]
    return models_url


def _provider_env_key(pid: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9]+", "_", pid).strip("_").upper()
    return f"{normalized}_API_KEY"


def _load_template() -> str:
    return EMBEDDED_HOMEPAGE_TEMPLATE

def _load_site_data() -> dict:
    return EMBEDDED_HOMEPAGE_DATA

def _format_inline(text: str) -> str:
    escaped = html.escape(text, quote=True)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)


def _faq_html(items: list[dict[str, str]]) -> str:
    return "\n".join(
        f'<div class="faq-item"><h3>{_format_inline(item["q"])}</h3>'
        f'<p>{_format_inline(item["a"])}</p></div>'
        for item in items
    )


def _plain_faq_answer(text: str) -> str:
    return text.replace("`", "")


def build_robots_txt(base_url: str) -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /health\n"
        "Disallow: /livez\n"
        "Disallow: /readyz\n"
        "Disallow: /providers\n"
        "Disallow: /v1/\n"
        "Disallow: /*/v1/models\n"
        "Disallow: /*/models\n"
        f"Sitemap: {base_url}/sitemap.xml\n"
    )


def build_sitemap_xml(base_url: str) -> str:
    base = html.escape(base_url, quote=True)
    en = f"{base}/?lang=en"
    zh = f"{base}/?lang=zh"
    default = f"{base}/"
    alternates = (
        f'    <xhtml:link rel="alternate" hreflang="en" href="{en}"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="zh-CN" href="{zh}"/>\n'
        f'    <xhtml:link rel="alternate" hreflang="x-default" href="{default}"/>\n'
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"  <url>\n    <loc>{en}</loc>\n{alternates}  </url>\n"
        f"  <url>\n    <loc>{zh}</loc>\n{alternates}  </url>\n"
        "</urlset>\n"
    )


def build_llms_txt(base_url: str) -> str:
    data = _load_site_data()
    intro = data["llms_intro"].replace("{{BASE_URL}}", base_url).rstrip()
    faq_lines = "\n".join(
        f'- {item["q"]} {_plain_faq_answer(item["a"])}' for item in data["faq"]["en"]
    )
    return f"{intro}\n\n## FAQ\n\n{faq_lines}\n"


def render_homepage(config: AppConfig, base_url: str, lang: str) -> str:
    """Render the bilingual homepage template with the service's current configuration."""
    active_lang = "zh" if lang == "zh" else "en"
    esc = lambda value: html.escape(str(value), quote=True)  # noqa: E731

    provider_ids = sorted(config.providers)
    default_provider = config.server.default_provider or ""
    if default_provider:
        resolved_default = config.resolve_provider(default_provider)
        example_provider = resolved_default.id if resolved_default is not None else default_provider
    elif "deepseek" in config.providers:
        example_provider = "deepseek"
    elif provider_ids:
        example_provider = provider_ids[0]
    else:
        example_provider = "deepseek"

    endpoint = (
        f"{base_url}/v1/models"
        if default_provider
        else f"{base_url}/<provider>/v1/models"
    )

    items: list[str] = []
    options: list[str] = []
    provider_meta: dict[str, tuple[str, str]] = {}
    for pid in provider_ids:
        provider = config.providers[pid]
        provider_base = _provider_base_url(provider.models_url)
        env_key = _provider_env_key(pid)
        provider_meta[pid] = (provider_base, env_key)
        alias_span = ""
        option_label = esc(pid)
        if provider.aliases:
            aliases = ", ".join(esc(alias) for alias in provider.aliases)
            alias_span = f' <span class="alias">{aliases}</span>'
            option_label = f"{option_label} ({aliases})"
        selected = " selected" if pid == example_provider else ""
        options.append(
            f'<option value="{esc(pid)}" data-base-url="{esc(provider_base)}" '
            f'data-env-key="{esc(env_key)}"{selected}>{option_label}</option>'
        )
        route = f"{esc(base_url)}/{esc(pid)}/v1/models"
        items.append(
            f"<li><code>{esc(pid)}</code>{alias_span}"
            f' <span class="route">{route}</span></li>'
        )

    example_base_url, example_env_key = provider_meta.get(
        example_provider, ("", _provider_env_key(example_provider))
    )

    site_data = _load_site_data()
    meta = site_data["meta"][active_lang]
    schema_lang = "zh-CN" if active_lang == "zh" else "en"
    canonical = f"{base_url}/?lang={active_lang}"
    jsonld_obj = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "SoftwareApplication",
                "name": "codexcat",
                "alternateName": "codex-model-catalog",
                "description": meta["description"],
                "url": f"{base_url}/",
                "inLanguage": schema_lang,
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Any",
                "isAccessibleForFree": True,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "license": "https://opensource.org/licenses/MIT",
                "codeRepository": "https://github.com/borgle/codex-model-catalog",
                "sameAs": [
                    "https://github.com/borgle/codex-model-catalog",
                    "https://pypi.org/project/codex-model-catalog/",
                    "https://www.npmjs.com/package/codex-model-catalog",
                ],
            },
            {
                "@type": "FAQPage",
                "inLanguage": schema_lang,
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": item["q"],
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": _plain_faq_answer(item["a"]),
                        },
                    }
                    for item in site_data["faq"][active_lang]
                ],
            },
        ],
    }
    jsonld = json.dumps(jsonld_obj, ensure_ascii=False).replace("<", "\\u003c")

    replacements = {
        "{{LANG}}": active_lang,
        "{{BASE_URL}}": esc(base_url),
        "{{DEFAULT_PROVIDER}}": esc(default_provider) if default_provider else "—",
        "{{DEFAULT_ENDPOINT}}": esc(endpoint),
        "{{EXAMPLE_PROVIDER}}": esc(example_provider),
        "{{EXAMPLE_BASE_URL}}": esc(example_base_url),
        "{{EXAMPLE_ENV_KEY}}": esc(example_env_key),
        "{{PROVIDERS_COUNT}}": str(len(config.all_route_names())),
        "{{PROVIDER_LIST}}": "\n".join(items),
        "{{PROVIDER_OPTIONS}}": "\n".join(options),
        "{{TITLE}}": esc(meta["title"]),
        "{{DESCRIPTION}}": esc(meta["description"]),
        "{{CANONICAL_URL}}": esc(canonical),
        "{{URL_EN}}": esc(f"{base_url}/?lang=en"),
        "{{URL_ZH}}": esc(f"{base_url}/?lang=zh"),
        "{{URL_DEFAULT}}": esc(f"{base_url}/"),
        "{{OG_LOCALE}}": "zh_CN" if active_lang == "zh" else "en_US",
        "{{OG_LOCALE_ALT}}": "en_US" if active_lang == "zh" else "zh_CN",
        "{{JSONLD}}": jsonld,
        "{{FAQ_ZH}}": _faq_html(site_data["faq"]["zh"]),
        "{{FAQ_EN}}": _faq_html(site_data["faq"]["en"]),
    }

    # Single pass so placeholder-looking text inside dynamic values is never re-expanded.
    return _PLACEHOLDER_RE.sub(
        lambda match: replacements.get(match.group(0), match.group(0)),
        _load_template(),
    )

# --- server.py ---
import json
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

CLIENT_DISCONNECT_ERRORS = (BrokenPipeError, ConnectionAbortedError, ConnectionResetError)


def resolve_route(path: str, config: AppConfig) -> ProviderConfig | None:
    """Resolve /{provider}/v1/models, /{provider}/models, or /v1/models (if default_provider set)."""
    clean = path.split("?", 1)[0].rstrip("/") or "/"
    parts = [p for p in clean.split("/") if p]
    if config.server.default_provider and parts in (["v1", "models"], ["models"]):
        return config.resolve_provider(config.server.default_provider)
    if len(parts) < 2:
        return None
    provider_name = parts[0].lower()
    rest = parts[1:]
    if rest in (["v1", "models"], ["models"]):
        return config.resolve_provider(provider_name)
    return None


def make_handler(config: AppConfig, cache: ModelsCache) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        _response_started = False
        _is_head = False

        def log_message(self, fmt: str, *args: Any) -> None:
            text = fmt % args if args else fmt
            print(f"[{self.address_string()}] {text}", flush=True)

        def handle_one_request(self) -> None:
            try:
                super().handle_one_request()
            except CLIENT_DISCONNECT_ERRORS:
                self.close_connection = True

        def finish(self) -> None:
            try:
                super().finish()
            except CLIENT_DISCONNECT_ERRORS:
                pass

        def _write_cors_headers(self) -> None:
            origin = config.server.cors_origin
            if origin:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
                self.send_header(
                    "Access-Control-Allow-Headers",
                    "Authorization, Content-Type, X-API-Key, API-Key, X-Org-Id, X-OpenCode-Org-Id",
                )

        def _send_bytes(
            self,
            status: int,
            body: bytes,
            *,
            content_type: str | None = None,
            extra_headers: dict[str, str] | None = None,
            cors: bool = True,
        ) -> None:
            self.send_response(status)
            self._response_started = True
            if extra_headers:
                for k, v in filter_response_headers(extra_headers).items():
                    if content_type and k.lower() == "content-type":
                        continue
                    self.send_header(k, v)
            if content_type:
                self.send_header("Content-Type", content_type)
            if cors:
                self._write_cors_headers()
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not self._is_head:
                self.wfile.write(body)

        def _json(
            self,
            status: int,
            obj: Any,
            extra_headers: dict[str, str] | None = None,
        ) -> None:
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self._send_bytes(
                status,
                body,
                content_type="application/json; charset=utf-8",
                extra_headers=extra_headers,
            )

        def do_OPTIONS(self) -> None:
            self._response_started = False
            self._is_head = True
            self.send_response(204)
            self._write_cors_headers()
            self.send_header("Content-Length", "0")
            self.end_headers()

        def do_HEAD(self) -> None:
            self._is_head = True
            self._dispatch_get()

        def do_GET(self) -> None:
            self._is_head = False
            self._dispatch_get()

        def _dispatch_get(self) -> None:
            self._response_started = False
            try:
                self._do_get()
            except Exception as exc:
                if isinstance(exc, CLIENT_DISCONNECT_ERRORS):
                    print(f"[client disconnected] {self.path}: {exc}", flush=True)
                    return
                tb = traceback.format_exc()
                if self._response_started:
                    print(f"[proxy error after response started] {self.path}\n{tb}", flush=True)
                    return
                print(f"[proxy error] {self.path}\n{tb}", flush=True)
                provider_id = None
                try:
                    route = resolve_route(urlparse(self.path).path, config)
                    if route:
                        provider_id = route.id
                except Exception:
                    pass
                payload: dict[str, Any] = {
                    "error": f"{type(exc).__name__}: {exc}",
                    "provider": provider_id,
                    "path": self.path,
                }
                if config.server.debug:
                    payload["traceback"] = tb
                self._json(500, payload)

        def _base_url(self) -> str:
            host = self.headers.get("Host") or f"{config.server.host}:{config.server.port}"
            proto = (self.headers.get("X-Forwarded-Proto") or "").split(",", 1)[0].strip().lower()
            if proto not in ("http", "https"):
                proto = "http"
            return f"{proto}://{host}"

        def _do_get(self) -> None:
            parsed = urlparse(self.path)
            path = parsed.path

            if path in ("/robots.txt", "/sitemap.xml", "/llms.txt"):
                base_url = self._base_url()
                if path == "/robots.txt":
                    payload = build_robots_txt(base_url)
                    content_type = "text/plain; charset=utf-8"
                elif path == "/sitemap.xml":
                    payload = build_sitemap_xml(base_url)
                    content_type = "application/xml; charset=utf-8"
                else:
                    payload = build_llms_txt(base_url)
                    content_type = "text/plain; charset=utf-8"
                self._send_bytes(
                    200,
                    payload.encode("utf-8"),
                    content_type=content_type,
                    extra_headers={"X-Content-Type-Options": "nosniff"},
                    cors=False,
                )
                return

            if path == "/":
                lang = select_lang(
                    parse_qs(parsed.query).get("lang", [None])[0],
                    self.headers.get("Accept-Language"),
                )
                body = render_homepage(config, self._base_url(), lang).encode("utf-8")
                self._send_bytes(
                    200,
                    body,
                    content_type="text/html; charset=utf-8",
                    extra_headers={
                        "Vary": "Accept-Language",
                        "X-Content-Type-Options": "nosniff",
                        "Referrer-Policy": "no-referrer",
                        "Content-Security-Policy": (
                            "default-src 'none'; style-src 'unsafe-inline'; "
                            "script-src 'unsafe-inline'; img-src data:"
                        ),
                    },
                    cors=False,
                )
                return

            if path in ("/health", "/livez", "/readyz"):
                self._json(
                    200,
                    {
                        "ok": True,
                        "providers": config.all_route_names(),
                        "default_provider": config.server.default_provider,
                    },
                )
                return

            if path in ("/providers", "/v1/providers"):
                self._json(200, {"providers": config.route_urls()})
                return

            provider = resolve_route(path, config)
            if not provider:
                self._json(
                    404,
                    {
                        "error": "not found",
                        "hint": "use /{provider}/v1/models",
                        "providers": config.all_route_names(),
                    },
                )
                return

            upstream_url = provider.models_url
            req_headers = filter_request_headers(self.headers, provider.default_headers)
            auth_names = config.effective_auth_headers(provider)
            cache_key = (upstream_url, auth_fingerprint(req_headers, auth_names))
            ttl = provider.cache_ttl if provider.cache_ttl is not None else config.server.cache_ttl
            timeout = provider.timeout if provider.timeout is not None else config.defaults.timeout

            cached = cache.get(cache_key, ttl)
            if cached is not None:
                status, up_headers, raw = cached
                print(f"[{provider.id}] cache hit ({len(raw)} bytes)", flush=True)
            else:
                t0 = time.monotonic()
                status, up_headers, raw = fetch_upstream(upstream_url, req_headers, timeout=timeout)
                elapsed = time.monotonic() - t0
                print(
                    f"[{provider.id}] upstream HTTP {status} in {elapsed:.2f}s, {len(raw)} bytes",
                    flush=True,
                )
                if status == 200:
                    cache.set(cache_key, status, up_headers, raw, ttl)

            if status != 200:
                print(f"[{provider.id}] upstream HTTP {status}: {raw[:500]!r}", flush=True)
                if not raw.strip():
                    self._json(
                        status,
                        {
                            "error": f"upstream returned HTTP {status} with empty body",
                            "provider": provider.id,
                            "upstream": upstream_url,
                            "upstream_headers": filter_response_headers(up_headers),
                        },
                    )
                    return
                self._send_bytes(status, raw, extra_headers=up_headers)
                return

            payload = json.loads(raw.decode("utf-8-sig"))
            if not isinstance(payload, (dict, list)):
                raise ValueError("upstream body is not JSON object/list")
            catalog = to_codex_catalog(payload, provider=provider, defaults=config.defaults)
            print(f"[{provider.id}] converted {len(catalog['models'])} models", flush=True)
            self._json(200, catalog, up_headers)

        def do_POST(self) -> None:
            self._json(405, {"error": "method not allowed; GET/HEAD only"})

    return Handler


def create_server(config: AppConfig) -> ThreadingHTTPServer:
    cache = ModelsCache(max_entries=config.server.cache_max_entries)
    handler = make_handler(config, cache)
    return ThreadingHTTPServer((config.server.host, config.server.port), handler)


def serve(config: AppConfig) -> None:
    httpd = create_server(config)
    host, port = httpd.server_address[0], httpd.server_address[1]
    print(f"listening http://{host}:{port}", flush=True)
    routes = "/{provider}/v1/models"
    if config.server.default_provider:
        routes += f", /v1/models -> {config.server.default_provider}"
    print(f"routes: {routes}", flush=True)
    print(f"providers: {', '.join(config.all_route_names())}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nshutting down", flush=True)
    finally:
        httpd.server_close()

# --- cli.py ---
import argparse
import json
import os
import sys
from pathlib import Path



def _add_common_config_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "-c",
        "--config",
        help="Path to a .json or .toml configuration file (or set CONFIG_PATH).",
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="codexcat",
        description="Self-hosted zero-dependency Codex model-catalog converter.",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    sub = parser.add_subparsers(dest="command")

    # serve
    p_serve = sub.add_parser("serve", help="Start the local HTTP proxy server (default).")
    _add_common_config_arg(p_serve)
    p_serve.add_argument("--host", help="Bind host (default: 127.0.0.1).")
    p_serve.add_argument("--port", type=int, help="Bind port (default: 8787).")
    p_serve.add_argument("--default-provider", help="Provider used for /v1/models.")
    p_serve.add_argument("--cache-ttl", type=int, help="Cache TTL in seconds (0 disables).")
    p_serve.add_argument("--cache-max-entries", type=int, help="Max cache entries.")
    p_serve.add_argument("--cors-origin", help="Optional Access-Control-Allow-Origin value.")
    p_serve.add_argument("--debug", action="store_true", help="Include tracebacks in 500 JSON responses.")

    # providers
    p_list = sub.add_parser("providers", help="List configured providers and aliases.")
    _add_common_config_arg(p_list)
    p_list.add_argument("--json", action="store_true", help="Output as JSON.")

    # fetch (offline static catalog generation)
    p_fetch = sub.add_parser(
        "fetch",
        help="Fetch directly from upstream and write a static Codex catalog JSON (no proxy server).",
    )
    _add_common_config_arg(p_fetch)
    p_fetch.add_argument("-p", "--provider", required=True, help="Provider ID or alias.")
    p_fetch.add_argument(
        "--api-key-env",
        help="Environment variable holding the API key (sent as Authorization: Bearer <key>).",
    )
    p_fetch.add_argument(
        "-H",
        "--header",
        action="append",
        default=[],
        metavar="NAME:VALUE",
        help="Additional request header (repeatable).",
    )
    p_fetch.add_argument(
        "-o",
        "--output",
        help="Write catalog JSON to this file instead of stdout.",
    )

    # init (print sample config / Codex snippet)
    p_init = sub.add_parser("init", help="Print a starter config or Codex config.toml snippet.")
    p_init.add_argument(
        "--format",
        choices=["json", "toml", "codex"],
        default="codex",
        help="Output format (default: codex).",
    )
    p_init.add_argument("--provider", default="deepseek", help="Provider ID for the Codex snippet.")
    p_init.add_argument("--port", type=int, default=8787, help="Port for the Codex snippet.")

    # check
    p_check = sub.add_parser("check", help="Validate configuration and print summary.")
    _add_common_config_arg(p_check)

    return parser


def _parse_headers(raw_headers: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for entry in raw_headers:
        if ":" not in entry:
            raise ValueError(f"Invalid header '{entry}'; expected 'Name: Value'")
        name, value = entry.split(":", 1)
        out[name.strip()] = value.strip()
    return out


def _cmd_serve(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    if args.host:
        config.server.host = args.host
    if args.port is not None:
        config.server.port = args.port
    if args.default_provider:
        config.server.default_provider = args.default_provider.lower()
    if args.cache_ttl is not None:
        config.server.cache_ttl = args.cache_ttl
    if args.cache_max_entries is not None:
        config.server.cache_max_entries = args.cache_max_entries
    if args.cors_origin:
        config.server.cors_origin = args.cors_origin
    if args.debug:
        config.server.debug = True
    serve(config)
    return 0


def _cmd_providers(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    if args.json:
        print(json.dumps(config.route_urls(), indent=2, ensure_ascii=False))
        return 0
    for pid in sorted(config.providers):
        prov = config.providers[pid]
        alias_str = f" (aliases: {', '.join(prov.aliases)})" if prov.aliases else ""
        print(f"{pid}{alias_str} -> {prov.models_url}")
    return 0


def _cmd_fetch(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    provider = config.resolve_provider(args.provider)
    if provider is None:
        print(
            f"Unknown provider '{args.provider}'. Available: {', '.join(config.all_route_names())}",
            file=sys.stderr,
        )
        return 2

    extra = _parse_headers(args.header)
    if args.api_key_env:
        token = os.environ.get(args.api_key_env)
        if not token:
            print(f"Environment variable '{args.api_key_env}' is not set or empty.", file=sys.stderr)
            return 2
        extra.setdefault("Authorization", f"Bearer {token}")

    req_headers = filter_request_headers(extra, provider.default_headers)
    timeout = provider.timeout if provider.timeout is not None else config.defaults.timeout
    status, _headers, raw = fetch_upstream(provider.models_url, req_headers, timeout=timeout)
    if status != 200:
        print(f"Upstream returned HTTP {status}: {raw[:500].decode('utf-8', 'replace')}", file=sys.stderr)
        return 1

    payload = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(payload, (dict, list)):
        print("Upstream response is not a JSON object or array.", file=sys.stderr)
        return 1

    catalog = to_codex_catalog(payload, provider=provider, defaults=config.defaults)
    text = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        out_path = Path(args.output).expanduser()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
        print(f"Wrote {len(catalog['models'])} models to {out_path}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


def _cmd_init(args: argparse.Namespace) -> int:
    if args.format == "codex":
        print(
            f"""# Point Codex at your local codexcat instance:
#   uvx codex-model-catalog --port {args.port}
# Or use a custom model provider base URL pointing to your real provider,
# and fetch models from http://127.0.0.1:{args.port}/{args.provider}/v1/models
#
# For static offline mode (no background service):
#   codexcat fetch --provider {args.provider} --api-key-env API_KEY -o ~/.codex/models.json
# Then in ~/.codex/config.toml:
#   model_catalog_json = "/absolute/path/to/.codex/models.json"
"""
        )
        return 0
    if args.format == "json":
        sample = {
            "server": {"host": "127.0.0.1", "port": args.port, "cache_ttl": 300},
            "providers": {
                "my-relay": {
                    "base_url": "https://relay.example.com/v1",
                    "exclude": ["embedding", "tts"],
                    "default_efforts": ["low", "medium", "high"],
                }
            },
        }
        print(json.dumps(sample, indent=2, ensure_ascii=False))
        return 0
    print(
        f"""[server]
host = "127.0.0.1"
port = {args.port}
cache_ttl = 300

[providers.my-relay]
base_url = "https://relay.example.com/v1"
exclude = ["embedding", "tts"]
default_efforts = ["low", "medium", "high"]
"""
    )
    return 0


def _cmd_check(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    print(
        f"Config OK: {len(config.providers)} providers "
        f"({len(config.all_route_names())} routes including aliases), "
        f"listen={config.server.host}:{config.server.port}, "
        f"cache_ttl={config.server.cache_ttl}s"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    args_list = list(sys.argv[1:] if argv is None else argv)
    known = {"serve", "providers", "fetch", "init", "check", "-h", "--help", "-V", "--version"}
    if not args_list or args_list[0] not in known:
        args_list.insert(0, "serve")

    parser = _build_parser()
    args = parser.parse_args(args_list)

    if args.command == "serve":
        return _cmd_serve(args)
    if args.command == "providers":
        return _cmd_providers(args)
    if args.command == "fetch":
        return _cmd_fetch(args)
    if args.command == "init":
        return _cmd_init(args)
    if args.command == "check":
        return _cmd_check(args)
    parser.print_help()
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
