# Status · florida-synthetic-health

Updated: 2026-12-23

## Now

| Area | State | Note |
| -- | -- | -- |
| Checkout | `main` at `c165414` plus local read-path edits | `/home/barnabas/projects/grok-projects/florida-synthetic-health` |
| Origin | HTTPS | `codeAmani-Labs/florida-synthetic-health`. Not pushed in this change. |
| Neon | `dosevault-synthetic` `still-darkness-75912276` | Database `dosevault_synthetic`. Direct endpoint `ep-tiny-mountain-bmwjlj9q`. HIPAA off. Suspends after 5 idle minutes. |
| Seed | 100 patients, seed 42 | 8 homes, 4 clinics, 3 pharmacies, 25 providers, 40 catalog drugs, 400 medications. |
| Reader | `dosevault_api_reader` | `SELECT` only. Vault `dosevault/NEON_SYNTHETIC_DATABASE_URL_READER`. Owner URL stays `dosevault/NEON_SYNTHETIC_DATABASE_URL`. |
| Public API | Production deploy `6b2b8fd9e6f45c66597beea8` | https://testdata-dosevault.netlify.app serves stats and drugs from the database. `testdata.dosevault.health` is not attached to this site. GitHub is still not connected. |
| Production database | Not used | `medtrack` / `steep-water-27074984` is refused. |

## Blocked

| Item | Why | Owner need |
| -- | -- | -- |
| Custom domain | `testdata.dosevault.health` is not a domain on this Netlify site | Attach it only if that host should serve this deploy. |

## Next

1. Leave this production deploy in place unless the custom domain should be attached.
2. Do not point the reader or the owner URL at `medtrack`.
