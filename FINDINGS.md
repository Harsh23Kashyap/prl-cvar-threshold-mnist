# Findings

Question: does solving the CVaR threshold exactly change the probabilistic robustness that PRL (Robey, Chamon, Pappas, Hassani, ICML 2022, arXiv 2202.01136v3) delivers, compared with the threshold rule in the released advbench code at commit bd2071d? MNIST at reduced scale, CPU only. Evidence labels: the protocol is locally frozen, the runs are actual local execution, and the numbers were checked by separately implemented local validation and a clean rerun.

## Primary result

On 2,000 MNIST test images (the first 2,000 of a seed-115 permutation of the 10,000), training with the exact per-point 0.5 quantile as the threshold (`prl-quantile`) gave lower ProbAcc(0.1) than the released rule (`prl-released`). The paired difference, quantile minus released and averaged over training seeds 0, 1 and 2, is -18.02 points, with a 95% bootstrap interval of -19.55 to -16.47 (90% interval -19.28 to -16.73). Each seed has the same sign: -22.70, -8.20 and -23.15 points. Per seed, 578, 360 and 583 of the 2,000 images were discordant, against a floor of 50. Under the decision rule sealed before the run, the result is "released higher".

ProbAcc(0.1) counts an image when at least 90 of its 100 uniform perturbations in the l-infinity ball of radius 0.3 are classified correctly (the paper's equation 6.1). Percent of the 2,000 cohort images:

| Arm | Seed 0 | Seed 1 | Seed 2 | Mean |
|---|---|---|---|---|
| prl-released (control) | 82.90 | 82.65 | 79.45 | 81.67 |
| prl-quantile (extension) | 60.20 | 74.45 | 56.30 | 63.65 |
| erm (reference, seed 0 only) | 77.40 | not run | not run | 77.40 |

## Control and the paper's ordering

The control is the released rule with the same network, data, seeds, optimizer, beta = 0.5, M = 10 samples per image and evaluation perturbations. For each seed both PRL arms start from the same weights and see the same batch order. On the same 2,000 images the control scored 4.27 points above ERM at ProbAcc(0.1), 95% interval 2.68 to 5.88 (per seed 5.50, 5.25 and 2.05), so the paper's ordering of PRL above ERM holds at this scale.

## Mechanism check

It passed for both arms. With the released rule, the batch-mean distance of the threshold from 1 never exceeded 0.015625 (1/64) on any of the 62 full batches, in 3 of 3 seeds, so the released code trained close to a fixed hinge at loss 1. With the exact quantile the threshold sat on average 1.210, 1.043 and 1.247 away from 1 (floor 0.1). The two arms did train on different thresholds.

## Secondary measures

Clean accuracy was 87.10, 86.55 and 83.85 for the released rule, 63.45, 78.15 and 60.30 for the exact quantile, and 81.10 for ERM. 10-step PGD accuracy was 0.35, 0.30 and 0.80 for the released rule, 4.65, 1.85 and 7.70 for the exact quantile, and 0.00 for ERM. None of these change the primary decision.

## Checks on the numbers

- Separately implemented local validation: a validator written by a different agent, importing nothing from the training or analysis code, recomputed every ProbAcc value, clean accuracy, the cohort, the paired differences, intervals, decision and mechanism numbers from the raw outputs. 38 of 38 checks passed and 10 of 10 planted corruptions were rejected.
- Clean rerun: all 7 runs repeated with bytecode and caches off matched the sealed run on 52 of 52 compared fields. The largest difference was 0.0 points, against a 0.5-point tolerance.
- Precision: before the seal, the power check gave a minimum detectable effect of 2.44 points at 2,000 images (80% power, two-sided 5%), under the 2.5-point floor. The absolute estimate of 18.02 points is above that floor, so the result is not inconclusive.

## What failed or did not reproduce

- Absolute accuracy sits far under the paper's Table 3, where MNIST PRL scores 99.27 at ProbAcc(0.1) and ERM 97.96. Here the released rule reached 79.45 to 82.90 and ERM 77.40.
- The paper's PGD gap (26.03 for PRL against 0.01 for ERM) is not reproduced. PGD-10 accuracy was at most 7.70 for every arm.
- The protocol named two outcomes: different ProbAcc if the CVaR level drives it, a tie if the gain comes from training on perturbed copies with a loss cutoff. The result is not a tie. Because the quantile arm also lost clean accuracy, it does not show that the CVaR level drives ProbAcc either.

## Differences in setup and limits

- Scale: 4,000 training images, 1 epoch, 63 SGD steps at learning rate 0.01 with momentum 0.9. The paper's Appendix C.1 trains 150 epochs of Adadelta on full MNIST. We used M = 10 and T = 2 where the paper uses M = 20; beta = 0.5 is the code default, because the paper does not state the rho behind Table 3.
- Threshold rule: the released code divides the threshold gradient by the batch size and resets the threshold to 1 at every batch. The paper's Algorithm 1 has no 1/B factor. This study compares the released rule with an exact quantile; Algorithm 1 as printed was not run.
- The exact quantile also lowered clean accuracy, by 23.65, 8.40 and 23.55 points per seed, so at 63 steps the quantile arm may be under-trained overall rather than weaker only under noise. One untested candidate comes from the loss in `src/prl.py`. In the first batch every sampled loss was above the released threshold (within 1/64 of 1), in all 3 released seeds. While that holds, the released gradient is 0.2 times the sum over all 10 samples, twice their mean, and the quantile gradient is 0.2 times the sum over the top 5, their mean. At one learning rate the released arm may take larger steps early.
- The quantile arm varies widely across seeds (ProbAcc(0.1) 56.30 to 74.45), with 3 seeds per PRL arm and 1 for ERM.
- MNIST only, at one CVaR level (beta 0.5). The MNIST license was not verified.
- PGD-10 is checked only as a whole count of 2,000 images, with no per-image record, and the validator could not recompute the seed-0 training pool because training indices were not recorded.
- The 2,000 cohort images were evaluated twice, by the sealed run and by the clean rerun, with the same code and seeds. No choice was made after either evaluation.

## Unrun

- A test of the gradient-scale candidate, such as the quantile arm with a matched gradient scale or more steps. No script exists yet.
- Algorithm 1 as printed, without the 1/B factor. No script exists yet.
- Paper-scale training (about 130 hours by extrapolating the timing probe), CIFAR-10, SVHN and other rho values. No script exists yet.
- A literature search for later work on the threshold update, and a fresh reproduction on another machine.
