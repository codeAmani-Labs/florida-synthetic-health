import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path

from florida_seed.api import (
    DRUG_NOTICE,
    LiveAPIHandler,
    drugs_document,
    resolve,
    stats_document,
)
from florida_seed.meds import FORMULARY

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "site" / "api" / "v1"
GENERATED = ROOT / "netlify" / "functions" / "generated"


class PayloadContractTests(unittest.TestCase):
    def test_stats_matches_static_json(self):
        static = json.loads((STATIC / "stats.json").read_text(encoding="utf-8"))
        self.assertEqual(stats_document(), static)
        self.assertIs(static["synthetic"], True)

    def test_drugs_matches_static_json_and_formulary(self):
        static = json.loads((STATIC / "drugs.json").read_text(encoding="utf-8"))
        live = drugs_document()
        self.assertEqual(live, static)
        self.assertEqual(live["items"], FORMULARY)
        self.assertEqual(live["count"], 40)
        self.assertIs(live["synthetic"], True)
        self.assertEqual(live["notice"], DRUG_NOTICE)
        for item in live["items"]:
            self.assertTrue(item["ndc_synth"].startswith("99999-"))
            self.assertTrue(item["code"].startswith("SYNTH-RX-"))
            self.assertNotIn("ssn", item)
            self.assertNotIn("patient_id", item)

    def test_function_payloads_match_live_builders(self):
        stats = json.loads((GENERATED / "stats.json").read_text(encoding="utf-8"))
        formulary = json.loads((GENERATED / "formulary.json").read_text(encoding="utf-8"))
        openapi = json.loads((GENERATED / "openapi.json").read_text(encoding="utf-8"))
        self.assertEqual(stats, stats_document())
        self.assertEqual(formulary["items"], drugs_document()["items"])
        self.assertEqual(openapi["yaml"], (STATIC / "openapi.yaml").read_text(encoding="utf-8"))

    def test_stats_identifier_shapes_stay_invalid(self):
        shapes = stats_document()["identifier_shapes"]
        self.assertEqual(shapes["ssn"], "666-xx-xxxx")
        self.assertTrue(shapes["medicaid"].startswith("FLTEST"))
        self.assertIn("SYNTH-", shapes["npi"])
        self.assertTrue(shapes["facility_license"].startswith("TEST-AHCA-"))
        self.assertTrue(shapes["ndc"].startswith("99999-"))


class ResolveTests(unittest.TestCase):
    def test_get_stats_and_drugs(self):
        status, content_type, body = resolve("GET", "/api/v1/stats.json")
        self.assertEqual(status, 200)
        self.assertIn("application/json", content_type)
        self.assertEqual(json.loads(body), stats_document())

        status, content_type, body = resolve("GET", "/api/v1/drugs.json?download=1")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["count"], 40)

    def test_head_openapi(self):
        status, content_type, body = resolve("HEAD", "/api/v1/openapi.yaml")
        self.assertEqual(status, 200)
        self.assertIn("yaml", content_type)
        self.assertEqual(body, b"")

    def test_write_methods_rejected(self):
        status, _, body = resolve("POST", "/api/v1/stats.json")
        self.assertEqual(status, 405)
        payload = json.loads(body)
        self.assertIs(payload["synthetic"], True)
        self.assertEqual(payload["error"], "Method not allowed")

    def test_unknown_path_and_no_patient_dump(self):
        status, _, body = resolve("GET", "/api/v1/patients.json")
        self.assertEqual(status, 404)
        payload = json.loads(body)
        self.assertIs(payload["synthetic"], True)
        self.assertNotIn("items", payload)


class LiveServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), LiveAPIHandler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.port = cls.httpd.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join(timeout=5)

    def _request(self, method: str, path: str):
        conn = HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.request(method, path)
            resp = conn.getresponse()
            body = resp.read()
            return resp.status, dict(resp.getheaders()), body
        finally:
            conn.close()

    def test_live_get_matches_static_contract(self):
        status, headers, body = self._request("GET", "/api/v1/stats.json")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("X-Synthetic"), "true")
        self.assertEqual(json.loads(body), json.loads((STATIC / "stats.json").read_text()))

        status, headers, body = self._request("GET", "/api/v1/drugs.json")
        self.assertEqual(status, 200)
        live = json.loads(body)
        static = json.loads((STATIC / "drugs.json").read_text())
        self.assertEqual(live, static)
        self.assertTrue(all(row["ndc_synth"].startswith("99999-") for row in live["items"]))

    def test_live_openapi_and_method_guard(self):
        status, _, body = self._request("GET", "/api/v1/openapi.yaml")
        self.assertEqual(status, 200)
        self.assertIn(b"Florida Synthetic Health API", body)

        status, _, body = self._request("POST", "/api/v1/drugs.json")
        self.assertEqual(status, 405)
        self.assertIs(json.loads(body)["synthetic"], True)


if __name__ == "__main__":
    unittest.main()
