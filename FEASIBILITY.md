# Feasibility

Checked 2026-12-02 on the laptop that will run the extension.

## Machine and tools

- Apple silicon, 14 cores (`sysctl -n hw.ncpu`), macOS (Darwin 25.6.0), CPU only. torch uses 10 threads by default. Free disk at the start: 30 GB.
- uv 0.11.31, CPython 3.11.15 (Homebrew).
- torch 2.15.0 (wheel tag cp311-cp311-macosx_14_0_arm64), torchvision 0.29.2, numpy 2.4.6, pytest 9.2.0. 39 packages in total, all pinned in `environment/uv.lock`.
- The released `requirements.txt` is a conda export for linux-64 with CUDA 11.1 and is not used. advbench itself is not installed; `src/prl.py` follows the parts of it on the reproduced path (MIT, see THIRD_PARTY_NOTICES.md).

## Install commands actually used

```
cd ./environment
export UV_CACHE_DIR=<workspace>/cache/uv
uv lock --python 3.11     # Resolved 39 packages in 848ms
uv sync --python 3.11     # 2.2 s, every wheel came from the shared cache
```

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| environment/uv.lock | as written 2026-12-02 | 7bc98e0248eccfdaa31d5331fe58f5231e3d05c07ff4f09dbb431c01fbacee45 |
| environment/pyproject.toml | as written 2026-12-02 | b208bd2268f51ab82222c26f78f253b2a3dd7b8d4b84f2f6b932215a3e50036c |
| advbench | bd2071d3ddf36775100819a99137a042da9e7d8e | git commit, read in the shared cache |
| paper PDF | arXiv 2202.01136v3 | 9e6a8888ffefcd1c24bcb76f81366f439cb4a0f567a67dae3dde410cd565d782 |
| train-images-idx3-ubyte.gz | MNIST | 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609 |
| train-labels-idx1-ubyte.gz | MNIST | 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c |
| t10k-images-idx3-ubyte.gz | MNIST | 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6 |
| t10k-labels-idx1-ubyte.gz | MNIST | f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6 |

The md5 of each MNIST file matches the list in torchvision 0.29.2 (`torchvision/datasets/mnist.py` lines 43 to 46), which names the mirrors https://ossci-datasets.s3.amazonaws.com/mnist/ and http://yann.lecun.com/exdb/mnist/. `src/prl.py` checks the sha256 of each file before reading it. The four files total 11.6 MB and sit in the shared cache, not in the package.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 13 passed in 3.76 s (final run before the seal).
- Timing probe through `prt heavy` (results/probe/timing-probe.json): ERM 0.0798 s per batch of 64; PRL with the released rule, M = 10, T = 2, 0.9395 s per batch; PRL with the exact-quantile rule, M = 10, 0.857 s per batch; evaluation 0.258 ms per image per perturbation; 10-step PGD 4.5 ms per image.
- Budget for the sealed run (estimate from the development baseline, which took 60.6 and 63.3 s per PRL training and 19.6 to 24.2 s per evaluation of 1,000 images): 6 PRL trainings at about 62 s, 1 ERM training at about 6 s, and 7 evaluations of 2,000 images at about 45 s. About 11.5 minutes in total, about 23 minutes with the clean rerun.
