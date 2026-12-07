"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUNS = ["erm-s0", "prl-released-s0", "prl-released-s1", "prl-released-s2", "prl-quantile-s0", "prl-quantile-s1", "prl-quantile-s2"]
PASS_AT = 90  # ProbAcc(0.1): at least 90 of 100 perturbed copies correct (paper inequality)
PER_GROUP = 2
# Groups use seed 0, the only seed with all three arms; an image is listed once, in the first group whose rule it meets.
GROUPS = [
    ("released-not-erm", "Released rule counts it, ERM does not", lambda p: p["prl-released-s0"] and not p["erm-s0"]),
    ("released-not-quantile", "Released rule counts it, exact quantile does not", lambda p: p["prl-released-s0"] and not p["prl-quantile-s0"]),
    ("quantile-not-released", "Exact quantile counts it, released rule does not", lambda p: p["prl-quantile-s0"] and not p["prl-released-s0"]),
    ("all-counted", "All three count it", lambda p: p["erm-s0"] and p["prl-released-s0"] and p["prl-quantile-s0"]),
    ("none-counted", "None of the three count it", lambda p: not (p["erm-s0"] or p["prl-released-s0"] or p["prl-quantile-s0"])),
]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def pct(x):
    return f"{x * 100:.2f}"


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    by_id = {c["id"]: c for c in claims}

    analysis = load("results/extension-analysis.json")
    sec = analysis["secondary"]
    chart = {"seeds": [0, 1, 2], "released": [], "quantile": [], "erm_seed0": pct(sec["erm"]["0"]["prob_acc"]["0.1"])}
    for arm, key in (("prl-released", "released"), ("prl-quantile", "quantile")):
        vals = [sec[arm][str(s)]["prob_acc"]["0.1"] for s in (0, 1, 2)]
        chart[key] = [pct(v) for v in vals]
        chart[key + "_mean"] = pct(sum(vals) / 3)
    for v in chart["released"] + chart["quantile"] + [chart["released_mean"], chart["quantile_mean"], chart["erm_seed0"]]:
        assert v in by_id["C3"]["display_values"], f"chart value {v} is not in claim C3"
    chart["difference"] = [pct(d) for d in analysis["primary"]["per_seed"]]
    for v in chart["difference"]:
        assert v in by_id["C2"]["display_values"], f"per-seed difference {v} is not in claim C2"

    runs = {r: load(f"results/extension/{r}.json") for r in RUNS}
    cohort = runs["erm-s0"]["eval_indices"]
    assert all(runs[r]["eval_indices"] == cohort for r in RUNS), "runs used different cohorts"
    assert len(cohort) == 2000

    def case(pos):
        out = {"pos": pos, "mnist_test_index": cohort[pos], "runs": {}}
        for r in RUNS:
            m = runs[r]["metrics"]
            n = m["correct_counts"][pos]
            out["runs"][r] = {"correct_of_100": n, "counted": n >= PASS_AT, "clean_correct": bool(m["clean_correct"][pos]),
                              "source": f"results/extension/{r}.json#/metrics/correct_counts/{pos}"}
        return out

    picked, groups = set(), []
    for gid, label, rule in GROUPS:
        members = []
        for pos in range(len(cohort)):
            if pos in picked:
                continue
            passed = {r: runs[r]["metrics"]["correct_counts"][pos] >= PASS_AT for r in RUNS}
            if rule(passed):
                members.append(pos)
                picked.add(pos)
            if len(members) == PER_GROUP:
                break
        groups.append({"id": gid, "label": label, "cases": [case(p) for p in members]})

    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claims],
            "chart": chart, "pass_at": PASS_AT, "groups": groups,
            "example": groups[0]["cases"][0]["mnist_test_index"]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "with", sum(len(g["cases"]) for g in groups), "cases")


if __name__ == "__main__":
    main()
