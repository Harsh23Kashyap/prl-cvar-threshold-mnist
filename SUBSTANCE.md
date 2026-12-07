# Substance

## What an expert learns

In the released PRL code the CVaR threshold stays within 1/64 of 1, so PRL as released trains close to a fixed hinge at loss 1, and at 63 SGD steps on MNIST replacing that rule with the exact per-point 0.5 quantile lowered ProbAcc(0.1) by 18.02 points on 2,000 test images (95% interval -19.55 to -16.47, 3 of 3 seeds the same sign), with clean accuracy falling as well.

## Strongest objection

The exact-quantile arm also lost 8.40 to 23.65 points of clean accuracy per seed, so the gap may come from slower training in a 63-step budget, for example a smaller gradient early on (an untested candidate from the loss in `src/prl.py`), and not from what the threshold does to robustness. At the paper's 150 epochs of Adadelta on full MNIST the two rules could end close together. A gradient-matched or longer run would separate these explanations, and it is unrun.

## Auditor verdict

Accept, not thin. The primary result, -18.02 points on 2,000 images with 3 of 3 seeds the same sign, sits beside its control (the released rule 4.27 points above ERM, 95% interval 2.68 to 5.88). A validator written separately recomputed it (38 of 38 checks, 10 of 10 planted corruptions rejected), and a clean rerun matched on 52 of 52 fields. The objection above is real and untested, so the result supports "at 63 SGD steps the exact quantile trains worse", not a claim about the two rules at the paper's scale.
