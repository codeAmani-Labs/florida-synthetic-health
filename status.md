# Status · florida-synthetic-health

Updated: 2026-12-23

## Now

| Area | State | Note |
| -- | -- | -- |
| Checkout | `main` `80a73b8` | `/home/barnabas/projects/grok-projects/florida-synthetic-health`. Matches `origin/main`. |
| GitHub | Connected | `https://github.com/codeAmani-Labs/florida-synthetic-health` branch `main`. Repo visibility is public. |
| Neon | `dosevault-synthetic` `still-darkness-75912276` | Database `dosevault_synthetic`. Direct endpoint `ep-tiny-mountain-bmwjlj9q`. HIPAA off. Suspends after 5 idle minutes. |
| Seed | 100 patients, seed 42 | 8 homes, 4 clinics, 3 pharmacies, 25 providers, 40 catalog drugs, 400 medications. |
| Reader | `dosevault_api_reader` | `SELECT` only. Vault `dosevault/NEON_SYNTHETIC_DATABASE_URL_READER`. Owner URL stays `dosevault/NEON_SYNTHETIC_DATABASE_URL` and is not a Netlify env name. |
| Public API | Production deploy `6b2b905fdeb1fa48c11b204b` | https://testdata-dosevault.netlify.app reads stats and drugs from the training database. Reader secret is production Functions and runtime only. |
| Production database | Not used | `medtrack` / `steep-water-27074984` is refused. |

## Blocked

| Item | Why | Owner need |
| -- | -- | -- |
| Custom domain | `testdata.dosevault.health` is not a domain on this Netlify site | Attach it only if that host should serve this deploy. |

## Next

1. Leave GitHub connected to `main`.
2. Do not point the reader or the owner URL at `medtrack`.
