"""Sealed extension run on the evaluation cohort: PRL with the released threshold rule, PRL with the
exact-quantile threshold, and ERM as the reference for the paper's ordering.

Refuses to start unless results/freeze.json matches every sealed file, and refuses to overwrite results.
Optional argument: output name under results/ (default "extension"; the clean rerun uses "rerun").
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

SEEDS = (0, 1, 2)
ARMS = ("prl-released", "prl-quantile")
ERM_SEEDS = (0,)
N_TRAIN = 4000
N_EVAL = 2000
EPOCHS = 1


def preflight(pkg, out):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("no seal: results/freeze.json is missing")
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit("seal check failed: " + "; ".join(changed))
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")


def command(arm, seed, out_dir):
    return [sys.executable, os.path.join(HERE, "train_eval.py"), "--arm", arm, "--seed", str(seed),
            "--n-train", str(N_TRAIN), "--epochs", str(EPOCHS), "--eval-set", "cohort", "--n-eval", str(N_EVAL),
            "--out", os.path.join(out_dir, f"{arm}-s{seed}.json")]


def main(pkg=PKG, out_name="extension"):
    out = os.path.join(pkg, "results", out_name)
    preflight(pkg, out)
    os.makedirs(out)
    outputs, exit_code = [], 0
    plan = [(arm, seed) for seed in SEEDS for arm in ARMS] + [("erm", seed) for seed in ERM_SEEDS]
    for arm, seed in plan:
        name = f"{arm}-s{seed}"
        rec = integrity.run_with_receipt(command(arm, seed, out), os.path.join(out, f"{name}.receipt.json.gz"),
                                         cwd=pkg, timeout=1800)
        integrity.append_progress(os.path.join(out, "progress.jsonl"),
                                  {"run": name, "returncode": rec["returncode"], "seconds": rec["seconds"],
                                   "stdout_tail": rec["stdout"][-600:], "stderr_tail": rec["stderr"][-600:]})
        if rec["returncode"] != 0:
            exit_code = rec["returncode"] if rec["returncode"] is not None else 124
            break
        outputs.append(os.path.relpath(os.path.join(out, f"{name}.json"), pkg))
    record = {"ran": True, "exit_code": exit_code, "failure_kept": bool(exit_code), "outputs": outputs,
              "seal_checked": True, "seeds": list(SEEDS), "erm_seeds": list(ERM_SEEDS), "arms": list(ARMS) + ["erm"],
              "n_train": N_TRAIN, "n_eval": N_EVAL}
    with integrity.open_new(os.path.join(pkg, "results", f"{out_name}-run.json")) as f:
        json.dump(record, f, indent=1)
    return exit_code


if __name__ == "__main__":
    sys.exit(main(out_name=sys.argv[1] if len(sys.argv) > 1 else "extension"))
