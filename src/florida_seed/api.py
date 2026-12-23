"""Live read-only API for the public synthetic resources.

Serves the same documents as the static files under site/api/v1.
Invented fixtures only — not PHI, not a patient dump, no database.
"""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .meds import FORMULARY

ROOT = Path(__file__).resolve().parents[2]
OPENAPI_PATH = ROOT / "site" / "api" / "v1" / "openapi.yaml"

DRUG_NOTICE = "Invented generics. Not real INNs or marketed products. Not PHI."

STATS: dict[str, Any] = {
    "synthetic": True,
    "seed_default": 42,
    "counts": {
        "patients": 10000,
        "group_homes": 800,
        "providers": 2500,
        "clinics": 400,
        "pharmacies": 300,
        "drug_catalog": 40,
        "medications": 40000,
    },
    "identifier_shapes": {
        "ssn": "666-xx-xxxx",
        "medicaid": "FLTEST########",
        "npi": "SYNTH-IND-|SYNTH-ORG-",
        "facility_license": "TEST-AHCA-#####",
        "ndc": "99999-xxxx-xx",
    },
}


def stats_document() -> dict[str, Any]:
    """Default seed counts and identifier shapes."""
    return json.loads(json.dumps(STATS))


def drugs_document() -> dict[str, Any]:
    """Fake generic formulary assembled from the in-repo catalog."""
    items = [dict(row) for row in FORMULARY]
    return {
        "resource": "DrugCatalog",
        "synthetic": True,
        "notice": DRUG_NOTICE,
        "count": len(items),
        "items": items,
    }


def openapi_document() -> str:
    return OPENAPI_PATH.read_text(encoding="utf-8")


def dumps(doc: dict[str, Any]) -> str:
    return json.dumps(doc, indent=2, ensure_ascii=True) + "\n"


def write_static_json(out_dir: Path | None = None) -> Path:
    """Refresh the GitHub Pages JSON files from the live builders."""
    dest = out_dir or (ROOT / "site" / "api" / "v1")
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "stats.json").write_text(dumps(stats_document()), encoding="utf-8")
    (dest / "drugs.json").write_text(dumps(drugs_document()), encoding="utf-8")
    return dest


def _json_bytes(doc: dict[str, Any]) -> bytes:
    return json.dumps(doc, ensure_ascii=True).encode("utf-8")


def resolve(method: str, path: str) -> tuple[int, str, bytes]:
    """Map a request to (status, content_type, body)."""
    parsed = urlparse(path)
    route = parsed.path.rstrip("/") or "/"
    verb = method.upper()

    routes = {
        "/api/v1/stats.json": ("application/json; charset=utf-8", lambda: _json_bytes(stats_document())),
        "/api/v1/drugs.json": ("application/json; charset=utf-8", lambda: _json_bytes(drugs_document())),
        "/api/v1/openapi.yaml": ("application/yaml; charset=utf-8", lambda: openapi_document().encode("utf-8")),
    }

    if route not in routes:
        body = _json_bytes({
            "synthetic": True,
            "error": "Not found",
            "notice": "Read-only synthetic resources only. Not PHI.",
        })
        return 404, "application/json; charset=utf-8", body

    if verb not in ("GET", "HEAD"):
        body = _json_bytes({
            "synthetic": True,
            "error": "Method not allowed",
            "notice": "This API is read-only.",
        })
        return 405, "application/json; charset=utf-8", body

    content_type, builder = routes[route]
    payload = builder()
    if verb == "HEAD":
        return 200, content_type, b""
    return 200, content_type, payload


class LiveAPIHandler(BaseHTTPRequestHandler):
    server_version = "florida-synthetic-health/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Synthetic", "true")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        status, content_type, body = resolve("GET", self.path)
        self._send(status, content_type, body)

    def do_HEAD(self) -> None:  # noqa: N802
        status, content_type, body = resolve("HEAD", self.path)
        self._send(status, content_type, body)

    def do_POST(self) -> None:  # noqa: N802
        status, content_type, body = resolve("POST", self.path)
        self._send(status, content_type, body)

    def do_PUT(self) -> None:  # noqa: N802
        status, content_type, body = resolve("PUT", self.path)
        self._send(status, content_type, body)

    def do_PATCH(self) -> None:  # noqa: N802
        status, content_type, body = resolve("PATCH", self.path)
        self._send(status, content_type, body)

    def do_DELETE(self) -> None:  # noqa: N802
        status, content_type, body = resolve("DELETE", self.path)
        self._send(status, content_type, body)


def serve(host: str, port: int) -> None:
    httpd = ThreadingHTTPServer((host, port), LiveAPIHandler)
    print(f"live synthetic API on http://{host}:{port}/api/v1/stats.json")
    print("read-only · invented fixtures · not PHI")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        httpd.server_close()
