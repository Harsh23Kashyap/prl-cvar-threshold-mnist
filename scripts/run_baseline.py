"""Development-slice baseline: ERM (seed 0) and PRL with the released rule (seeds 0 and 1).

Each arm runs as a subprocess with a gzip receipt. Existing outputs are never overwritten.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

OUT = os.path.join(PKG, "results", "baseline")
RUNS = [("erm", 0), ("prl-released", 0), ("prl-released", 1)]


def main():
    if os.path.exists(os.path.join(OUT, "progress.jsonl")):
        raise SystemExit(f"refusing to overwrite {OUT}")
    os.makedirs(OUT, exist_ok=True)
    for arm, seed in RUNS:
        name = f"{arm}-s{seed}"
        cmd = [sys.executable, os.path.join(HERE, "train_eval.py"), "--arm", arm, "--seed", str(seed),
               "--n-train", "4000", "--epochs", "1", "--eval-set", "dev", "--n-eval", "1000",
               "--out", os.path.join(OUT, f"{name}.json")]
        rec = integrity.run_with_receipt(cmd, os.path.join(OUT, f"{name}.receipt.json.gz"), cwd=PKG, timeout=1800)
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                  {"run": name, "returncode": rec["returncode"], "seconds": rec["seconds"],
                                   "stdout_tail": rec["stdout"][-600:], "stderr_tail": rec["stderr"][-600:]})
        print(name, rec["returncode"], rec["seconds"], rec["stdout"][-400:], flush=True)
        if rec["returncode"] != 0:
            raise SystemExit(f"{name} failed; see its receipt")


if __name__ == "__main__":
    main()
