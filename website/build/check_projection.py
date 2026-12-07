"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids or their order differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "display_values", "label")):
            problems.append(f"claim {c['id']} differs from claims.json")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected content")

    analysis = load("results/extension-analysis.json")
    sec, chart = analysis["secondary"], data["chart"]
    for arm, key in (("prl-released", "released"), ("prl-quantile", "quantile")):
        for s in (0, 1, 2):
            if float(chart[key][s]) != round(sec[arm][str(s)]["prob_acc"]["0.1"] * 100, 2):
                problems.append(f"chart {key} seed {s} differs from extension-analysis.json")
    if float(chart["erm_seed0"]) != round(sec["erm"]["0"]["prob_acc"]["0.1"] * 100, 2):
        problems.append("chart erm seed 0 differs from extension-analysis.json")
    for s, d in enumerate(analysis["primary"]["per_seed"]):
        if float(chart["difference"][s]) != round(d * 100, 2):
            problems.append(f"chart difference seed {s} differs from extension-analysis.json")

    raw = {}
    for g in data["groups"]:
        for c in g["cases"]:
            for run, rec in c["runs"].items():
                if run not in raw:
                    raw[run] = load(f"results/extension/{run}.json")
                m = raw[run]["metrics"]
                pos = c["pos"]
                if raw[run]["eval_indices"][pos] != c["mnist_test_index"]:
                    problems.append(f"case {pos}: test index differs in {run}")
                if m["correct_counts"][pos] != rec["correct_of_100"]:
                    problems.append(f"case {pos}: count differs in {run}")
                if bool(m["clean_correct"][pos]) != rec["clean_correct"]:
                    problems.append(f"case {pos}: clean flag differs in {run}")
                if (rec["correct_of_100"] >= data["pass_at"]) != rec["counted"]:
                    problems.append(f"case {pos}: counted flag inconsistent in {run}")
    if len(raw) != 7:
        problems.append(f"expected 7 runs per case, found {len(raw)}")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
