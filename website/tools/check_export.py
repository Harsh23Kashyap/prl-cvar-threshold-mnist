"""Check a case record downloaded from the inspection bench against the site's data.json and the raw results.

Usage: python3 website/tools/check_export.py <exported.json>   (run from the package root)
Exit 0 and print "PASS export check" when every field ties back; otherwise print each problem and exit 1.
"""
import hashlib
import json
import os
import sys
from datetime import datetime

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUNS = {"erm-s0", "prl-released-s0", "prl-released-s1", "prl-released-s2", "prl-quantile-s0", "prl-quantile-s1", "prl-quantile-s2"}


def load(path):
    with open(path) as f:
        return json.load(f)


def main(path):
    exp = load(path)
    site = os.path.join(PKG, "website", "dist", "data.json")
    if not os.path.exists(site):
        site = os.path.join(PKG, "website", "public", "data.json")
    data = load(site)
    problems = []

    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs from data.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if exp.get("data_sha256") != data["data_sha256"] or digest != data["data_sha256"]:
        problems.append("data_sha256 does not match data.json")
    claim_ids = {c["id"] for c in load(os.path.join(PKG, "claims.json"))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    try:
        datetime.fromisoformat(exp["exported_at"].replace("Z", "+00:00"))
    except (KeyError, ValueError, AttributeError):
        problems.append("exported_at is not an ISO time")

    case = exp.get("case", {})
    known = {c["mnist_test_index"]: (g["id"], c) for g in data["groups"] for c in g["cases"]}
    if case.get("mnist_test_index") not in known:
        problems.append("the test image is not one of the bench images")
    else:
        group, ref = known[case["mnist_test_index"]]
        if case.get("group") != group or case.get("cohort_position") != ref["pos"]:
            problems.append("group or cohort position differs from data.json")
        if case.get("runs") != ref["runs"]:
            problems.append("per-model records differ from data.json")
        for run, rec in (case.get("runs") or {}).items():
            raw = load(os.path.join(PKG, "results", "extension", f"{run}.json"))
            pos = ref["pos"]
            if raw["eval_indices"][pos] != case["mnist_test_index"] or raw["metrics"]["correct_counts"][pos] != rec["correct_of_100"]:
                problems.append(f"{run}: count does not match results/extension/{run}.json")
            if (rec["correct_of_100"] >= exp.get("pass_at", -1)) != rec["counted"]:
                problems.append(f"{run}: counted flag does not follow the {exp.get('pass_at')} of 100 rule")

    shown = exp.get("comparison", {}).get("shown", [])
    seed = exp.get("comparison", {}).get("seed")
    if len(shown) != 2 or not set(shown) <= RUNS:
        problems.append("comparison does not name two known models")
    elif seed not in (0, 1, 2) or any(not r.endswith(f"-s{seed}") for r in shown):
        problems.append("comparison seed does not match the models shown")
    if exp.get("pass_at") != data["pass_at"]:
        problems.append("pass_at differs from data.json")

    for p in problems:
        print("FAIL", p)
    print("FAIL export check" if problems else "PASS export check")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
