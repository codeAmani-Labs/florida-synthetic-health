"""Live read against the synthetic reader role. Skipped unless the URL is in the environment."""

from __future__ import annotations

import os
import unittest

from florida_seed.meds import FORMULARY


READER = os.environ.get("NEON_SYNTHETIC_DATABASE_URL_READER", "").strip()


def _refused(url: str) -> bool:
    lower = url.lower()
    return "medtrack" in lower or "steep-water-27074984" in lower or "/dosevault_synthetic" not in url


@unittest.skipUnless(READER, "NEON_SYNTHETIC_DATABASE_URL_READER is not set")
class ReaderDatabaseTests(unittest.TestCase):
    def test_reader_selects_catalog_and_cannot_write(self):
        if _refused(READER):
            self.fail("refusing production or unexpected database")
        import psycopg

        with psycopg.connect(READER, connect_timeout=20) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_user")
                user = cur.fetchone()[0]
                self.assertEqual(user, "dosevault_api_reader")
                cur.execute(
                    """
                    SELECT
                      (SELECT seed FROM seed_meta WHERE id = 1),
                      (SELECT count(*) FROM patients),
                      (SELECT count(*) FROM drug_catalog)
                    """
                )
                seed, patients, drugs = cur.fetchone()
                self.assertEqual(seed, 42)
                self.assertEqual(patients, 100)
                self.assertEqual(drugs, 40)
                cur.execute("SELECT code FROM drug_catalog ORDER BY code")
                codes = [row[0] for row in cur.fetchall()]
                self.assertEqual(codes, [row["code"] for row in FORMULARY])
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    cur.execute(
                        """
                        INSERT INTO clinics (id, name, specialty, city, zip, street, phone)
                        VALUES ('00000000-0000-4000-8000-000000000099', 'should-fail', 'x', 'x', '00000', 'x', 'x')
                        """
                    )
            conn.rollback()


if __name__ == "__main__":
    unittest.main()
