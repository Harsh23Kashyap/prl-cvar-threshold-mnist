# validate

Checks written separately from the training and analysis code; neither file imports anything from `src/` or `scripts/`.

- `validate_extension.py [run name] [analysis file] [record file]`: recomputes every ProbAcc, clean accuracy, the cohort, the paired differences, intervals, decision and mechanism numbers from the per-image records, compares them with the producer's analysis, and plants 10 corruptions that must be rejected. Defaults: `extension`, `extension-analysis.json`, `extension-validation.json` under `results/`. It never overwrites a record, so a new check needs a new record name.
- `compare_rerun.py`: compares the clean rerun with the sealed run under the protocol's 0.5-point tolerance and writes `results/rerun.json` once.

Run from the package folder with `environment/.venv/bin/python` (both need numpy, and the validator needs torch for the seed-115 cohort rule). Recorded results: `results/extension-validation.json` and `results/rerun-validation.json` passed 38 of 38 checks with 10 of 10 corruptions rejected, and `results/rerun.json` matched on 52 of 52 fields.
