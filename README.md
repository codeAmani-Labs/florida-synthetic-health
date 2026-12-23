```text
███████╗██╗      ██████╗ ██████╗ ██╗██████╗  █████╗
██╔════╝██║     ██╔═══██╗██╔══██╗██║██╔══██╗██╔══██╗
█████╗  ██║     ██║   ██║██████╔╝██║██║  ██║███████║
██╔══╝  ██║     ██║   ██║██╔══██╗██║██║  ██║██╔══██║
██║     ███████╗╚██████╔╝██║  ██║██║██████╔╝██║  ██║
╚═╝     ╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ ╚═╝  ╚═╝

███████╗███████╗███████╗██████╗
██╔════╝██╔════╝██╔════╝██╔══██╗
███████╗█████╗  █████╗  ██║  ██║
╚════██║██╔══╝  ██╔══╝  ██║  ██║
███████║███████╗███████╗██████╔╝
╚══════╝╚══════╝╚══════╝╚═════╝
```

# Florida Synthetic Health Seed

[![org](https://img.shields.io/badge/org-codeAmani%20Labs-1B4D3E)](https://github.com/codeAmani-Labs)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![visibility](https://img.shields.io/badge/visibility-public-brightgreen)](https://github.com/codeAmani-Labs/florida-synthetic-health)
[![python](https://img.shields.io/badge/python-3.10+-3776AB)](https://www.python.org/)
[![data](https://img.shields.io/badge/data-synthetic%20only-orange)](SECURITY.md)
[![site](https://img.shields.io/badge/labs-codeamanilabs.org-0F3D2E)](https://codeamanilabs.org)
[![pages](https://img.shields.io/badge/docs-GitHub%20Pages-222)](https://codeamani-labs.github.io/florida-synthetic-health/)

**Invented** Florida patients, medical providers, clinics, pharmacies, and group homes for software testing and staff training. Not a real AHCA/APD/NPPES dump. Not PHI.

**Site:** [testdata.dosevault.health](https://testdata.dosevault.health/) (also [synthetic-pii.dosevault.health](https://synthetic-pii.dosevault.health/) · [GitHub Pages](https://codeamani-labs.github.io/florida-synthetic-health/)) · [API](https://testdata.dosevault.health/api/) · [Custom datasets](https://testdata.dosevault.health/contact/) · [About DoseVault.health](https://testdata.dosevault.health/about/)

Published by **[CODEAMANI LABS LLC](https://github.com/codeAmani-Labs)** so Florida health-tech teams can seed local and staging databases without touching production records.

![Florida synthetic facilities as a cartographic diorama](docs/readme-assets/hero-florida-seed.jpg)

## Why this exists

Florida group-home and clinic vendors need **full-looking identities** (names, DOBs, test SSNs, fake Medicaid IDs, NPI-shaped tokens, addresses, med lists) to exercise EHR-ish apps, MAR flows, and reminder jobs. Real registries are the wrong source. This repo is a **public, Apache-2.0 generator** Labs uses internally and offers to other developers.

Identifiers are deliberately invalid:

| Field | Shape |
|-------|--------|
| SSN | `666-xx-xxxx` (SSA does not issue area 666) |
| Medicaid | `FLTEST########` |
| NPI token | `SYNTH-IND-#######` / `SYNTH-ORG-#######` |
| Facility license | `TEST-AHCA-#####` |
| Email | `@test.invalid` |

## Generate

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHONPATH=src .venv/bin/python -m florida_seed seed --patients 10000 --seed 42 --csv-only
```

CSV lands in `data/generated/` (gitignored). Default scale is **10,000 patients**, ~800 group homes, 400 clinics, 300 pharmacies, 2,500 providers.

## Live API

The public contract is still read-only `GET /api/v1/stats.json` and `GET /api/v1/drugs.json` (plus `/api/v1/openapi.yaml`). Responses keep `"synthetic": true` and the same fields as the static files. The live API does **not** publish patient rows and does **not** accept writes.

Run it locally:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
PYTHONPATH=src .venv/bin/python -m florida_seed serve
# in another terminal:
curl -sS http://127.0.0.1:8787/api/v1/stats.json
curl -sS http://127.0.0.1:8787/api/v1/drugs.json | head
```

Optional: `HOST` / `PORT`, or `--host` / `--port`.

On Netlify (`https://testdata-dosevault.netlify.app`), `stats.json` and `drugs.json` are read from the training database when `NEON_SYNTHETIC_DATABASE_URL_READER` is set. That URL is the `SELECT`-only role `dosevault_api_reader` on Neon project `dosevault-synthetic`. Vault name: `dosevault/NEON_SYNTHETIC_DATABASE_URL_READER`. The function refuses a URL that names `medtrack` or `steep-water-27074984`. With the variable unset, the function serves the catalog baked by `PYTHONPATH=src python3 scripts/prepare_live_api.py`. OpenAPI stays a file. GitHub Pages continues to publish the static JSON. Production on `testdata-dosevault` already has the reader secret.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Optional clinical overlay from MITRE [Synthea](https://github.com/synthetichealth/synthea) (Apache-2.0):

```bash
PYTHONPATH=src .venv/bin/python -m florida_seed fetch-synthea   # 100-patient official CSV sample
# or, with Docker + 4 GB RAM:
bash scripts/run-synthea-docker.sh 100
```

## Load Postgres

```bash
export DATABASE_URL='postgresql://…'   # staging / training only
PYTHONPATH=src .venv/bin/python -m florida_seed seed --patients 10000 --load
```

The loader **refuses** connection strings that look like the Labs HIPAA production project (`medtrack`).

CODEAMANI LABS training target (internal): Neon project `dosevault-synthetic`. Vault **name**: `NEON_SYNTHETIC_DATABASE_URL`. Never production `NEON_DATABASE_URL`.

![Generator hoppers feeding an isolated training database, not the production vault](docs/readme-assets/architecture-seed-pipeline.jpg)

```mermaid
flowchart LR
  Faker[Faker FL geography] --> Gen[florida-seed CLI]
  Synthea[Optional MITRE Synthea CSV] --> Gen
  Gen --> CSV[data/generated CSV]
  Gen --> PG[(Postgres training DB)]
  PG --> API[Netlify stats and drugs]
  Catalog[Baked catalog] --> Pages[GitHub Pages]
  PG -.->|never| Prod[HIPAA production]
```

## Schema

See [`sql/001_schema.sql`](sql/001_schema.sql) and [`sql/002_med_catalog.sql`](sql/002_med_catalog.sql):

`group_homes`, `clinics`, `pharmacies`, `providers`, `patients`, `patient_providers`, **`drug_catalog`**, **`medications`**.

This is a **generic Florida training model**, not a dump of any customer EHR. Map it into your app behind an adapter.

### Fake formulary

`drug_catalog` is 40 invented generics (`levotiracetam`, `metformex`, `lisinoprate`, …) plus fake brands (`Keppraline-TEST`). They are **not** real INNs. Each catalog row carries what a MAR needs:

| Field | Example |
|-------|---------|
| used_for / indication | seizure control / simulated partial-onset seizures |
| form, strength, route | tablet, 500 mg, PO |
| dose, frequency, scheduled_times | 1 tablet, BID, `08:00,20:00` |
| directions, warnings, side_effects | sig + hold flags |
| PRN | rescue inhaler / pain / sleep with `prn_reason` |
| ndc_synth | `99999-0001-30` (invalid NDC labeler) |

Patient `medications` copy that snapshot plus start date, prescriber, pharmacy, quantity, refills, active. Regenerating `--load` replaces the catalog and assignments.

## License

Apache-2.0. Please keep the SYNTHETIC notices if you redistribute generated files.

`BUILT BY MOTIONSTACK STUDIOS` https://motionstackstudios.com/contact · `POWERED BY CODEAMANI LABS` https://codeamanilabs.org
