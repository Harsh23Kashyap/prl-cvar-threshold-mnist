# Environment

CPU-only Python environment for the reduced MNIST runs. Pins: `uv.lock` (39 packages; torch 2.15.0, torchvision 0.29.2, numpy 2.4.6, pytest 9.2.0) built from `pyproject.toml` with CPython 3.11.

## Fresh machine

1. Install uv (tested with 0.11.31) and CPython 3.11 (`uv python install 3.11` works if none is present).
2. From this folder: `uv sync --python 3.11 --frozen`. This creates `.venv/` from the lockfile without re-resolving.
3. Put the four MNIST files in a folder and point `PRL_MNIST_DIR` at it, or place them at `../../../cache/datasets/mnist` relative to `src/`. The files and their sha256 are listed in FEASIBILITY.md; `src/prl.py` refuses any file whose hash differs. torchvision's mirrors are https://ossci-datasets.s3.amazonaws.com/mnist/ and http://yann.lecun.com/exdb/mnist/.
4. Check: `.venv/bin/python -m pytest -q ../tests` should report 13 passed.

No GPU, Docker, account or credential is needed. The runs read only the MNIST files.
