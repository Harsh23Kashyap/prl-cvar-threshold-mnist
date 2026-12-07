# Claims

Every sentence and number meant for the site or the email, with its evidence label and the file that backs it. Percent and point values are of the 2,000 cohort images unless a line says otherwise.

## C1

On 2,000 MNIST test images, training PRL with the exact per-point 0.5 quantile as the CVaR threshold gave ProbAcc(0.1) 18.02 points lower than the threshold rule in the released advbench code, averaged over 3 training seeds (95% interval -19.55 to -16.47).

- Label: actual local execution
- Evidence: `results/extension-analysis.json#/primary/estimate`, `results/extension-analysis.json#/primary/ci95`, `results/extension-analysis.json#/primary/n_images`

## C2

All 3 seeds gave the same sign, -22.70, -8.20 and -23.15 points, with 578, 360 and 583 of 2,000 images discordant per seed against a floor of 50.

- Label: actual local execution
- Evidence: `results/extension-analysis.json#/primary/per_seed`, `results/extension-analysis.json#/primary/discordant_per_seed`, `PROTOCOL.md#analysis-plan`

## C3

Mean ProbAcc(0.1) was 81.67% with the released rule (seeds 82.90, 82.65 and 79.45) and 63.65% with the exact quantile (seeds 60.20, 74.45 and 56.30); ERM, with 1 seed, scored 77.40%.

- Label: actual local execution
- Evidence: `results/extension-analysis.json#/secondary/prl-released`, `results/extension-analysis.json#/secondary/prl-quantile`, `results/extension-analysis.json#/secondary/erm`

## C4

Under the decision rule sealed before the run the result is "released higher": the 95% interval excludes 0, the absolute estimate is above the 2.5-point floor, and all 3 seeds agree.

- Label: locally frozen
- Evidence: `results/extension-analysis.json#/primary/decision`, `PROTOCOL.md#analysis-plan`, `results/freeze.json`

## C5

On the same 2,000 images the released rule scored 4.27 points above ERM at ProbAcc(0.1) (95% interval 2.68 to 5.88), so the paper's ordering of PRL above ERM holds at this scale.

- Label: actual local execution
- Evidence: `results/extension-analysis.json#/paper_ordering_released_minus_erm/estimate`, `results/extension-analysis.json#/paper_ordering_released_minus_erm/ci95`

## C6

With the released rule the threshold stayed within 1/64 of 1 on all 62 full batches in 3 of 3 seeds, so the released code trained close to a fixed hinge at loss 1; with the exact quantile it sat on average 1.210, 1.043 and 1.247 away from 1.

- Label: authored diagnostic
- Evidence: `results/extension-analysis.json#/mechanism_check/prl-released`, `results/extension-analysis.json#/mechanism_check/prl-quantile`

## C7

The released code divides the threshold gradient by the batch size and resets the threshold to 1 at every batch, while the paper's Algorithm 1 has no 1/B factor; Algorithm 1 as printed was not run.

- Label: authored diagnostic
- Evidence: `READ_COVERAGE.json#/open_questions/2`, `BASELINE_FIDELITY.md#verdict`

## C8

The exact quantile also lowered clean accuracy, by 23.65, 8.40 and 23.55 points per seed (released 87.10, 86.55 and 83.85; quantile 63.45, 78.15 and 60.30), so at 63 steps the quantile arm may be under-trained overall rather than weaker only under noise.

- Label: actual local execution
- Evidence: `results/extension-analysis.json#/secondary/prl-released`, `results/extension-analysis.json#/secondary/prl-quantile`

## C9

One untested candidate: in the first batch every sampled loss was above the released threshold in all 3 released seeds, and while that holds the released gradient is 0.2 times the sum over all 10 samples, twice their mean, while the quantile gradient is 0.2 times the sum over the top 5, their mean.

- Label: proposed
- Evidence: `src/prl.py`, `results/extension/prl-released-s0.json#/step_stats/0/active_fraction`, `results/extension/prl-released-s1.json#/step_stats/0/active_fraction`, `results/extension/prl-released-s2.json#/step_stats/0/active_fraction`

## C10

10-step PGD accuracy was at most 7.70% for every arm (released 0.35, 0.30 and 0.80; quantile 4.65, 1.85 and 7.70; ERM 0.00), so the paper's PGD gap of 26.03 against 0.01 is not reproduced at this scale.

- Label: actual local execution
- Evidence: `results/extension-analysis.json#/secondary`, `BASELINE_FIDELITY.md#reported`

## C11

Absolute accuracy sits far under the paper's Table 3 (PRL 99.27 and ERM 97.96 at ProbAcc(0.1)) after 63 SGD steps on 4,000 training images, against 150 epochs of Adadelta on full MNIST in the paper.

- Label: actual local execution
- Evidence: `BASELINE_FIDELITY.md#reported`, `PROTOCOL.md#methods`, `results/extension-analysis.json#/secondary`

## C12

Both PRL arms used the advbench MNIST network, uniform perturbations in the l-infinity ball of radius 0.3, SGD at learning rate 0.01 with batch 64, beta = 0.5 and M = 10 samples per image, with the same initial weights and batch order per seed; ProbAcc(0.1) counts an image when at least 90 of its 100 perturbed copies are classified correctly.

- Label: locally frozen
- Evidence: `PROTOCOL.md#methods`, `PROTOCOL.md#primary-endpoint`, `results/freeze.json`

## C13

A validator written separately, importing none of the training or analysis code, recomputed the results from the raw outputs: 38 of 38 checks passed and 10 of 10 planted corruptions were rejected.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`, `results/extension-validation.json#/checks`, `results/extension-validation.json#/corruption_tests`

## C14

A clean rerun of all 7 runs matched the sealed run on 52 of 52 compared fields, with a largest difference of 0.0 points against a 0.5-point tolerance.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`, `results/rerun.json#/compared`, `results/rerun.json#/largest_value_difference_points`

## C15

The power check run before the seal gave a minimum detectable effect of 2.44 points at 2,000 images (80% power, two-sided 5%), under the 2.5-point precision floor.

- Label: actual local execution
- Evidence: `results/power-check.json`, `PROTOCOL.md#analysis-plan`

## C16

Limits: 3 seeds per PRL arm and 1 for ERM, MNIST only, one CVaR level (beta 0.5), and the 2,000 cohort images were evaluated twice, by the sealed run and the clean rerun.

- Label: actual local execution
- Evidence: `results/exposure-ledger.md`, `PROTOCOL.md#methods`

## C17

Not run: a test of the gradient-scale candidate, Algorithm 1 as printed, paper-scale training (about 130 hours by extrapolating the timing probe), CIFAR-10, SVHN and other rho values.

- Label: unrun
- Evidence: `PROTOCOL.md#unrun`, `results/probe/timing-probe.json`
