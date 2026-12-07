# scripts

Run each from the package folder with `environment/.venv/bin/python`. None of them overwrites an existing result.

- `train_eval.py`: trains one arm (`erm`, `prl-released` or `prl-quantile`) with one seed and evaluates it on the development slice or the 2,000-image cohort. Example: `environment/.venv/bin/python scripts/train_eval.py --arm prl-released --seed 0 --n-train 4000 --epochs 1 --eval-set cohort --n-eval 2000 --out results/my-run.json`.
- `run_baseline.py`: the development-slice baseline (ERM seed 0, released PRL seeds 0 and 1) into `results/baseline/`.
- `power_check.py`: the precision check on the baseline outputs, into `results/power-check.json`.
- `run_extension.py [name]`: the sealed run of all 7 arm and seed pairs into `results/<name>/` (default `extension`; the clean rerun used `rerun`). It refuses to start if `results/freeze.json` does not match the sealed files.
- `analyze_extension.py [run name] [output file]`: the primary and secondary analysis fixed in `PROTOCOL.md`, into `results/extension-analysis.json` by default.

`run_baseline.py` and `run_extension.py` import the seal check and receipt writer from the toolkit at `../../toolkit` relative to the package folder. `train_eval.py`, `run_extension.py` and `analyze_extension.py` are sealed.
