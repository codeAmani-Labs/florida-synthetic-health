import unittest

from florida_seed.meds import FORMULARY

# Real INNs/brands we must not emit as generic_name.
BLOCKLIST = {
    "levetiracetam", "lamotrigine", "sertraline", "metformin", "lisinopril",
    "atorvastatin", "omeprazole", "gabapentin", "amlodipine", "risperidone",
    "olanzapine", "quetiapine", "aripiprazole", "keppra", "zoloft", "lipitor",
}


class FormularyTests(unittest.TestCase):
    def test_catalog_unique(self):
        codes = [d["code"] for d in FORMULARY]
        names = [d["generic_name"] for d in FORMULARY]
        self.assertEqual(len(codes), len(set(codes)))
        self.assertEqual(len(names), len(set(names)))
        self.assertGreaterEqual(len(FORMULARY), 30)

    def test_names_are_invented(self):
        for d in FORMULARY:
            self.assertNotIn(d["generic_name"].lower(), BLOCKLIST)
            self.assertTrue(
                "TEST" in d["brand_synth"]
                or "sim" in d["generic_name"]
                or "-sim" in d["generic_name"]
                or d["generic_name"].endswith(("ex", "ene", "ane", "one", "ol", "im", "ine"))
            )
            for field in (
                "used_for", "indication", "form", "strength", "route",
                "dose_amount", "frequency", "directions", "warnings",
                "side_effects", "ndc_synth",
            ):
                self.assertTrue(d[field], field)
            self.assertTrue(d["ndc_synth"].startswith("99999-"))
            self.assertTrue(d["code"].startswith("SYNTH-RX-"))

    def test_mar_fields_present(self):
        prn = [d for d in FORMULARY if d["prn"]]
        standing = [d for d in FORMULARY if not d["prn"]]
        self.assertTrue(prn and standing)
        for d in standing:
            self.assertTrue(d["scheduled_times"])
        for d in prn:
            self.assertTrue(d["prn_reason"])


if __name__ == "__main__":
    unittest.main()
