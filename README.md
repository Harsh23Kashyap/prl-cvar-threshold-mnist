# PRL on MNIST: the released CVaR threshold rule against the exact quantile

[Open the interactive study](https://harsh23kashyap.github.io/prl-cvar-threshold-mnist/)

An independent, small-scale study of "Probabilistically Robust Learning: Balancing Average- and Worst-case Performance" (Alexander Robey, Luiz F. O. Chamon, George J. Pappas, Hamed Hassani; ICML 2022; arXiv 2202.01136v3, https://arxiv.org/abs/2202.01136). Everything ran at reduced scale on one CPU-only laptop. This folder holds the protocol sealed before the run, the code, the raw per-image results, two independent checks of the numbers, and a static site with an inspection bench.

## Question

PRL trains on the worst part of the loss over random perturbations, through a CVaR objective with a threshold alpha. Does solving that threshold exactly change the probabilistic robustness PRL delivers, compared with the threshold rule in the released advbench code (https://github.com/arobey1/advbench at commit bd2071d3ddf36775100819a99137a042da9e7d8e)?

## Finding

On 2,000 MNIST test images, PRL trained with the exact per-point 0.5 quantile as the threshold scored lower at ProbAcc(0.1) than PRL with the released rule. The paired difference, quantile minus released and averaged over training seeds 0, 1 and 2, is -18.02 points (95% bootstrap interval -19.55 to -16.47). All 3 seeds have the same sign (-22.70, -8.20 and -23.15 points), with 578, 360 and 583 of the 2,000 images discordant per seed. Under the decision rule sealed before the run, the result is "released higher".

ProbAcc(0.1) counts an image when at least 90 of its 100 uniform perturbations in the l-infinity ball of radius 0.3 are classified correctly (the paper's equation 6.1).

Control: on the same 2,000 images the released rule scored 4.27 points above ERM at ProbAcc(0.1) (95% interval 2.68 to 5.88). Mean ProbAcc(0.1) was 81.67% for the released rule, 63.65% for the exact quantile and 77.40% for ERM (1 seed).

Limit beside the finding: the exact quantile also lowered clean accuracy, by 23.65, 8.40 and 23.55 points per seed. After 63 SGD steps the quantile arm may be under-trained overall rather than weaker only under noise. A test of that explanation was not run.

## What was reproduced, extended and built

- Reproduced at reduced scale: the paper's ordering of PRL above ERM at ProbAcc(0.1) on MNIST. Not reproduced: the absolute accuracy of Table 3 (PRL 99.27, ERM 97.96; here 79.45 to 82.90 for the released rule and 77.40 for ERM) and the PGD gap (26.03 against 0.01 in the paper; here at most 7.70 for every arm).
- Extended and measured: the released code keeps the threshold within 1/64 of 1 (it divides the threshold gradient by the batch size and resets the threshold to 1 every batch), so PRL as released trains close to a fixed hinge at loss 1. The extension replaces that rule with the exact per-point 0.5 quantile of the 10 sampled losses, with the same network, data, initial weights, batch order and evaluation.
- Built: a static site (`website/`) that states the question and result and has an inspection bench for 10 cohort images. It compares the released rule with ERM or with the exact quantile, switches seeds, lists all 7 models with their result files, and exports a case record that `website/tools/check_export.py` checks against the raw results.

## Install

Python 3.11 with uv (tested with uv 0.11.31):

```
cd environment
uv sync --python 3.11 --frozen
```

This builds `environment/.venv` from `uv.lock` (39 packages, torch 2.15.0, torchvision 0.29.2, numpy 2.4.6, pytest 9.2.0). Put the four MNIST files (names and sha256 in `FEASIBILITY.md`) in `../../cache/datasets/mnist` relative to this folder, or point `PRL_MNIST_DIR` at their folder. `src/prl.py` refuses any file whose hash differs. No GPU, account or credential is needed.

## Run the tests, validators and rerun

From this folder:

```
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_extension.py extension extension-analysis.json my-validation.json
environment/.venv/bin/python scripts/train_eval.py --arm prl-quantile --seed 0 --n-train 4000 --epochs 1 --eval-set cohort --n-eval 2000 --out results/my-prl-quantile-s0.json
```

- The tests report 13 passed.
- The validator recomputes every reported number from the per-image records and prints `"passed": true`. It never overwrites a record, so give it a new file name.
- `scripts/train_eval.py` trains and evaluates one arm and seed (`erm`, `prl-released` or `prl-quantile`) and refuses to overwrite its output. All 7 sealed runs together took 1,297 s here, on a 14-core laptop shared with other jobs.
- The full sealed run is `scripts/run_extension.py <new name>`, then `scripts/analyze_extension.py <new name> <new name>-analysis.json`. The runner imports a seal check and receipt writer (`prt.integrity`) from a toolkit that is not part of this release, so outside the original setup run the arms one at a time with `scripts/train_eval.py`.

## Build and preview the site

```
cd website
npm ci
npx vite build
npm run check
npm run preview
```

`npm run check` compares every field in `dist/data.json` with `claims.json` and `results/`. `npm run build` first re-projects `public/data.json` from the results and re-hashes the run receipts; the receipts record local paths and are not in this release, so here rebuild with `npx vite build` from the included `public/data.json`. The preview server binds 127.0.0.1. The base path comes from `SITE_BASE` (default `./`).

## Evidence labels

- Protocol and decision rule: locally frozen (`results/freeze.json`, sealed before the run).
- The 7 training and evaluation runs: actual local execution (`results/extension/`).
- The recomputation of every number: separately implemented local validation (`results/extension-validation.json`, 38 of 38 checks, 10 of 10 planted corruptions rejected).
- The repeat of all 7 runs: clean rerun (`results/rerun.json`, 52 of 52 compared fields matched, largest difference 0.0 points against a 0.5-point tolerance).
- The threshold diagnostics: authored diagnostic. The gradient-scale explanation for the clean-accuracy drop: proposed.
- The site: locally QA checked (`qa/qa-report.json`, 40 of 40 checks).
- Not run: a gradient-matched or longer quantile run, Algorithm 1 as printed, paper-scale training, CIFAR-10, SVHN and other rho values.

## Limits

- Scale: 4,000 training images, 1 epoch, 63 SGD steps at learning rate 0.01 with momentum 0.9, M = 10 samples and T = 2. The paper trains 150 epochs of Adadelta on full MNIST with M = 20.
- One CVaR level (beta 0.5), MNIST only, 3 seeds per PRL arm and 1 for ERM. The quantile arm varies widely across seeds (ProbAcc(0.1) 56.30 to 74.45).
- The paper's Algorithm 1, which has no 1/B factor on the threshold step, was not run; this study compares the released rule with the exact quantile.
- PGD-10 accuracy is checked only as a whole count of 2,000 images, and training indices were not recorded.
- The 2,000 cohort images were evaluated twice, by the sealed run and by the clean rerun, with the same code and seeds.
- The MNIST license was not verified.

## Licenses and credits

- Our code: MIT (`LICENSE`).
- `src/prl.py` follows advbench by Alex Robey (MIT) for the network, the perturbation sampler, the SGD settings and the released threshold rule; the notice is in `THIRD_PARTY_NOTICES.md`.
- Data, dependencies and the site's design-review credit: `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.

Built by Harsh Kashyap.

An independent study of "Probabilistically Robust Learning: Balancing Average- and Worst-case Performance"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
