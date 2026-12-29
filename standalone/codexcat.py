#!/usr/bin/env python3
"""
Standalone single-file build of codex-model-catalog (codexcat).
Generated from src/codex_model_catalog + spec/providers.json by scripts/build_standalone.py.
Zero third-party dependencies. Runs on Python 3.10+ (TOML configs require 3.11+).
"""

from __future__ import annotations

__version__ = "0.1.0"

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

# --- server.py ---
import json
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlparse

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

        def _do_get(self) -> None:
            path = urlparse(self.path).path

            if path in ("/", "/health", "/livez", "/readyz"):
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
