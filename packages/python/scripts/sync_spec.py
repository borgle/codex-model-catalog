#!/usr/bin/env python3
"""Copy shared spec/web assets and root LICENSE into packages/python for sdist/wheel builds."""

from __future__ import annotations

import shutil
from pathlib import Path

PY_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PY_ROOT.parents[1]
DATA_DIR = PY_ROOT / "src" / "codex_model_catalog" / "data"

COPIES: list[tuple[Path, Path]] = [
    (REPO_ROOT / "spec" / "providers.json", DATA_DIR / "providers.json"),
    (REPO_ROOT / "web" / "homepage.html", DATA_DIR / "homepage.html"),
    (REPO_ROOT / "web" / "homepage-data.json", DATA_DIR / "homepage-data.json"),
    (REPO_ROOT / "LICENSE", PY_ROOT / "LICENSE"),
]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for src, dst in COPIES:
        shutil.copyfile(src, dst)
        print(f"Synced {src.relative_to(REPO_ROOT)} -> {dst.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
