"""Compare the clean rerun with the sealed run under PROTOCOL.md, Rerun tolerance.

Match: every per-arm, per-seed clean accuracy and ProbAcc value within 0.5 points, the primary estimate
within 0.5 points, and the same decision. Timings are excluded. Values are recomputed from the raw
per-image records with validate_extension.py; the producer's two analysis files are compared as well.
Writes results/rerun.json once and never overwrites it.

    environment/.venv/bin/python validate/compare_rerun.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import validate_extension as v  # noqa: E402

TOL = 0.005
PKG = v.PKG
LAUNCH = "cd ../../toolkit && "
ENV = ("PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=<pkg>/results/rerun-unused-pycache "
       "XDG_CACHE_HOME=<pkg>/results/rerun-unused-cache PYTHONNOUSERSITE=1 ")


def recompute(name, analysis_file):
    data, _ = v.load(name, analysis_file)
    runs = data["runs"]
    per_run = {f"{a}-s{s}": v.metrics_from_raw(runs[(a, s)]["metrics"]["correct_counts"],
                                               runs[(a, s)]["metrics"]["clean_correct"]) for a, s in v.PLAN}
    counts = {k: runs[k]["metrics"]["correct_counts"] for k in v.PLAN}
    prim = v.paired([counts[("prl-quantile", s)] for s in v.SEEDS], [counts[("prl-released", s)] for s in v.SEEDS])
    prim["decision"] = v.decide(prim)
    return data, per_run, prim


def main(out_file="rerun.json"):
    target = os.path.join(v.RESULTS, out_file)
    if os.path.exists(target):
        raise SystemExit(f"refusing to overwrite {target}")
    a_data, a_runs, a_prim = recompute("extension", "extension-analysis.json")
    b_data, b_runs, b_prim = recompute("rerun", "rerun-analysis.json")
    compared, differences, largest = [], [], 0.0
    for tag in a_runs:
        for path, x, y in [(f"{tag}.clean_acc", a_runs[tag]["clean_acc"], b_runs[tag]["clean_acc"])] + [
                (f"{tag}.{key}.{rho}", a_runs[tag][key][rho], b_runs[tag][key][rho])
                for key in ("prob_acc", "prob_acc_strict") for rho in v.RHOS]:
            compared.append(path)
            largest = max(largest, abs(x - y))
            if abs(x - y) > TOL:
                differences.append({"field": path, "sealed": x, "rerun": y})
    compared += ["primary.estimate", "primary.decision"]
    if abs(a_prim["estimate"] - b_prim["estimate"]) > TOL:
        differences.append({"field": "primary.estimate", "sealed": a_prim["estimate"], "rerun": b_prim["estimate"]})
    if a_prim["decision"] != b_prim["decision"]:
        differences.append({"field": "primary.decision", "sealed": a_prim["decision"], "rerun": b_prim["decision"]})
    a_an, b_an = a_data["analysis"], b_data["analysis"]
    compared.append("producer analysis: primary, paper ordering, secondary and mechanism blocks")
    producer_equal = {k: a_an[k] == b_an[k] for k in ("primary", "paper_ordering_released_minus_erm", "secondary",
                                                       "mechanism_check")}
    if a_an["primary"]["decision"] != b_an["primary"]["decision"] or abs(
            a_an["primary"]["estimate"] - b_an["primary"]["estimate"]) > TOL:
        differences.append({"field": "producer analysis primary", "sealed": a_an["primary"],
                            "rerun": b_an["primary"]})
    identical = {}
    for a, s in v.PLAN:
        x, y = a_data["runs"][(a, s)], b_data["runs"][(a, s)]
        identical[f"{a}-s{s}"] = {
            "images_with_different_correct_counts": sum(
                p != q for p, q in zip(x["metrics"]["correct_counts"], y["metrics"]["correct_counts"])),
            "images_with_different_clean_correct": sum(
                p != q for p, q in zip(x["metrics"]["clean_correct"], y["metrics"]["clean_correct"])),
            "eval_indices_equal": x["eval_indices"] == y["eval_indices"],
            "step_stats_equal": x["step_stats"] == y["step_stats"],
            "pgd10_acc_equal": x["metrics"]["pgd10_acc"] == y["metrics"]["pgd10_acc"]}
    with open(os.path.join(v.RESULTS, "rerun-launch.log")) as f:
        launch = dict(line.split(" ", 1) for line in f.read().split("\n") if line.startswith(("started", "finished")))
    record = {
        "label": "clean rerun",
        "environment": "the locked package environment (environment/.venv from environment/uv.lock, not rebuilt), "
                       "bytecode off (PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONPYCACHEPREFIX at an empty "
                       "unused path so no existing .pyc was read), XDG and torch caches pointed at an empty unused "
                       "path, user site-packages off; same seeds and code as the sealed run",
        "commands": [
            LAUNCH + ENV + "python3 -m prt heavy -- <pkg>/environment/.venv/bin/python -B "
                           "<pkg>/scripts/run_extension.py rerun",
            LAUNCH + ENV + "python3 -m prt heavy -- <pkg>/environment/.venv/bin/python -B "
                           "<pkg>/scripts/analyze_extension.py rerun rerun-analysis.json",
            LAUNCH + "python3 -m prt heavy -- <pkg>/environment/.venv/bin/python -B "
                     "<pkg>/validate/validate_extension.py rerun rerun-analysis.json rerun-validation.json",
            LAUNCH + "python3 -m prt heavy -- <pkg>/environment/.venv/bin/python -B <pkg>/validate/compare_rerun.py"],
        "package_path": "<pkg> is .",
        "started": launch.get("started", "").strip(), "finished": launch.get("finished", "").strip(),
        "sealed_run": "results/extension", "rerun_dir": "results/rerun",
        "compared": compared,
        "excluded_fields": ["train_seconds", "eval_seconds", "receipt and progress seconds"],
        "tolerances": {"clean_acc and every ProbAcc value per arm and seed": "0.5 points (10 of 2,000 images)",
                       "primary.estimate": "0.5 points", "primary.decision": "exact"},
        "matched": not differences,
        "differences": differences,
        "largest_value_difference_points": round(largest * 100, 4),
        "primary": {"sealed": a_prim, "rerun": b_prim},
        "producer_analysis_blocks_equal": producer_equal,
        "identical_beyond_tolerance": identical,
        "rerun_validation": "results/rerun-validation.json",
    }
    with open(target, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"record": os.path.relpath(target, PKG), "matched": record["matched"],
                      "differences": len(differences), "largest_points": record["largest_value_difference_points"],
                      "producer_blocks_equal": producer_equal}))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
