/**
 * Read-only public documents from dosevault_synthetic.
 * Patient tables are never selected. The connection string is never returned.
 */

export const DRUG_NOTICE = "Invented generics. Not real INNs or marketed products. Not PHI.";

export const IDENTIFIER_SHAPES = {
  ssn: "666-xx-xxxx",
  medicaid: "FLTEST########",
  npi: "SYNTH-IND-|SYNTH-ORG-",
  facility_license: "TEST-AHCA-#####",
  ndc: "99999-xxxx-xx",
};

export const DRUG_COLUMNS = [
  "code",
  "generic_name",
  "brand_synth",
  "therapeutic_class",
  "used_for",
  "indication",
  "form",
  "strength",
  "strength_unit",
  "route",
  "dose_amount",
  "dose_unit",
  "frequency",
  "scheduled_times",
  "directions",
  "warnings",
  "side_effects",
  "contraindications",
  "storage",
  "prn",
  "prn_reason",
  "quantity",
  "refills",
  "ndc_synth",
  "rx_otc",
];

const STATS_SQL = `
SELECT
  (SELECT seed FROM seed_meta WHERE id = 1) AS seed,
  (SELECT count(*)::int FROM patients) AS patients,
  (SELECT count(*)::int FROM group_homes) AS group_homes,
  (SELECT count(*)::int FROM providers) AS providers,
  (SELECT count(*)::int FROM clinics) AS clinics,
  (SELECT count(*)::int FROM pharmacies) AS pharmacies,
  (SELECT count(*)::int FROM drug_catalog) AS drug_catalog,
  (SELECT count(*)::int FROM medications) AS medications
`;

const DRUGS_SQL = `
SELECT
  code, generic_name, brand_synth, therapeutic_class, used_for, indication,
  form, strength, strength_unit, route, dose_amount, dose_unit, frequency,
  scheduled_times, directions, warnings, side_effects, contraindications,
  storage, prn, prn_reason, quantity, refills, ndc_synth, rx_otc
FROM drug_catalog
ORDER BY code
`;

export function readerUrl(env = process.env) {
  const fromNetlify =
    typeof Netlify !== "undefined" && Netlify.env
      ? Netlify.env.get("NEON_SYNTHETIC_DATABASE_URL_READER")
      : "";
  const raw = fromNetlify || env.NEON_SYNTHETIC_DATABASE_URL_READER || "";
  return String(raw).trim();
}

export function databaseName(url) {
  const normalized = String(url).replace(/^postgres(ql)?:\/\//i, "http://");
  const parsed = new URL(normalized);
  return decodeURIComponent(parsed.pathname.replace(/^\//, "").split("/")[0] || "");
}

/** Empty when the URL is missing. A string when the URL must not be used. */
export function refusalReason(url) {
  const raw = String(url || "").trim();
  if (!raw) return "";
  const lower = raw.toLowerCase();
  if (lower.includes("medtrack") || lower.includes("steep-water-27074984")) {
    return "refusing production database";
  }
  try {
    if (databaseName(raw) !== "dosevault_synthetic") return "refusing unexpected database";
  } catch {
    return "refusing unreadable database url";
  }
  return "";
}

function refused(url) {
  const reason = refusalReason(url);
  if (!reason) return;
  const error = new Error("refusing database target");
  error.code = "REFUSED";
  throw error;
}

async function sqlClient(url) {
  refused(url);
  const { neon } = await import("@neondatabase/serverless");
  return neon(url);
}

function asCount(value) {
  const n = Number(value);
  if (!Number.isInteger(n) || n < 0) {
    throw new Error("unexpected count");
  }
  return n;
}

export function statsDocumentFromRow(row) {
  if (!row) throw new Error("missing stats row");
  return {
    synthetic: true,
    seed_default: asCount(row.seed),
    counts: {
      patients: asCount(row.patients),
      group_homes: asCount(row.group_homes),
      providers: asCount(row.providers),
      clinics: asCount(row.clinics),
      pharmacies: asCount(row.pharmacies),
      drug_catalog: asCount(row.drug_catalog),
      medications: asCount(row.medications),
    },
    identifier_shapes: IDENTIFIER_SHAPES,
  };
}

export function drugsDocumentFromRows(rows) {
  const items = rows.map((row) => {
    const item = {};
    for (const key of DRUG_COLUMNS) item[key] = row[key];
    item.prn = Boolean(item.prn);
    item.quantity = asCount(item.quantity);
    item.refills = asCount(item.refills);
    return item;
  });
  return {
    resource: "DrugCatalog",
    synthetic: true,
    notice: DRUG_NOTICE,
    count: items.length,
    items,
  };
}

export async function readStats(url) {
  const sql = await sqlClient(url);
  const rows = await sql.query(STATS_SQL);
  return statsDocumentFromRow(rows[0]);
}

export async function readDrugs(url) {
  const sql = await sqlClient(url);
  const rows = await sql.query(DRUGS_SQL);
  return drugsDocumentFromRows(rows);
}
