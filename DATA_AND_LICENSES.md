# Data and licenses

| Item | Source | Version or revision | License | In this package |
|---|---|---|---|---|
| MNIST (4 files) | torchvision mirrors https://ossci-datasets.s3.amazonaws.com/mnist/ and http://yann.lecun.com/exdb/mnist/ | sha256 of each file in `FEASIBILITY.md` | not verified | No. The files sit outside the package (`../../cache/datasets/mnist` or `PRL_MNIST_DIR`). Results and `website/dist/data.json` hold test-set indices and per-image counts, not pixel data. |
| Paper | https://arxiv.org/abs/2202.01136 | v3, PDF sha256 9e6a8888ffefcd1c24bcb76f81366f439cb4a0f567a67dae3dde410cd565d782 | not checked | No. Cited, not copied. |
| advbench | https://github.com/arobey1/advbench | bd2071d3ddf36775100819a99137a042da9e7d8e | MIT, Copyright (c) 2021 Alex Robey | No copy. `src/prl.py` follows its network, perturbation sampler, SGD settings and released threshold rule; notice in `THIRD_PARTY_NOTICES.md`. |
| torch | PyPI wheel, pinned in `environment/uv.lock` | 2.15.0 | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib (wheel metadata) | No. Installed by `uv sync`. |
| torchvision | PyPI wheel | 0.29.2 | BSD (wheel metadata) | No. |
| numpy | PyPI wheel | 2.4.6 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 (wheel metadata) | No. |
| pytest | PyPI wheel | 9.2.0 | MIT (wheel metadata) | No. |
| Vite | npm, `website/package-lock.json` | 7.3.8 | MIT | No. Build tool only, not in `website/dist/`. |
| TypeScript | npm, `website/package-lock.json` | 5.9.3 | Apache-2.0 | No. Build tool only. |
| Unslop design-review method | https://heydamir.design/unslop, commit 620163e | n/a | CC BY 4.0 | No text or code copied; credited in `THIRD_PARTY_NOTICES.md`. |
| Fonts | installed with macOS (Avenir Next Condensed, Hoefler Text, Monaco) | n/a | system fonts | No font files; named in CSS only. |

The remaining packages in `environment/uv.lock` are installed the same way and are not redistributed. Our own code in `src/`, `scripts/`, `tests/`, `validate/` and `website/` is under the MIT license in `LICENSE`.
