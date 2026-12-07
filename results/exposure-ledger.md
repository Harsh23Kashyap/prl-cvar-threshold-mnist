# Exposure ledger

What data each step looked at before and after the seal. Times are local, 2026-12-02.

| When | Step | Images used | Outputs seen |
|---|---|---|---|
| before seal | MNIST checksum check | none opened as images; file-level md5 and sha256 of all 4 files | hashes only |
| before seal | timing probe (`results/probe/timing-probe.json`) | training pool positions 0 to 639 (training), held-out block positions 0 to 499 (timing only) | timings only; no accuracy was printed |
| before seal | development baseline (`results/baseline/`) | training pool positions 0 to 3,999 (training), held-out block positions 0 to 999 (development slice) | all metrics on the development slice |
| before seal | power check (`results/power-check.json`) | the baseline outputs above | discordance and standard errors on the development slice |
| after seal, 02:04 to 02:26 | sealed extension run (`results/extension/`, 7 runs) | training pool positions 0 to 3,999 (training); MNIST test cohort, the 2,000 test images from the seed-115 rule (evaluation) | all metrics on the cohort for prl-released and prl-quantile seeds 0 to 2 and erm seed 0 |
| after seal, 02:26 to 02:28 | sealed analysis (`results/extension-analysis.json`) | the 7 run outputs above | primary estimate, intervals, decision, paper ordering and mechanism numbers |
| after seal, 02:34 to 02:53 | clean rerun (`results/rerun/`, 7 runs, same code and seeds) | training pool positions 0 to 3,999 (training); the same 2,000-image test cohort (evaluation) | all metrics on the cohort, identical to the sealed run |
| after seal, 02:54 | sealed analysis on the rerun (`results/rerun-analysis.json`) | the 7 rerun outputs | the same numbers as the sealed analysis |
| after seal, 02:44 to 02:56 | independent validator and rerun comparison (`validate/`) | the run outputs of both directories; no model was run | recomputed metrics, intervals, decision and mechanism numbers |

- Split: fixed permutation (seed 0) of the 60,000 MNIST training images; positions 0 to 49,999 are the training pool and 50,000 to 59,999 the held-out block (`src/prl.py`, `split_indices`).
- MNIST test set: not evaluated, not plotted and not inspected before the seal. The evaluation cohort is the first 2,000 test images under a fixed permutation (seed 115), set in PROTOCOL.md before any model saw them.
- The exact-quantile arm has not been trained or evaluated on any data before the seal; only the unit tests ran it on random tensors.
- After the seal the cohort has been evaluated twice, by the sealed run and by the clean rerun with the same code and seeds. The other 8,000 MNIST test images remain unevaluated.
