"""Discriminating-power check on the development slice (baseline outputs only, no test images)."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
BASE = os.path.join(PKG, "results", "baseline")
Z95, Z80 = 1.96, 0.8416


def hits(name, rho=0.1):
    with open(os.path.join(BASE, f"{name}.json")) as f:
        r = json.load(f)
    counts = np.asarray(r["metrics"]["correct_counts"])
    return (counts / r["metrics"]["k"] >= 1 - rho - 1e-12).astype(int)


def pair(a, b):
    d = a - b
    n = len(d)
    disc = int((d != 0).sum())
    est = d.mean()
    se = math.sqrt(max(disc / n - est ** 2, 0.0) / n)
    return {"a_minus_b": float(est), "discordant": disc, "n": n, "discordant_rate": disc / n, "se": se}


def main(out=os.path.join(PKG, "results", "power-check.json")):
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")
    erm, r0, r1 = hits("erm-s0"), hits("prl-released-s0"), hits("prl-released-s1")
    ordering = [pair(r0, erm), pair(r1, erm)]
    null = pair(r0, r1)
    p0 = null["discordant_rate"]
    tau2 = max(null["a_minus_b"] ** 2 - p0 / null["n"], 0.0)
    rows = []
    for n in (1000, 1500, 2000, 3000, 5000, 10000):
        for s in (2, 3):
            se = math.sqrt(p0 / n + tau2 / s)
            rows.append({"n_eval": n, "seeds": s, "se": se, "ci95_half_width": Z95 * se, "mde_80": (Z95 + Z80) * se,
                         "ordering_z": min(o["a_minus_b"] for o in ordering) / math.sqrt(
                             max(o["discordant_rate"] for o in ordering) / n)})
    res = {"rho": 0.1, "ordering_prl_minus_erm": ordering, "null_seed_pair": null, "seed_variance_component": tau2,
           "note": "se assumes per-image discordance like the two released-rule seeds and no gain from averaging "
                   "the image term over seeds", "table": rows}
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    sys.exit(main())
