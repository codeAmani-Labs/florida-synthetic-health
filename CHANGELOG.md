# Changelog · florida-synthetic-health

Append only. Newest first.

## 2026-12-23

- Added a `SELECT`-only login `dosevault_api_reader` on Neon project `dosevault-synthetic` and stored its URL at `dosevault/NEON_SYNTHETIC_DATABASE_URL_READER`.
- The Netlify function reads `/api/v1/stats.json` and `/api/v1/drugs.json` from `dosevault_synthetic` when that env var is set, and keeps the baked catalog when it is unset.
- Refuses URLs that name `medtrack` or `steep-water-27074984`. Patient routes stay unpublished.
- Production deploy `6b2b8fd9e6f45c66597beea8` on `testdata-dosevault`. The reader env is a production secret for functions and runtime. The owner URL was not pushed. GitHub was not connected.

## 2026-10-06

- Added the desk pack at this folder root: `AGENTS.md`, `CHANGELOG.md`, `status.md`, `decisions.md`, `scratchpad.md`, `contacts.md`.
- Checkout: `/home/barnabas/projects/grok-projects/florida-synthetic-health`
