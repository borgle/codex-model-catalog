"""Tests for codex-model-catalog (runnable with unittest or pytest)."""

from __future__ import annotations

import gzip
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = ROOT / "spec" / "fixtures"
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from codex_model_catalog.config import (  # noqa: E402
    CatalogDefaults,
    ProviderConfig,
    load_config,
)
from codex_model_catalog.convert import to_codex_catalog  # noqa: E402
from codex_model_catalog.http_client import (  # noqa: E402
    ModelsCache,
    auth_fingerprint,
    decode_content_encoding,
    filter_request_headers,
)
from codex_model_catalog.server import create_server, resolve_route  # noqa: E402


class FixtureConformanceTests(unittest.TestCase):
    def test_shared_fixtures(self) -> None:
        fixture_files = sorted(FIXTURES_DIR.glob("*.json"))
        self.assertGreater(len(fixture_files), 0)
        for path in fixture_files:
            with self.subTest(fixture=path.name):
                fixture = json.loads(path.read_text(encoding="utf-8"))
                pcfg = fixture.get("provider_config") or {}
                provider = ProviderConfig(
                    id="test",
                    models_url="https://example.com/v1/models",
                    include=pcfg.get("include", []),
                    exclude=pcfg.get("exclude", []),
                    default_efforts=pcfg.get("default_efforts"),
                    preferred_default_effort=pcfg.get("preferred_default_effort"),
                    base_instructions_template=pcfg.get("base_instructions_template"),
                    model_overrides=pcfg.get("model_overrides", {}),
                )
                actual = to_codex_catalog(
                    fixture["input"],
                    provider=provider,
                    defaults=CatalogDefaults(),
                )
                self.assertEqual(actual, fixture["expected"])


class ConfigTests(unittest.TestCase):
    def test_builtin_aliases(self) -> None:
        cfg = load_config(include_env=False)
        self.assertIsNotNone(cfg.resolve_provider("moonshot"))
        self.assertIsNotNone(cfg.resolve_provider("kimi"))
        self.assertEqual(
            cfg.resolve_provider("moonshot").models_url,  # type: ignore[union-attr]
            cfg.resolve_provider("kimi").models_url,  # type: ignore[union-attr]
        )
        self.assertEqual(
            cfg.resolve_provider("dashscope").models_url,  # type: ignore[union-attr]
            cfg.resolve_provider("qwen").models_url,  # type: ignore[union-attr]
        )

    def test_env_overrides(self) -> None:
        cfg = load_config(
            env={
                "LISTEN_HOST": "0.0.0.0",
                "LISTEN_PORT": "9999",
                "MODELS_CACHE_TTL": "0",
                "DEFAULT_PROVIDER": "deepseek",
                "PROVIDER_MY_CUSTOM_MODELS_URL": "https://custom.example.com/v1/models",
            }
        )
        self.assertEqual(cfg.server.host, "0.0.0.0")
        self.assertEqual(cfg.server.port, 9999)
        self.assertEqual(cfg.server.cache_ttl, 0)
        self.assertEqual(cfg.server.default_provider, "deepseek")
        custom = cfg.resolve_provider("my-custom")
        self.assertIsNotNone(custom)
        self.assertEqual(custom.models_url, "https://custom.example.com/v1/models")  # type: ignore[union-attr]

    def test_json_config_file(self) -> None:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            json.dump(
                {
                    "server": {"port": 9001, "cache_max_entries": 10},
                    "providers": {
                        "local-relay": {
                            "base_url": "https://relay.example.com/v1/",
                            "aliases": ["lr"],
                            "exclude": ["embed"],
                        }
                    },
                },
                tmp,
            )
            tmp_path = Path(tmp.name)
        try:
            cfg = load_config(tmp_path, include_env=False)
            self.assertEqual(cfg.server.port, 9001)
            self.assertEqual(cfg.server.cache_max_entries, 10)
            prov = cfg.resolve_provider("lr")
            self.assertIsNotNone(prov)
            self.assertEqual(prov.models_url, "https://relay.example.com/v1/models")  # type: ignore[union-attr]
            self.assertEqual(prov.exclude, ["embed"])  # type: ignore[union-attr]
        finally:
            tmp_path.unlink(missing_ok=True)


