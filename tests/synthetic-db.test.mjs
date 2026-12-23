import assert from "node:assert/strict";
import test from "node:test";

import {
  DRUG_COLUMNS,
  drugsDocumentFromRows,
  refusalReason,
  statsDocumentFromRow,
} from "../lib/synthetic-db.mjs";

test("missing reader url is not a refusal", () => {
  assert.equal(refusalReason(""), "");
  assert.equal(refusalReason("   "), "");
});

test("production and unexpected databases are refused", () => {
  assert.equal(
    refusalReason("postgresql://role:secret@ep-lively-river.example/neondb?sslmode=require"),
    "refusing unexpected database",
  );
  assert.match(refusalReason("postgresql://role:secret@host/dosevault_synthetic?options=medtrack"), /production/);
  assert.match(
    refusalReason("postgresql://role:secret@ep-example.steep-water-27074984.neon.tech/dosevault_synthetic"),
    /production/,
  );
  assert.equal(refusalReason("not a url"), "refusing unreadable database url");
});

test("the synthetic database name is accepted", () => {
  assert.equal(
    refusalReason("postgresql://dosevault_api_reader:secret@ep-tiny-mountain-bmwjlj9q.example/dosevault_synthetic?sslmode=require"),
    "",
  );
});

test("stats document keeps identifier shapes and integer counts", () => {
  const doc = statsDocumentFromRow({
    seed: "42",
    patients: "100",
    group_homes: 8,
    providers: 25,
    clinics: 4,
    pharmacies: 3,
    drug_catalog: 40,
    medications: 400,
  });
  assert.equal(doc.synthetic, true);
  assert.equal(doc.seed_default, 42);
  assert.equal(doc.counts.patients, 100);
  assert.equal(doc.identifier_shapes.ssn, "666-xx-xxxx");
  assert.equal(doc.identifier_shapes.medicaid.startsWith("FLTEST"), true);
});

test("drug document exposes catalog columns only", () => {
  const doc = drugsDocumentFromRows([
    {
      code: "SYNTH-RX-0001",
      generic_name: "levotiracetam",
      brand_synth: "Keppraline-TEST",
      therapeutic_class: "anticonvulsant",
      used_for: "seizure control",
      indication: "simulated",
      form: "tablet",
      strength: "500",
      strength_unit: "mg",
      route: "PO",
      dose_amount: "1",
      dose_unit: "tablet",
      frequency: "daily",
      scheduled_times: "08:00",
      directions: "Take by mouth.",
      warnings: "Training product only.",
      side_effects: "simulated",
      contraindications: "simulated",
      storage: "room temperature",
      prn: false,
      prn_reason: "",
      quantity: "30",
      refills: 5,
      ndc_synth: "99999-0001-30",
      rx_otc: "Rx",
      patient_id: "should-drop",
      ssn_synth: "should-drop",
    },
  ]);
  assert.equal(doc.count, 1);
  assert.equal(doc.synthetic, true);
  assert.deepEqual(Object.keys(doc.items[0]), DRUG_COLUMNS);
  assert.equal(doc.items[0].quantity, 30);
  assert.equal("patient_id" in doc.items[0], false);
  assert.equal("ssn_synth" in doc.items[0], false);
});
