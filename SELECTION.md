# Paper selection

Checked 2026-12-02. Rule for this package: shortlist at most 2 papers and take the first that passes the feasibility gate: CPU-only Apple laptop, free tools, pip-installable code, public data, and a primary experiment that runs in under 30 minutes on a CPU counting its clean rerun (about 15 minutes per run, estimated conservatively).

## Candidate 1: Shared Representations for Personalized Federated Learning (2021)

- Authors as listed on the professor's homepage: L. Collins, H. Hassani, A. Mokhtari, S. Shakkottai. Hassani is second of 4.
- Open access: https://arxiv.org/pdf/2102.07078.pdf (linked from the homepage; PDF not downloaded). Venue not checked in this stage.
- Code: I tried https://github.com/lgcollins/FedRep. An unauthenticated `git ls-remote` on 2026-12-02 failed with "could not read Username", which is what GitHub returns for a repository that is missing or private. I did not confirm this URL against the paper text.
- Data: not checked.
- Gate: authorship pass, access pass, artifact fail (no reachable code at the URL tried). Stopped here under the speed rule.
- Substance scores: not scored, because it failed the gate.

## Candidate 2: Probabilistically Robust Learning: Balancing Average- and Worst-case Performance (ICML 2022)

- Venue: ICML 2022, PMLR 162 (first page of the PDF). Version read: arXiv 2202.01136v3, 7 Jun 2022.
- Authors and affiliations from the PDF: Alexander Robey (Penn ESE), Luiz F. O. Chamon (UC Berkeley), George J. Pappas (Penn ESE), Hamed Hassani (Penn ESE). Hassani is last author of 4. The professor's homepage lists the paper under "Some Recent Publications" with a link to arXiv 2202.01136.
- Open access: https://arxiv.org/abs/2202.01136
- Code: https://github.com/arobey1/advbench (named in Appendix C), commit bd2071d3ddf36775100819a99137a042da9e7d8e (3 Mar 2023). License: MIT (LICENSE.md, "Copyright (c) 2021 Alex Robey"). The algorithm is `CVaR_SGD` in `advbench/algorithms.py`. The shipped requirements.txt is a conda export for linux-64 with CUDA 11.1, so the environment will be rebuilt from pip wheels (torch, torchvision, pandas, humanfriendly).
- Data: MNIST through torchvision, public. The data license is not verified in this stage; the design stage records it.
- Gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: pass (MIT code that contains the method and the ProbAcc evaluator).
  - Data: pass.
  - Compute fit: pass at reduced scale, estimated and not measured. The MNIST network costs about 12 million multiply-adds per image. One training step at the code defaults (M = 20 perturbation samples, T = 5 inner steps, batch 64) runs 100 forward passes of the batch and one backward pass over 20 of them, about 0.2 TFLOP. Paper scale (150 epochs in Appendix C.1, 50 in the code) would take many hours on this CPU. A reduced run of ERM and PRL on a 10,000-image training subset for 3 epochs with M = 10 and T = 2, evaluated on 2,000 test images with 100 perturbations each plus a 10-step PGD check, comes to about 44 TFLOP: about 15 minutes at a conservative 50 GFLOP/s, about 29 minutes with its clean rerun. The design stage must time one PRL epoch first and shrink the training subset if the measured rate is lower.
  - Scale: the compared claim is PRL against ERM on ProbAcc(ρ) on MNIST. Table 3 reports 97.96 against 99.27 at ρ = 0.1 and 96.66 against 98.54 at ρ = 0.01, with clean accuracy 99.37 against 99.32. On 2,000 test images the standard error of a 97% accuracy is about 0.4 points, so a gap near 1.9 points is measurable. Whether the gap holds after 3 epochs is unknown until run.
  - Not a wall-clock timing study: the paper's lower-cost claim is not part of the reproduced result.
- Substance scores (total 75 of 100):
  - Scientific value 22 of 30: a framework with a stated theory section and a simple algorithm with a convex inner problem.
  - Centrality 22 of 25: Hassani is senior author and the work sits in his adversarial robustness line.
  - Headroom 15 of 20: reading the released code against the paper found checkable differences in the data split, the optimizer, the step on the CVaR threshold and the ProbAcc inequality.
  - Scale invariance 8 of 15: MNIST with a small CNN is the smallest setting in the paper, but its reported gap is under 2 points and the training budget must be cut by more than 10 times.
  - Application and fit 8 of 10: adversarial and probabilistic robustness fits the stated area; 2 points off because it trains a neural network with PyTorch on a CPU.

## Chosen paper

Chosen paper: Probabilistically Robust Learning: Balancing Average- and Worst-case Performance (Robey, Chamon, Pappas, Hassani; ICML 2022; arXiv 2202.01136v3). It is the first of the 2 shortlisted candidates to pass the gate: MIT code with the method, public data, and a reduced MNIST run that is estimated to fit the 30-minute budget with its clean rerun.
