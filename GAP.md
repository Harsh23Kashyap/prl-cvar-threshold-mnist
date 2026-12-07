# Gap analysis

Paper: Robey, Chamon, Pappas, Hassani, Probabilistically Robust Learning, ICML 2022 (arXiv 2202.01136v3). Code: advbench at bd2071d. Quick depth, 2026-12-02.

## Demonstrated

- On MNIST, CIFAR-10 and SVHN, PRL (Algorithm 1, which trains on the CVaR upper bound of the rho-ess sup of the loss over uniform perturbations) scores higher ProbAcc than ERM at rho 0.1, 0.05 and 0.01 while clean accuracy stays near ERM (Tables 1 to 3).
- MNIST (Table 3): PRL against ERM is 99.27 against 97.96 at ProbAcc(0.1), 98.54 against 96.66 at ProbAcc(0.01), and 99.32 against 99.37 clean. Each cell is one number; no seed count or interval appears in the pages read.
- Assumptions: additive perturbations in an l-infinity ball (radius 0.3 on MNIST), uniform r, 100 perturbations per test point, rho picked by cross-validation and not reported per table.
- Proposition 5.1: CVaR is the tightest convex upper bound of the rho-ess sup and equals it only at rho = 0 or 1, so Algorithm 1 trains on a bound, not on the probabilistic objective itself.

## Reproducible here

- The MNIST comparison of PRL and ERM, at reduced scale on this CPU. Timing probe (results/probe/timing-probe.json, 10 torch threads): ERM 0.080 s per batch of 64; PRL with M = 10 and T = 2 0.94 s per batch; evaluation 0.26 ms per image per perturbation; 10-step PGD 4.5 ms per image.
- Paper scale is out of reach: extrapolating the probe to M = 20, T = 5 gives about 2.9 s per batch, and 150 epochs over about 1,100 batches comes to roughly 130 hours. This is an estimate from the probe, not a measurement.
- We therefore train on 4,000 training images for 1 epoch (63 SGD steps) and compare against the paper's ordering only, not its absolute numbers.
- CIFAR-10 and SVHN with ResNet-18 are not attempted.

## Weakness

- The released threshold rule does not match Algorithm 1. advbench `CVaR_SGD.step` resets the threshold alpha to 1 for every batch (algorithms.py line 410) and divides its gradient by the batch size (line 428). The gradient step uses alpha after T minus 1 updates, so alpha can sit at most (T minus 1) times max(1, 1/beta minus 1) divided by B from 1. At the code defaults (B = 64, T = 5, beta = 0.5) that is 4/64 = 0.0625; at our T = 2 it is 1/64. The released code therefore trains on something close to the fixed hinge 1 + mean((loss minus 1)_+)/beta, not on CVaR at level beta. Algorithm 1 in the paper has no 1/B factor. Tested by `tests/test_prl.py::test_released_alpha_moves_at_most_step_over_batch`.
- The released MNIST loader sets train, validation and test to the same 70,000 images (datasets.py lines 141 to 145).
- The released ProbAcc uses a strict inequality (evalulation_methods.py line 186), so at rho = 0.01 with 100 samples it needs 100 of 100 correct, where equation 6.1 accepts 99 of 100. Tested by `test_prob_acc_inequalities`.
- The MNIST gap is under 2 points, from single runs.

## Prior work

- The paper already compares PRL with ERM+DA (training on the mean loss over perturbations, the beta = 1 end of the same family) and with TERM, N-HMC, FGSM, PGD, TRADES and MART in Table 3. ERM+DA trails PRL by 0.81 points at ProbAcc(0.1) and 1.24 at ProbAcc(0.01) on MNIST.
- The paper does not discuss how the threshold alpha is solved in the released code, or whether the inner problem is solved at all at T = 5. Later work was not searched at quick depth.

## Outcomes

- Useful: solving the threshold exactly (the per-point (1 minus beta) quantile of the M losses) changes ProbAcc(0.1) by at least the minimum detectable effect in PROTOCOL.md, with the same sign in every seed, and the mechanism check shows the released alpha within its bound of 1 while the exact alpha moves well away from 1. Either sign is informative: up means the released rule under-solves the CVaR problem; down means the fixed hinge at 1 is the better objective at this scale.
- Tie: the 90% interval of the paired difference sits inside the equivalence margin. Then the threshold rule does not matter at this scale, and the ProbAcc gain over ERM comes from training on perturbed copies with a loss cutoff rather than from the CVaR level.
- Failure: the reduced run does not show PRL above ERM on ProbAcc (the comparison then says nothing about the paper's mechanism), a run crashes or exceeds its time limit, or the interval is too wide to decide (inconclusive).
