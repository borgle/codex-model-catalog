"""Server-rendered HTML homepage (usage manual + project landing page)."""

from __future__ import annotations

import html
import re
from importlib import resources
from pathlib import Path

from .config import AppConfig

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
    # 1. Bundled inside wheel (hatch force-include)
    try:
        pkg_file = resources.files("codex_model_catalog").joinpath("homepage.html")
        if pkg_file.is_file():
            return pkg_file.read_text(encoding="utf-8")
    except (FileNotFoundError, ModuleNotFoundError, TypeError):
        pass

    # 2. Source checkout fallback: repo_root/spec/homepage.html
    repo_file = Path(__file__).resolve().parents[2] / "spec" / "homepage.html"
    if repo_file.is_file():
        return repo_file.read_text(encoding="utf-8")

    raise FileNotFoundError("Could not locate homepage.html template")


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
    }

    # Single pass so placeholder-looking text inside dynamic values is never re-expanded.
    return _PLACEHOLDER_RE.sub(
        lambda match: replacements.get(match.group(0), match.group(0)),
        _load_template(),
    )
