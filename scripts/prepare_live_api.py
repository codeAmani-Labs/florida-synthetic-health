#!/usr/bin/env python3
"""Refresh static JSON and Netlify Function payloads from the Python catalog."""

from __future__ import annotations

import json
from pathlib import Path

from florida_seed.api import (
    drugs_document,
    dumps,
    openapi_document,
    stats_document,
    write_static_json,
)

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    write_static_json(ROOT / "site" / "api" / "v1")
    generated = ROOT / "netlify" / "functions" / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    (generated / "stats.json").write_text(dumps(stats_document()), encoding="utf-8")
    (generated / "formulary.json").write_text(
        dumps({"items": drugs_document()["items"]}),
        encoding="utf-8",
    )
    (generated / "openapi.json").write_text(
        json.dumps({"yaml": openapi_document()}, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
    print("prepared live API payloads")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
