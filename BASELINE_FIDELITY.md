# Baseline fidelity

Reported, Ours and Tolerance were written on 2026-12-02 before the baseline ran. Verdict was added after it ran.

## Reported

- Source: Robey, Chamon, Pappas, Hassani, ICML 2022 (arXiv 2202.01136v3), Table 3, page 8, MNIST.
- ERM: clean 99.37, ProbAcc(0.1) 97.96, ProbAcc(0.05) 97.96, ProbAcc(0.01) 96.66, PGD 0.01.
- PRL: clean 99.32, ProbAcc(0.1) 99.27, ProbAcc(0.05) 99.01, ProbAcc(0.01) 98.54, PGD 26.03.
- The ordering under test: PRL above ERM on ProbAcc at every rho (by 1.31, 1.05 and 1.88 points), with clean accuracy within 0.05 points.
- Setting stated in the paper: full MNIST, Adadelta at learning rate 1.0 for 150 epochs (Appendix C.1), M = 20, threshold step 1.0, rho chosen by cross-validation and not stated for Table 3, 100 perturbations per test point, single numbers with no seed count.
- The authors release code only. No trained models, logs or result files for MNIST were found in the repository at bd2071d, so this baseline retrains at reduced scale instead of replaying released outputs.

## Ours

- Code: `src/prl.py`, which follows advbench at bd2071d for the network (MNISTNet), the uniform sampler on the l-infinity ball of radius 0.3, the SGD settings (learning rate 0.01, momentum 0.9, weight decay 3.5e-3, batch 64) and the released threshold rule (gradient divided by the batch size, threshold reset to 1 each batch, strict inequality).
- Data: a fixed permutation (seed 0) of the 60,000 MNIST training images. Training uses the first 4,000 images of the 50,000-image pool. The development slice is the first 1,000 images of the 10,000-image held-out block. The MNIST test set is not used here.
- Budget: 1 epoch (63 SGD steps), against 150 epochs on about 60,000 to 70,000 images in the paper. M = 10 and T = 2 against the paper's M = 20; code beta (the paper's rho) = 0.5, the code default.
- Arms: ERM with seed 0, PRL with the released rule with seeds 0 and 1.
- Evaluation: clean accuracy, ProbAcc at rho 0.1, 0.05 and 0.01 under the paper's inequality (at least 1 minus rho of 100 perturbations correct) and under the code's strict inequality, mean accuracy under noise, and 10-step PGD (step 0.1).
- Command: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_baseline.py`

## Tolerance

Stated before running. Absolute values are not compared, because the budget is about 1/2,000 of the paper's in SGD steps and we expect every accuracy to sit several points under Table 3.

- Ordering, ProbAcc(0.1), paper inequality: within tolerance if both PRL seeds score above ERM on the same 1,000 development images.
- Clean accuracy: within tolerance if mean PRL clean accuracy is no more than 2.0 points under ERM.
- Anything else is a discrepancy. A discrepancy does not stop the package; it is recorded here and the protocol states that the paper's ordering was not reproduced at this scale.

## Verdict

Run on 2026-12-02 (actual local execution; outputs, receipts and progress in `results/baseline/`, console log in `results/probe/baseline-console.log`). Development slice: 1,000 held-out training images, 100 perturbations each.

| Arm | Clean | Mean acc. under noise | ProbAcc(0.1) | ProbAcc(0.05) | ProbAcc(0.01) | ProbAcc(0.01), strict | PGD-10 |
|---|---|---|---|---|---|---|---|
| ERM, seed 0 | 78.3 | 77.9 | 73.1 | 71.8 | 70.1 | 68.8 | 0.4 |
| PRL released rule, seed 0 | 84.5 | 83.5 | 79.2 | 78.4 | 75.4 | 73.8 | 0.3 |
| PRL released rule, seed 1 | 84.3 | 84.0 | 79.4 | 78.1 | 75.3 | 73.2 | 0.4 |

- Ordering, within tolerance: both PRL seeds score above ERM at ProbAcc(0.1), by 6.1 points (131 of 1,000 images discordant) and 6.3 points (221 of 1,000 discordant). The ordering also holds at rho 0.05 and 0.01.
- Clean accuracy, within tolerance: PRL is 6.1 points above ERM on average, not under it.
- Differences from the paper, recorded and not hidden: clean, noise and ProbAcc values are 15 to 27 points under Table 3, as expected after 63 SGD steps. At this budget PRL beats ERM on clean accuracy too (the paper has it 0.05 points lower), likely because PRL takes 10 perturbed copies per image per step while ERM takes one; the ordering on ProbAcc here is therefore not evidence for the CVaR mechanism by itself. PGD-10 accuracy is near zero for both arms, so the paper's PGD gap (26.03 against 0.01) is not reproduced at this scale.
- Mechanism seen in the released rule: on the 62 full batches the threshold never moved more than 1/64 = 0.0156 from 1 (both seeds), and at most 1/32 on the last batch of 32 images. The share of sampled losses above the threshold fell from 1.0 on the first step to about 0.30 over the last 10 steps.
- Decision: within tolerance on the stated ordering. The paper's absolute numbers and PGD robustness are out of scope at this scale and the protocol says so.
