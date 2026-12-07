# Sources

All accessed 2026-12-02.

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Hamed Hassani homepage | https://www.seas.upenn.edu/~hassani/ | page as fetched 2026-12-02 | not stated | title, departments, publication list used to confirm authorship |
| Penn Engineering faculty directory | https://directory.engineering.upenn.edu/hamed-hassani/ | page as fetched 2026-12-02 | not stated | official title and department |
| Penn CIS faculty list | https://www.cis.upenn.edu/faculty/ | page as fetched 2026-12-02 | not stated | secondary listing of the title |
| Robey, Chamon, Pappas, Hassani. Probabilistically Robust Learning: Balancing Average- and Worst-case Performance. ICML 2022, PMLR 162 | https://arxiv.org/abs/2202.01136 | arXiv v3 (7 Jun 2022), PDF sha256 9e6a8888ffefcd1c24bcb76f81366f439cb4a0f567a67dae3dde410cd565d782 | not checked | the chosen paper: method, Tables 1 to 3, Figures 3 and 4, Appendix C |
| arXiv export API record for 2202.01136 | http://export.arxiv.org/api/query?id_list=2202.01136 | fetched 2026-12-02 | arXiv metadata | author list and version |
| advbench (code released with the paper) | https://github.com/arobey1/advbench | bd2071d3ddf36775100819a99137a042da9e7d8e (3 Mar 2023) | MIT (LICENSE.md, Copyright (c) 2021 Alex Robey) | PRL algorithm (CVaR_SGD), ERM, MNIST network and data loader, ProbAcc evaluator, hyperparameter defaults |
| MNIST (4 idx files, copy in the shared download cache) | mirrors listed in torchvision 0.29.2: https://ossci-datasets.s3.amazonaws.com/mnist/ and http://yann.lecun.com/exdb/mnist/ | md5 of all 4 files matches torchvision 0.29.2 `datasets/mnist.py` lines 43 to 46; sha256 in FEASIBILITY.md | not verified | training pool, development slice and evaluation cohort |
| Collins, Hassani, Mokhtari, Shakkottai. Shared Representations for Personalized Federated Learning (2021) | https://arxiv.org/pdf/2102.07078.pdf | link only, not downloaded | not checked | shortlisted candidate 1 |
| Code URL tried for candidate 1 | https://github.com/lgcollins/FedRep | unreachable without credentials on 2026-12-02 | not available | gate check only |
| PyTorch and torchvision | https://pypi.org/project/torch/ and https://pypi.org/project/torchvision/ | torch 2.15.0, torchvision 0.29.2, pinned in environment/uv.lock | torch METADATA License-Expression: Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib; torchvision METADATA License: BSD (both read from the installed wheels) | training and evaluation |