class HttpHelpersTests(unittest.TestCase):
    def test_auth_fingerprint_order_independent(self) -> None:
        auth = {"authorization", "x-api-key"}
        h1 = {"Authorization": "Bearer abc", "X-API-Key": "k1", "User-Agent": "a"}
        h2 = {"x-api-key": "k1", "authorization": "Bearer abc", "User-Agent": "b"}
        self.assertEqual(auth_fingerprint(h1, auth), auth_fingerprint(h2, auth))
        h3 = {"Authorization": "Bearer different", "X-API-Key": "k1"}
        self.assertNotEqual(auth_fingerprint(h1, auth), auth_fingerprint(h3, auth))

    def test_cache_eviction_and_disable(self) -> None:
        cache = ModelsCache(max_entries=2)
        cache.set(("u", "1"), 200, {}, b"a", ttl=60)
        cache.set(("u", "2"), 200, {}, b"b", ttl=60)
        cache.set(("u", "3"), 200, {}, b"c", ttl=60)
        self.assertEqual(len(cache), 2)
        self.assertIsNone(cache.get(("u", "1"), ttl=60))
        self.assertIsNotNone(cache.get(("u", "2"), ttl=60))
        self.assertIsNone(cache.get(("u", "2"), ttl=0))

    def test_decode_gzip(self) -> None:
        compressed = gzip.compress(b'{"data":[]}')
        self.assertEqual(
            decode_content_encoding(compressed, {"Content-Encoding": "gzip"}),
            b'{"data":[]}',
        )

    def test_filter_request_headers_strips_hop_by_hop_and_accept_encoding(self) -> None:
        out = filter_request_headers(
            {
                "Host": "localhost:8787",
                "Accept-Encoding": "gzip, br",
                "Authorization": "Bearer secret",
            },
            default_headers={"X-Custom": "1"},
        )
        self.assertNotIn("Host", out)
        self.assertNotIn("Accept-Encoding", out)
        self.assertEqual(out["Authorization"], "Bearer secret")
        self.assertEqual(out["X-Custom"], "1")
        self.assertEqual(out["Accept"], "application/json")


class ServerIntegrationTests(unittest.TestCase):
    def test_end_to_end_proxy_and_cache(self) -> None:
        calls = {"count": 0, "auth": None}

        class MockUpstream(BaseHTTPRequestHandler):
            def log_message(self, fmt: str, *args: object) -> None:
                pass

            def do_GET(self) -> None:
                calls["count"] += 1
                calls["auth"] = self.headers.get("Authorization")
                if self.path == "/v1/models":
                    body = json.dumps({"data": [{"id": "mock-model", "context_window": 32000}]}).encode()
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    self.send_response(401)
                    self.end_headers()

        upstream = ThreadingHTTPServer(("127.0.0.1", 0), MockUpstream)
        u_port = upstream.server_address[1]
        u_thread = threading.Thread(target=upstream.serve_forever, daemon=True)
        u_thread.start()

        cfg = load_config(
            env={
                "LISTEN_HOST": "127.0.0.1",
                "LISTEN_PORT": "0",
                "MODELS_CACHE_TTL": "60",
                "DEFAULT_PROVIDER": "mock",
                "PROVIDER_MOCK_MODELS_URL": f"http://127.0.0.1:{u_port}/v1/models",
            }
        )
        proxy = create_server(cfg)
        p_port = proxy.server_address[1]
        p_thread = threading.Thread(target=proxy.serve_forever, daemon=True)
        p_thread.start()

        try:
            self.assertIsNotNone(resolve_route("/v1/models", cfg))

            # Health check
            with urllib.request.urlopen(f"http://127.0.0.1:{p_port}/health") as r:
                self.assertEqual(r.status, 200)
                self.assertTrue(json.loads(r.read())["ok"])

            # HEAD support
            req_head = urllib.request.Request(f"http://127.0.0.1:{p_port}/health", method="HEAD")
            with urllib.request.urlopen(req_head) as r:
                self.assertEqual(r.status, 200)

            # First proxy request
            req = urllib.request.Request(
                f"http://127.0.0.1:{p_port}/mock/v1/models",
                headers={"Authorization": "Bearer test-token"},
            )
            with urllib.request.urlopen(req) as r:
                data = json.loads(r.read())
            self.assertEqual(data["models"][0]["slug"], "mock-model")
            self.assertEqual(calls["auth"], "Bearer test-token")
            self.assertEqual(calls["count"], 1)

            # Second request via /v1/models (default provider) hits cache
            req2 = urllib.request.Request(
                f"http://127.0.0.1:{p_port}/v1/models",
                headers={"Authorization": "Bearer test-token"},
            )
            with urllib.request.urlopen(req2) as r:
                data2 = json.loads(r.read())
            self.assertEqual(data2["models"][0]["slug"], "mock-model")
            self.assertEqual(calls["count"], 1)

            # Unknown provider returns 404
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(f"http://127.0.0.1:{p_port}/nope/v1/models")
            self.assertEqual(ctx.exception.code, 404)

            # Traceback hidden when debug=False
            with patch(
                "codex_model_catalog.server.fetch_upstream",
                side_effect=RuntimeError("boom"),
            ):
                req_err = urllib.request.Request(
                    f"http://127.0.0.1:{p_port}/mock/v1/models",
                    headers={"Authorization": "Bearer trigger-error"},
                )
                with self.assertRaises(urllib.error.HTTPError) as ctx_err:
                    urllib.request.urlopen(req_err)
                self.assertEqual(ctx_err.exception.code, 500)
                err_body = json.loads(ctx_err.exception.read())
                self.assertNotIn("traceback", err_body)
        finally:
            proxy.shutdown()
            proxy.server_close()
            upstream.shutdown()
            upstream.server_close()


if __name__ == "__main__":
    unittest.main()
