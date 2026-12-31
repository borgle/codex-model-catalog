"""Convert OpenAI-compatible /models payloads to Codex model catalogs."""

from __future__ import annotations

import re
from typing import Any

from .config import CatalogDefaults, ProviderConfig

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
