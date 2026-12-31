"""Allow running with ``python -m codex_model_catalog``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
