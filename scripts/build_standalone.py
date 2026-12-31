#!/usr/bin/env python3
"""Bundle packages/python/src/codex_model_catalog + spec/web assets into a single auditable Python file."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "packages" / "python" / "src" / "codex_model_catalog"
SPEC = ROOT / "spec" / "providers.json"
HOMEPAGE = ROOT / "web" / "homepage.html"
HOME_DATA = ROOT / "web" / "homepage-data.json"
OUT = ROOT / "standalone" / "codexcat.py"

MODULE_ORDER = ["config.py", "convert.py", "http_client.py", "homepage.py", "server.py", "cli.py"]


def strip_module_boilerplate(source: str) -> str:
    # Remove multi-line relative import blocks first (e.g. from .http_client import (\n...\n))
    source = re.sub(r"^from \.[a-z_]+ import \([^)]*\)\s*\n?", "", source, flags=re.MULTILINE)
    lines = source.splitlines()
    out: list[str] = []
    skip_docstring = True
    in_docstring = False
    for line in lines:
        stripped = line.strip()
        if skip_docstring:
            if not stripped:
                continue
            if stripped.startswith('"""') or stripped.startswith("'''"):
                quote = stripped[:3]
                if stripped.count(quote) >= 2 and len(stripped) > 3:
                    skip_docstring = False
                    continue
                in_docstring = True
                skip_docstring = False
                continue
            skip_docstring = False
        if in_docstring:
            if '"""' in line or "'''" in line:
                in_docstring = False
            continue
        if stripped.startswith("from __future__ import "):
            continue
        if re.match(r"^from \.[a-z_]+ import ", stripped):
            continue
        if re.match(r"^from \. import ", stripped):
            continue
        out.append(line)
    return "\n".join(out).strip()


def extract_version() -> str:
    init_text = (SRC / "__init__.py").read_text(encoding="utf-8")
    match = re.search(r'^__version__\s*=\s*"([^"]+)"', init_text, flags=re.MULTILINE)
    return match.group(1) if match else "0.0.0"


def build(out: Path = OUT) -> None:
    providers_data = json.loads(SPEC.read_text(encoding="utf-8"))
    homepage_text = HOMEPAGE.read_text(encoding="utf-8")
    homepage_data = json.loads(HOME_DATA.read_text(encoding="utf-8"))
    version = extract_version()
    providers_literal = json.dumps(providers_data, indent=2, ensure_ascii=False)
    providers_literal = providers_literal.replace(": true", ": True").replace(": false", ": False").replace(": null", ": None")
    homepage_data_literal = json.dumps(homepage_data, indent=2, ensure_ascii=False)
    homepage_data_literal = homepage_data_literal.replace(": true", ": True").replace(": false", ": False").replace(": null", ": None")

    parts = [
        "#!/usr/bin/env python3",
        '"""',
        "Standalone single-file build of codex-model-catalog (codexcat).",
        "Generated from packages/python/src/codex_model_catalog + spec/web assets by scripts/build_standalone.py.",
        "Zero third-party dependencies. Runs on Python 3.10+ (TOML configs require 3.11+).",
        '"""',
        "",
        "from __future__ import annotations",
        "",
        f'__version__ = "{version}"',
        "",
        f"BUILTIN_CONFIG = {providers_literal}",
        "",
        f"EMBEDDED_HOMEPAGE_TEMPLATE = {homepage_text!r}",
        "",
        f"EMBEDDED_HOMEPAGE_DATA = {homepage_data_literal}",
        "",
    ]

    for name in MODULE_ORDER:
        code = strip_module_boilerplate((SRC / name).read_text(encoding="utf-8"))
        if name == "config.py":
            code = re.sub(
                r"def _load_builtin_raw\(\) -> dict\[str, Any\]:.*?(?=\n\ndef )",
                "def _load_builtin_raw() -> dict[str, Any]:\n    return json.loads(json.dumps(BUILTIN_CONFIG))",
                code,
                flags=re.DOTALL,
            )
        if name == "homepage.py":
            code = re.sub(
                r"def _load_template\(\) -> str:.*?(?=\n\ndef )",
                "def _load_template() -> str:\n    return EMBEDDED_HOMEPAGE_TEMPLATE",
                code,
                flags=re.DOTALL,
            )
            code = re.sub(
                r"def _load_site_data\(\) -> dict:.*?(?=\n\ndef )",
                "def _load_site_data() -> dict:\n    return EMBEDDED_HOMEPAGE_DATA",
                code,
                flags=re.DOTALL,
            )
        parts.append(f"# --- {name} ---")
        parts.append(code)
        parts.append("")

    parts.append('if __name__ == "__main__":')
    parts.append("    raise SystemExit(main())")
    parts.append("")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parts), encoding="utf-8", newline="\n")
    print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    build()
