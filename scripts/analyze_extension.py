"""Primary and secondary analysis of the sealed extension run, as fixed in PROTOCOL.md.

Usage: analyze_extension.py [<run dir under results/> <output file under results/>]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)

RHO = "0.1"
MDE = 0.025
MARGIN = 0.020
DISCORDANT_FLOOR = 50
BOOT = 10000


def per_image_hits(rec, rho=RHO):
    counts = np.asarray(rec["metrics"]["correct_counts"])
    return (counts / rec["metrics"]["k"] >= 1 - float(rho) - 1e-12).astype(float)


def paired(a, b, seeds, rng, b_seed=None):
    """Mean over seeds of the per-seed paired difference a minus b, with a bootstrap over images.

    The same image indices are resampled for every seed, so image-level correlation across seeds is kept.
    b_seed pairs every seed of a with one fixed seed of b (the single ERM reference).
    """
    diffs = np.stack([per_image_hits(a[s]) - per_image_hits(b[s if b_seed is None else b_seed]) for s in seeds])
    est = diffs.mean()
    n = diffs.shape[1]
    boots = np.empty(BOOT)
    for i in range(BOOT):
        idx = rng.integers(0, n, n)
        boots[i] = diffs[:, idx].mean()
    per_seed = diffs.mean(axis=1)
    discordant = [int((d != 0).sum()) for d in diffs]
    return {"estimate": float(est), "ci95": [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))],
            "ci90": [float(np.quantile(boots, 0.05)), float(np.quantile(boots, 0.95))],
            "per_seed": [float(x) for x in per_seed], "discordant_per_seed": discordant, "n_images": int(n)}


def decide(res, mde=MDE, margin=MARGIN, floor=DISCORDANT_FLOOR):
    if min(res["discordant_per_seed"]) < floor:
        return "inconclusive"
    lo, hi = res["ci95"]
    signs = {np.sign(x) for x in res["per_seed"]}
    if (lo > 0 or hi < 0) and abs(res["estimate"]) >= mde and len(signs) == 1 and 0 not in signs:
        return "quantile higher" if res["estimate"] > 0 else "released higher"
    if -margin < res["ci90"][0] and res["ci90"][1] < margin:
        return "tie"
    return "inconclusive"


def main(run_dir=os.path.join(PKG, "results", "extension"), out=os.path.join(PKG, "results", "extension-analysis.json")):
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")
    recs = {}
    for name in sorted(os.listdir(run_dir)):
        if name.endswith(".json") and "-s" in name:
            with open(os.path.join(run_dir, name)) as f:
                r = json.load(f)
            recs.setdefault(r["arm"], {})[r["seed"]] = r
    seeds = sorted(set(recs["prl-released"]) & set(recs["prl-quantile"]))
    erm_seed = min(recs["erm"])
    rng = np.random.default_rng(115)
    primary = paired(recs["prl-quantile"], recs["prl-released"], seeds, rng)
    primary["decision"] = decide(primary)
    ordering = paired(recs["prl-released"], recs["erm"], seeds, rng, b_seed=erm_seed)
    ordering["paper_ordering_shown"] = ordering["ci95"][0] > 0
    secondary = {arm: {str(s): {k: recs[arm][s]["metrics"][k] for k in
                                ("clean_acc", "aug_acc", "prob_acc", "prob_acc_strict", "pgd10_acc")}
                       for s in sorted(recs[arm])} for arm in recs}
    mechanism = {arm: {str(s): {"alpha_abs_dev_from_1_mean": float(np.mean([x.get("alpha_abs_dev_from_1", 0.0)
                                                                            for x in recs[arm][s]["step_stats"]])),
                                "alpha_abs_dev_from_1_max_full_batches": float(max(
                                    x.get("alpha_abs_dev_from_1", 0.0) for x in recs[arm][s]["step_stats"][:-1])),
                                "active_fraction_last_epoch": float(np.mean([x.get("active_fraction", 1.0)
                                                                             for x in recs[arm][s]["step_stats"]
                                                                             if x["epoch"] == recs[arm][s]["epochs"] - 1]))}
                       for s in seeds} for arm in ("prl-released", "prl-quantile")}
    result = {"seeds": seeds, "primary_endpoint": "ProbAcc(0.1) prl-quantile minus prl-released, paper inequality",
              "primary": primary, "paper_ordering_released_minus_erm": ordering, "secondary": secondary,
              "mechanism_check": mechanism, "mde": MDE, "equivalence_margin": MARGIN}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"primary": primary, "ordering_ci95": ordering["ci95"]}))


if __name__ == "__main__":
    if len(sys.argv) == 3:
        sys.exit(main(os.path.join(PKG, "results", sys.argv[1]), os.path.join(PKG, "results", sys.argv[2])))
    sys.exit(main())
