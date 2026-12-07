# Protocol: exact CVaR threshold against the released threshold rule in PRL on MNIST

## Status at registration

UNRUN; locally frozen. Registered and sealed on 2026-12-02 with `python3 -m prt seal` (record in `results/freeze.json`). Before the seal only the development baseline, the timing probe and the power check ran, all on MNIST training images (see `results/exposure-ledger.md`). No model has been evaluated on the MNIST test set, and the exact-quantile arm has not been trained on MNIST.

## Question

Does solving the CVaR threshold exactly change the probabilistic robustness that PRL (Robey, Chamon, Pappas, Hassani, ICML 2022) delivers, compared with the threshold rule in the released advbench code?

## Hypothesis

The released rule resets alpha to 1 for every batch and divides its gradient by the batch size, so at B = 64 and T = 2 alpha never moves more than 1/64 from 1 (seen on the development baseline: maximum 0.0156 over 62 full batches in both seeds). PRL as released therefore trains on something close to the fixed hinge 1 + mean((loss minus 1)_+)/beta. Setting alpha to the per-point 0.5 quantile of the M = 10 sampled losses makes each step follow CVaR at level beta = 0.5. If the CVaR level drives ProbAcc, the two rules give different ProbAcc(0.1); if the gain comes from training on perturbed copies with a loss cutoff, they tie.

## Data

- MNIST, the four idx files with the sha256 values in FEASIBILITY.md (md5 matches torchvision 0.29.2). `src/prl.py` refuses files whose hash differs. MNIST license not verified.
- Training: positions 0 to 3,999 of the 50,000-image training pool, from a fixed permutation (seed 0) of the 60,000 training images. The 10,000-image held-out block (positions 50,000 to 59,999) was the development slice and is not used after the seal.
- Pixels scaled to [0, 1]; no other preprocessing, as in the released loader. The released loader's overlapping train and test split is not used.

## Evaluation cohort

- Rule fixed now: the first 2,000 images of the MNIST test set under a fixed permutation of its 10,000 images (`torch.randperm` with seed 115, `cohort_indices` in `src/prl.py`). The indices are written into every output file.
- Size: 2,000 is the smallest of the sizes checked (1,000, 1,500, 2,000, 3,000, 5,000, 10,000) whose minimum detectable effect meets the precision floor in the analysis plan (`results/power-check.json`).
- The development slice (1,000 held-out training images) was used before the seal for the baseline and the power check only.

## Methods

