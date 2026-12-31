"""Tests for codex-model-catalog (runnable with unittest or pytest)."""

from __future__ import annotations

import gzip
import http.client
import json
import re
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

PY_ROOT = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[3]
FIXTURES_DIR = ROOT / "spec" / "fixtures"
SRC_DIR = PY_ROOT / "src"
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
from codex_model_catalog.homepage import render_homepage, select_lang  # noqa: E402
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


class HomepageTests(unittest.TestCase):
    def _start(self, default_provider: str | None = None) -> tuple[ThreadingHTTPServer, int]:
        env = {"LISTEN_HOST": "127.0.0.1", "LISTEN_PORT": "0"}
        if default_provider:
            env["DEFAULT_PROVIDER"] = default_provider
        server = create_server(load_config(env=env))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server, server.server_address[1]

    def test_select_lang_rules(self) -> None:
        self.assertEqual(select_lang("ZH-cn", "en-US"), "zh")
        self.assertEqual(select_lang(None, "zh-CN,zh;q=0.9,en;q=0.8"), "zh")
        self.assertEqual(select_lang(None, "en-US,en;q=0.9,zh;q=0.8"), "en")
        self.assertEqual(select_lang("fr", "zh-TW"), "zh")
        self.assertEqual(select_lang(None, "fr-FR,de;q=0.8"), "en")
        self.assertEqual(select_lang(None, None), "en")

    def test_render_escapes_dynamic_values(self) -> None:
        cfg = load_config(include_env=False)
        cfg.providers["deepseek"].aliases = ["<b>&\"'"]
        html = render_homepage(cfg, 'http://x/<script>"', "en")
        self.assertNotIn('<script>"', html)
        self.assertEqual(html.count("<script>"), 1)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("&quot;", html)
        self.assertIn("&lt;b&gt;&amp;&quot;&#x27;", html)

        hostile = 'http://x/</script><script>alert(1)</script>'
        hostile_html = render_homepage(cfg, hostile, "en")
        self.assertNotIn("<script>alert(1)", hostile_html)
        match = re.search(r'<script type="application/ld\+json">(.*?)</script>', hostile_html, re.DOTALL)
        assert match is not None
        ld = json.loads(match.group(1))
        self.assertTrue(any(item["@type"] == "SoftwareApplication" for item in ld["@graph"]))

    def test_render_without_default_provider(self) -> None:
        cfg = load_config(include_env=False)
        html = render_homepage(cfg, "http://127.0.0.1:8787", "zh")
        self.assertIn("http://127.0.0.1:8787/&lt;provider&gt;/v1/models", html)
        self.assertIn("deepseek", html)
        self.assertIn(">—<", html)

    def test_provider_selector_renders_options_and_tokens(self) -> None:
        cfg = load_config(include_env=False)
        cfg.providers["deepseek"].aliases = ['<b>&"']
        html = render_homepage(cfg, "http://127.0.0.1:8787", "en")
        self.assertEqual(html.count("<select data-provider-select>"), 2)
        self.assertIn(
            '<option value="deepseek" data-base-url="https://api.deepseek.com/v1" '
            'data-env-key="DEEPSEEK_API_KEY" selected>deepseek (&lt;b&gt;&amp;&quot;)</option>',
            html,
        )
        self.assertIn(
            '<option value="moonshot" data-base-url="https://api.moonshot.cn/v1" '
            'data-env-key="MOONSHOT_API_KEY">moonshot (kimi)</option>',
            html,
        )
        self.assertIn(
            '<option value="opencode-go" data-base-url="https://opencode.ai/inference/go/v1" '
            'data-env-key="OPENCODE_GO_API_KEY">opencode-go</option>',
            html,
        )
        self.assertIn("<span data-provider-token>deepseek</span>", html)
        self.assertIn(
            "<span data-provider-base-url>https://api.deepseek.com/v1</span>", html
        )
        self.assertIn("<span data-provider-env-key>DEEPSEEK_API_KEY</span>", html)

    def test_three_steps_describe_online_codex_usage(self) -> None:
        cfg = load_config(include_env=False)
        html = render_homepage(cfg, "http://127.0.0.1:8787", "zh")
        step_blocks = re.findall(r'<ol class="steps">(.*?)</ol>', html, re.DOTALL)
        self.assertEqual(len(step_blocks), 2)
        for block in step_blocks:
            self.assertIn("model_catalog_url", block)
            self.assertNotIn("model_catalog_json", block)
            self.assertNotIn("codexcat fetch", block)
        self.assertIn("model_catalog_json", html)
        self.assertIn("codexcat fetch", html)

    def test_head_metadata_and_jsonld(self) -> None:
        server, port = self._start("deepseek")
        try:
            base = f"http://127.0.0.1:{port}"
            req = urllib.request.Request(base + "/", headers={"Accept-Language": "zh-CN"})
            with urllib.request.urlopen(req) as r:
                html = r.read().decode("utf-8")
            self.assertIn("<title>codexcat — Codex 模型目录转换服务", html)
            self.assertIn('<meta name="description" content="codexcat（codex-model-catalog）', html)
            self.assertIn(f'<link rel="canonical" href="{base}/?lang=zh">', html)
            self.assertIn(f'<link rel="alternate" hreflang="en" href="{base}/?lang=en">', html)
            self.assertIn(f'<link rel="alternate" hreflang="zh-CN" href="{base}/?lang=zh">', html)
            self.assertIn(f'<link rel="alternate" hreflang="x-default" href="{base}/">', html)
            self.assertIn('<meta property="og:type" content="website">', html)
            self.assertIn('<meta property="og:locale" content="zh_CN">', html)
            self.assertIn('<meta property="og:locale:alternate" content="en_US">', html)
            self.assertIn('<meta name="twitter:card" content="summary">', html)
            self.assertIn('rel="icon"', html)
            self.assertIn('href="/llms.txt"', html)
            self.assertIn("常见问题", html)
            self.assertIn("codexcat 是什么？", html)
            match = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.DOTALL)
            self.assertIsNotNone(match)
            assert match is not None
            graph = json.loads(match.group(1))["@graph"]
            app = next(item for item in graph if item["@type"] == "SoftwareApplication")
            faq = next(item for item in graph if item["@type"] == "FAQPage")
            self.assertEqual(app["name"], "codexcat")
            self.assertEqual(faq["inLanguage"], "zh-CN")
            self.assertGreaterEqual(len(faq["mainEntity"]), 5)
            self.assertEqual(faq["mainEntity"][0]["@type"], "Question")

            req_en = urllib.request.Request(base + "/?lang=en", headers={"Accept-Language": "zh-CN"})
            with urllib.request.urlopen(req_en) as r:
                html_en = r.read().decode("utf-8")
            self.assertIn("<title>codexcat — Codex model catalog proxy", html_en)
            self.assertIn('<meta property="og:locale" content="en_US">', html_en)
            self.assertIn("What is codexcat?", html_en)
            match_en = re.search(r'<script type="application/ld\+json">(.*?)</script>', html_en, re.DOTALL)
            assert match_en is not None
            graph_en = json.loads(match_en.group(1))["@graph"]
            faq_en = next(item for item in graph_en if item["@type"] == "FAQPage")
            self.assertEqual(faq_en["inLanguage"], "en")
        finally:
            server.shutdown()
            server.server_close()

    def test_crawler_endpoints(self) -> None:
        server, port = self._start("deepseek")
        try:
            base = f"http://127.0.0.1:{port}"
            with urllib.request.urlopen(base + "/robots.txt") as r:
                self.assertTrue(r.headers["Content-Type"].startswith("text/plain"))
                robots = r.read().decode("utf-8")
            self.assertIn("Allow: /", robots)
            self.assertIn("Disallow: /*/v1/models", robots)
            self.assertIn(f"Sitemap: {base}/sitemap.xml", robots)

            with urllib.request.urlopen(base + "/sitemap.xml") as r:
                self.assertTrue(r.headers["Content-Type"].startswith("application/xml"))
                sitemap_text = r.read().decode("utf-8")
            self.assertTrue(sitemap_text.startswith('<?xml version="1.0" encoding="UTF-8"?>'))
            self.assertIn("<urlset", sitemap_text)
            self.assertIn(f"<loc>{base}/?lang=en</loc>", sitemap_text)
            self.assertIn(f"<loc>{base}/?lang=zh</loc>", sitemap_text)
            self.assertIn(f"{base}/?lang=en", sitemap_text)
            self.assertIn(f"{base}/?lang=zh", sitemap_text)
            self.assertIn('hreflang="zh-CN"', sitemap_text)

            with urllib.request.urlopen(base + "/llms.txt") as r:
                self.assertTrue(r.headers["Content-Type"].startswith("text/plain"))
                llms = r.read().decode("utf-8")
            self.assertIn("# codexcat", llms)
            self.assertIn("model_catalog_url", llms)
            self.assertIn(base, llms)
            self.assertIn("https://github.com/borgle/codex-model-catalog", llms)
            self.assertIn("## FAQ", llms)

            req_head = urllib.request.Request(base + "/robots.txt", method="HEAD")
            with urllib.request.urlopen(req_head) as r:
                self.assertEqual(r.status, 200)
                self.assertEqual(r.read(), b"")
        finally:
            server.shutdown()
            server.server_close()

    def test_render_does_not_reexpand_placeholders(self) -> None:
        cfg = load_config(include_env=False)
        html = render_homepage(cfg, "http://x/{{PROVIDER_LIST}}", "en")
        # The list appears once per locale block (zh + en), not in URL placeholders.
        self.assertEqual(html.count("<li><code>"), 2 * len(cfg.providers))
        self.assertIn("http://x/{{PROVIDER_LIST}}", html)

    def test_root_serves_html_with_dynamic_config(self) -> None:
        server, port = self._start("deepseek")
        try:
            base = f"http://127.0.0.1:{port}"
            req = urllib.request.Request(base + "/", headers={"Accept-Language": "zh-CN,zh;q=0.9"})
            with urllib.request.urlopen(req) as r:
                self.assertEqual(r.status, 200)
                self.assertTrue(r.headers["Content-Type"].startswith("text/html"))
                self.assertEqual(r.headers["X-Content-Type-Options"], "nosniff")
                self.assertEqual(r.headers["Vary"], "Accept-Language")
                self.assertIn("default-src 'none'", r.headers["Content-Security-Policy"])
                html = r.read().decode("utf-8")
            self.assertIn("https://github.com/borgle/codex-model-catalog/issues", html)
            self.assertIn('lang="zh"', html)
            self.assertIn('data-locale="en"', html)
            self.assertIn(base, html)
            self.assertIn("deepseek", html)
            self.assertIn("kimi", html)
            self.assertIn("codexcat fetch", html)
            ids = re.findall(r'\bid="([^"]+)"', html)
            self.assertEqual(len(ids), len(set(ids)))

            req_en = urllib.request.Request(base + "/?lang=en", headers={"Accept-Language": "zh-CN"})
            with urllib.request.urlopen(req_en) as r:
                self.assertIn('data-lang="en"', r.read().decode("utf-8"))

            req_head = urllib.request.Request(base + "/", method="HEAD")
            with urllib.request.urlopen(req_head) as r:
                self.assertEqual(r.status, 200)
                self.assertTrue(r.headers["Content-Type"].startswith("text/html"))
                self.assertEqual(r.read(), b"")

            for path in ("/health", "/livez", "/readyz"):
                with urllib.request.urlopen(base + path) as r:
                    self.assertTrue(json.loads(r.read())["ok"])
                    self.assertTrue(r.headers["Content-Type"].startswith("application/json"))
        finally:
            server.shutdown()
            server.server_close()

    def test_root_proto_and_escaping_from_headers(self) -> None:
        server, port = self._start()
        try:
            base = f"http://127.0.0.1:{port}"
            req = urllib.request.Request(base + "/", headers={"X-Forwarded-Proto": "javascript"})
            with urllib.request.urlopen(req) as r:
                html = r.read().decode("utf-8")
            self.assertIn(base, html)
            self.assertNotIn("javascript://", html)
            req_https = urllib.request.Request(
                base + "/", headers={"X-Forwarded-Proto": "https, http", "Host": f"example.test:{port}"}
            )
            with urllib.request.urlopen(req_https) as r:
                html = r.read().decode("utf-8")
            self.assertIn(f"https://example.test:{port}", html)
            req_upper = urllib.request.Request(
                base + "/", headers={"X-Forwarded-Proto": "HTTPS", "Host": f"upper.test:{port}"}
            )
            with urllib.request.urlopen(req_upper) as r:
                html = r.read().decode("utf-8")
            self.assertIn(f"https://upper.test:{port}", html)

            conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            try:
                conn.putrequest("GET", "/", skip_host=True)
                conn.putheader("Host", "evil<script>")
                conn.endheaders()
                resp = conn.getresponse()
                html = resp.read().decode("utf-8")
            finally:
                conn.close()
            self.assertNotIn("evil<script>", html)
            self.assertIn("evil&lt;script&gt;", html)
        finally:
            server.shutdown()
            server.server_close()


class StandaloneHomepageTests(unittest.TestCase):
    def test_standalone_renders_homepage(self) -> None:
        import importlib.util

        builder_path = ROOT / "scripts" / "build_standalone.py"
        builder_spec = importlib.util.spec_from_file_location("build_standalone", builder_path)
        assert builder_spec is not None and builder_spec.loader is not None
        builder_mod = importlib.util.module_from_spec(builder_spec)
        builder_spec.loader.exec_module(builder_mod)

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "codexcat.py"
            builder_mod.build(path)
            spec = importlib.util.spec_from_file_location("codexcat_standalone", path)
            assert spec is not None and spec.loader is not None
            mod = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = mod
            spec.loader.exec_module(mod)
            cfg = mod.load_config(include_env=False)
            html = mod.render_homepage(cfg, "http://127.0.0.1:8787", "zh")
            self.assertIn("http://127.0.0.1:8787", html)
            self.assertIn("codexcat fetch", html)

            server = mod.create_server(cfg)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{server.server_address[1]}/") as r:
                    self.assertTrue(r.headers["Content-Type"].startswith("text/html"))
                    self.assertIn("codexcat fetch", r.read().decode("utf-8"))
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
