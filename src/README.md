# src

`prl.py` holds the reduced-scale ERM and PRL training and evaluation on MNIST: the MNISTNet layers, the uniform perturbation sampler in the l-infinity ball of radius 0.3, the released advbench threshold rule and the exact per-point 0.5 quantile rule, ProbAcc and 10-step PGD evaluation, and the MNIST reader that checks each file's sha256. The network, sampler, SGD settings and released rule follow advbench at bd2071d3ddf36775100819a99137a042da9e7d8e (MIT, notice in `../THIRD_PARTY_NOTICES.md`).

It reads MNIST from `PRL_MNIST_DIR` or, by default, `../../../cache/datasets/mnist` relative to this folder. The file is sealed in `../results/freeze.json`; any change breaks the seal check that `scripts/run_extension.py` runs before training.

It is a library, not a script: `scripts/train_eval.py` and `tests/test_prl.py` import it.
