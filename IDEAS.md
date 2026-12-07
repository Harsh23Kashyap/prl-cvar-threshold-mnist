# Ideas

Quick depth, 2026-12-02. Each candidate is cheap enough for this CPU at the reduced scale in GAP.md.

## Candidates

1. Exact threshold. Replace the released alpha update (reset to 1, gradient divided by B) with the closed-form minimizer of alpha + mean((loss minus alpha)_+)/beta, which is the per-point (1 minus beta) quantile of the M sampled losses. Same samples, same M, same optimizer. Chosen.
2. Algorithm 1 as printed. Keep the iterative update but drop the 1/B factor (step 1.0, T = 2), so alpha follows the paper's line 6. Not chosen: with step 1.0 and no damping, alpha can jump by up to 1 per step, so a second free parameter (the step size) would need tuning that the quick budget does not cover.
3. Inequality audit. Score the same trained models with ProbAcc under the paper's inequality and the code's strict one. Kept as a secondary measure: it needs no extra training.
4. Leak check. Train once on the released overlapping split and once on a proper split, and compare ProbAcc. Not chosen: it needs full-size training to say anything.
5. Matched augmentation control. ERM on the mean loss over the same M perturbed copies (beta = 1). Not chosen: the paper already reports ERM+DA in Table 3.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the source paper itself: its Algorithm 1 states the threshold update without the 1/B factor, and its Section 5 attributes the convex bound to Nemirovski and Shapiro (2007). Its Table 3 baselines ERM+DA and TERM are the nearest alternative objectives seen; neither changes how the CVaR threshold is solved.

## Chosen hypothesis

In the released code the CVaR threshold stays within 1/64 of 1 at T = 2 and B = 64, so PRL trains on a fixed hinge at loss 1 instead of CVaR at level beta = 0.5. Setting alpha to the per-point empirical 0.5 quantile of the M losses makes each step follow CVaR at level 0.5.

- Mechanism check (recorded per step): the mean |alpha minus 1| for the released rule stays at or under 1/64, while the exact rule's mean alpha falls well under 1 as the losses fall; the share of sampled losses above alpha is near 0.5 for the exact rule by construction and drifts with the loss level for the released rule.
- Outcomes that can be told apart on ProbAcc(0.1) of the exact rule minus the released rule: higher by at least the minimum detectable effect in all seeds (the released rule under-solves the threshold and costs probabilistic robustness); a tie inside the equivalence margin (the CVaR level does not matter here); lower by at least the minimum detectable effect in all seeds (the fixed hinge helps). Anything else is inconclusive.
