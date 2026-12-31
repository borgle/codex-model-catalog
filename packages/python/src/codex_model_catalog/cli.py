"""Command-line interface for codexcat (codex-model-catalog)."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__
from .config import load_config
from .convert import to_codex_catalog
from .http_client import fetch_upstream, filter_request_headers
from .server import serve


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