- Network, sampler and optimizer as in advbench at bd2071d: MNISTNet, uniform perturbations in the l-infinity ball of radius 0.3 with clamping to [0, 1], SGD at learning rate 0.01, momentum 0.9, weight decay 3.5e-3, batch 64, 1 epoch over 4,000 images (63 steps).
- PRL settings for both rules: beta = 0.5 (the code default for the paper's rho), M = 10 samples per point per step.
- Extension arm, `prl-quantile`: alpha for each point is `torch.quantile` of its 10 sampled losses at level 0.5, then the loss alpha + sum((loss minus alpha)_+)/(M beta) is averaged over the batch and backpropagated.
- Control arm, `prl-released`: T = 2 with the released update (alpha starts at 1, one update with the gradient divided by B and step size 1.0, strict inequality), then the same loss on a fresh set of 10 samples.
- Reference arm, `erm`: cross-entropy on clean images, seed 0 only, to check the paper's ordering on the cohort.
- Training seeds 0, 1 and 2 for both PRL arms. Seed s fixes the initial weights and the batch order, so the two rules start from the same network for each seed.
- Evaluation: 100 uniform perturbations per image drawn from evaluation seed 0. The draws are identical for every model, so arms are compared on the same perturbations.
- Runner: `scripts/run_extension.py` checks the seal, refuses an existing output directory, runs each arm and seed as `scripts/train_eval.py` in a subprocess with a gzip receipt, and writes `results/extension-run.json`. Analysis: `scripts/analyze_extension.py` writes `results/extension-analysis.json`.

## Control

The released threshold rule is the strongest equally informed control: same network, data, seeds, optimizer, beta, M and perturbation distribution, and it is what the authors' code runs. It also sees M extra no-gradient samples per point per step for its threshold update, so it is not handicapped on information. ERM is a reference for the paper's ordering, not the control.

## Primary endpoint

ProbAcc(0.1) under the paper's inequality (an image counts if at least 90 of its 100 perturbed copies are classified correctly), on the 2,000-image cohort. Endpoint: mean over seeds 0, 1 and 2 of the per-seed paired difference, `prl-quantile` minus `prl-released`. There is no directional target; the decision rule below fixes what counts as higher, lower, tie or inconclusive.

## Analysis plan

- Independent unit: the test image. Each image enters all three seed pairs, so the bootstrap resamples images jointly across seeds (images are the clusters). Seeds are the replication unit for the sign rule.
- Method: per image and seed, the difference of the two 0 or 1 ProbAcc(0.1) indicators; the estimate is their mean over 3 seeds and 2,000 images; percentile bootstrap with 10,000 resamples of images (numpy generator seed 115) for the 95% and 90% intervals.
- Minimum detectable effect and sample size: two released-rule seeds disagreed on 152 of 1,000 development images at ProbAcc(0.1). Taking that discordance and no reduction from averaging over seeds, the standard error of the paired difference at 2,000 images is 0.87 points and the minimum detectable effect at 80% power and two-sided 5% is 2.44 points (2.82 at 1,500 images). Precision floor: a minimum detectable effect of at most 2.5 points, about 40% of the 6.1 to 6.3 point PRL over ERM gap on the development slice. 2,000 is the smallest checked size that clears it.
- Discriminating power for the paper's ordering: on the development slice the smaller PRL over ERM gap was 6.1 points with 22.1% discordance at most; at 2,000 images that gap is about 5.8 standard errors, so the cohort can show the ordering.
- Discordant-pair floor: at least 50 discordant images in each seed's paired comparison. Fewer in any seed makes the result inconclusive.
- Decision: "quantile higher" or "released higher" if the 95% interval excludes 0, the absolute estimate is at least 2.5 points, and all three per-seed differences have that sign. "Tie" if the 90% interval lies inside plus or minus 2.0 points (the equivalence margin). Anything else is "inconclusive".
- Mechanism check: from the per-step records, the released rule's batch-mean absolute deviation of alpha from 1 must stay at or under 1/64 on every full batch (`alpha_abs_dev_from_1_max_full_batches`), and the quantile rule's deviation averaged over all steps (`alpha_abs_dev_from_1_mean`) must be at least 0.1. If the quantile arm's alpha stays within 0.1 of 1, the two rules did not differ in practice and the primary result says nothing about the threshold mechanism.
- Paper ordering on the cohort: `prl-released` minus `erm` at ProbAcc(0.1), every PRL seed paired with ERM seed 0, same bootstrap. Shown if its 95% interval lies above 0.

## Secondary measures

Clean accuracy; mean accuracy under noise; ProbAcc at 0.05 and 0.01 under the paper's inequality; ProbAcc at 0.1, 0.05 and 0.01 under the code's strict inequality; 10-step PGD accuracy (step 0.1, radius 0.3); the share of sampled losses above alpha per step; training and evaluation seconds. None of these changes the primary decision.

## Costs

From the timing probe and the development baseline (estimates): 6 PRL trainings at about 62 s each, 1 ERM training at about 6 s, and 7 evaluations of 2,000 images at about 45 s each, about 11.5 minutes in total, about 23 minutes with the clean rerun. Disk: under 2 MB of JSON and receipts. CPU only, no network access during the run.

## Rerun tolerance

The clean rerun repeats `scripts/run_extension.py rerun` in a fresh environment from `environment/uv.lock` with the same seeds. Match: every per-arm, per-seed clean accuracy and ProbAcc value within 0.5 points (10 of 2,000 images), the primary estimate within 0.5 points, and the same decision. Timings are excluded. A non-match is reported as a non-match and not retried until it matches.

## Failure handling

- A call that exits non-zero or passes its 1,800 s limit stops the run. Its receipt, progress line and `results/extension-run.json` with `failure_kept: true` are kept.
- Fixes go in `AMENDMENT-<n>.md` and a new output name; the failed directory is never overwritten or deleted.
- If the paper ordering is not shown on the cohort, the primary result is still reported, with the statement that the reduced run did not reproduce PRL above ERM.
- If the mechanism check fails, the primary result is reported as not informative about the threshold mechanism.

## Validation scope

A separate validator, written by a different agent and not importing `src/prl.py` or `scripts/`, recomputes from the raw JSON outputs: every ProbAcc value from `correct_counts` under both inequalities, clean accuracy from `clean_correct`, the cohort indices from the seed-115 rule, the paired differences, discordant counts, intervals and decision, and the mechanism numbers from `step_stats`. Corruption tests at minimum: swap the two PRL arms (the sign must flip), shuffle one arm's per-image counts (the discordance must change), and drop one seed (the run must be rejected).

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Its analysis: `./environment/.venv/bin/python ./scripts/analyze_extension.py`
- The clean rerun (`scripts/run_extension.py rerun`, then `scripts/analyze_extension.py rerun rerun-analysis.json`) and the independent validator.
- Paper-scale training (about 130 hours by extrapolating the timing probe), CIFAR-10 and SVHN, other rho values, and candidates 2, 4 and 5 in IDEAS.md.
- A literature search for later work on the threshold update (not searched at quick depth).
