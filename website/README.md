# Study site

A static page about probabilistically robust learning on MNIST: what the paper set out to show, our small-scale reproduction of its ordering, our threshold extension, and an inspection bench for 10 real test images from the 2,000-image cohort.

- `build/project_data.py` writes `public/data.json` from `claims.json`, `results/extension-analysis.json` and `results/extension/*.json`, and stops if either validation record failed or one of its input files changed.
- `build/check_projection.py` compares every projected field in `dist/data.json` back to those files.
- `tools/check_export.py` checks a case record downloaded from the bench (run from the package root).
- `UI-SPEC.md`, `palette.json` and `design-entry.json` hold the design; `UNSLOP_REVIEW.md` records the screenshot review.

Build and check: `npm ci && npm run build && npm run check`, then `cd ../../../toolkit/qa && node qa.mjs <package dir>`. The base path comes from `SITE_BASE` (default `./`).
