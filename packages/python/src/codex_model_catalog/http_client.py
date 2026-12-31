"""Upstream HTTP client, header filtering, decoding, and bounded thread-safe cache."""

from __future__ import annotations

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
