"""Threaded HTTP server exposing Codex model catalog endpoints."""

from __future__ import annotations

import json
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from .config import AppConfig, ProviderConfig
from .convert import to_codex_catalog
from .homepage import (
    build_llms_txt,
    build_robots_txt,
    build_sitemap_xml,
    render_homepage,
    select_lang,
)
from .http_client import (
    ModelsCache,
    auth_fingerprint,
    fetch_upstream,
    filter_request_headers,
    filter_response_headers,
)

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
