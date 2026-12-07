# tests

`test_prl.py` checks the two threshold rules (the exact quantile minimizes the CVaR objective; the released rule moves at most its step size over the batch size), ProbAcc under both inequalities, one PRL step under each rule, the fixed and disjoint training and development split, the refusals of the runner and the worker (no seal, changed seal, existing output), the decision rule, and the analysis end to end on synthetic records. Run from the package folder:

```
environment/.venv/bin/python -m pytest -q tests
```

Expected: 13 passed (3.76 s on the original laptop). The tests do not read the MNIST files. The file is sealed in `results/freeze.json`.
