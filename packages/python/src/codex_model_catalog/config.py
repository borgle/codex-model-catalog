"""Configuration loading and provider registry."""

from __future__ import annotations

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
    # 1. Bundled inside package data (synced by packages/python/scripts/sync_spec.py)
    try:
        pkg_file = resources.files("codex_model_catalog").joinpath("data/providers.json")
        if pkg_file.is_file():
            return json.loads(pkg_file.read_text(encoding="utf-8"))
    except (FileNotFoundError, ModuleNotFoundError, TypeError):
        pass

    # 2. Source checkout fallback: repo_root/spec/providers.json
    repo_spec = Path(__file__).resolve().parents[4] / "spec" / "providers.json"
    if repo_spec.is_file():
        return json.loads(repo_spec.read_text(encoding="utf-8"))

    raise FileNotFoundError("Could not locate built-in providers.json")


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
