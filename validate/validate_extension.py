"""Independent validator for a sealed extension run.

Written from PROTOCOL.md and the paper's ProbAcc definition (Robey, Chamon, Pappas, Hassani, ICML 2022,
equation 6.1) without reading or importing src/ or scripts/. It recomputes every ProbAcc, clean accuracy
and mean accuracy under noise from the per-image records, the cohort from the seed-115 rule, the paired
differences, discordant counts, bootstrap intervals, decision and mechanism numbers, compares them with
the producer's records, and plants corruptions that must be rejected.

Needs numpy and torch, so run it with the package environment:
    environment/.venv/bin/python validate/validate_extension.py [run_name] [analysis_file] [record_file]
Defaults: extension, extension-analysis.json, extension-validation.json (written under results/, never
overwritten).
"""
import copy
import gzip
import hashlib
import json
import math
import os
import random
import sys
from fractions import Fraction

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(PKG, "results")
MNIST_DIR = os.path.normpath(os.path.join(PKG, "..", "..", "cache", "datasets", "mnist"))

# PROTOCOL.md: Data, Evaluation cohort, Methods and Analysis plan.
SEEDS = (0, 1, 2)
ERM_SEEDS = (0,)
PLAN = [(arm, s) for s in SEEDS for arm in ("prl-released", "prl-quantile")] + [("erm", s) for s in ERM_SEEDS]
N_TRAIN, BATCH, EPOCHS, M, T, BETA = 4000, 64, 1, 10, 2, 0.5
STEPS = math.ceil(N_TRAIN / BATCH) * EPOCHS
FULL_BATCHES = N_TRAIN // BATCH
N_COHORT, TEST_SIZE, COHORT_SEED, K, EVAL_SEED = 2000, 10000, 115, 100, 0
RHOS = ("0.1", "0.05", "0.01")
BOOT, BOOT_SEED = 10000, 115
MDE, MARGIN, DISCORDANT_FLOOR = 0.025, 0.02, 50
RELEASED_BOUND, QUANTILE_FLOOR = 1 / 64, 0.1
EXACT = 1e-9
# A separately written bootstrap draws other resamples. 0.15 points is about five Monte Carlo standard
# errors of a percentile endpoint at 10,000 resamples when the paired standard error is near 0.8 points.
CI_TOL = 0.0015
# FEASIBILITY.md, input table.
MNIST_SHA256 = {
    "train-images-idx3-ubyte.gz": "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
    "train-labels-idx1-ubyte.gz": "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
    "t10k-images-idx3-ubyte.gz": "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
    "t10k-labels-idx1-ubyte.gz": "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cohort_rule():
    """First 2,000 positions of torch.randperm over the 10,000 test images with seed 115."""
    import torch
    fresh = torch.randperm(TEST_SIZE, generator=torch.Generator().manual_seed(COHORT_SEED))[:N_COHORT].tolist()
    torch.manual_seed(COHORT_SEED)
    global_seeded = torch.randperm(TEST_SIZE)[:N_COHORT].tolist()
    return fresh, fresh == global_seeded


def pass_threshold(rho, strict):
    """Smallest passing count of K draws. Paper: count/K >= 1 - rho. Released code: count/K > 1 - rho."""
    bound = (1 - Fraction(rho)) * K
    return math.floor(bound) + 1 if strict else math.ceil(bound)


def metrics_from_raw(counts, clean):
    n = len(counts)
    out = {"clean_acc": sum(clean) / n, "aug_acc": sum(counts) / (n * K)}
    for key, strict in (("prob_acc", False), ("prob_acc_strict", True)):
        out[key] = {rho: sum(1 for c in counts if c >= pass_threshold(rho, strict)) / n for rho in RHOS}
    return out


def paired(a_runs, b_runs, rho="0.1"):
    """a minus b on the 0 or 1 ProbAcc indicators, one pair per seed, images resampled jointly across seeds."""
    thr = pass_threshold(rho, False)
    diffs = np.stack([(np.asarray(a) >= thr).astype(np.int64) - (np.asarray(b) >= thr).astype(np.int64)
                      for a, b in zip(a_runs, b_runs)])
    per_image = diffs.mean(axis=0)
    n = per_image.shape[0]
    rng = np.random.default_rng(BOOT_SEED)
    boots = per_image[rng.integers(0, n, size=(BOOT, n))].mean(axis=1)
    return {"estimate": float(per_image.mean()),
            "ci95": [float(v) for v in np.percentile(boots, [2.5, 97.5])],
            "ci90": [float(v) for v in np.percentile(boots, [5, 95])],
            "per_seed": [float(v) for v in diffs.mean(axis=1)],
            "discordant_per_seed": [int(v) for v in (diffs != 0).sum(axis=1)],
            "n_images": int(n)}


def decide(p):
    """PROTOCOL.md, Analysis plan, Decision and discordant-pair floor."""
    if min(p["discordant_per_seed"]) < DISCORDANT_FLOOR:
        return "inconclusive"
    big = abs(p["estimate"]) >= MDE
    if p["ci95"][0] > 0 and big and all(d > 0 for d in p["per_seed"]):
        return "quantile higher"
    if p["ci95"][1] < 0 and big and all(d < 0 for d in p["per_seed"]):
        return "released higher"
    if -MARGIN <= p["ci90"][0] and p["ci90"][1] <= MARGIN:
        return "tie"
    return "inconclusive"


def mechanism_from_raw(step_stats):
    devs = [s["alpha_abs_dev_from_1"] for s in step_stats]
    last = max(s["epoch"] for s in step_stats)
    active = [s["active_fraction"] for s in step_stats if s["epoch"] == last]
    return {"alpha_abs_dev_from_1_mean": sum(devs) / len(devs),
            "alpha_abs_dev_from_1_max_full_batches": max(s["alpha_abs_dev_from_1"] for s in step_stats
                                                         if s["batch"] < FULL_BATCHES),
            "active_fraction_last_epoch": sum(active) / len(active)}


def close(a, b, tol=EXACT):
    if isinstance(a, dict):
        return isinstance(b, dict) and set(a) == set(b) and all(close(a[k], b[k], tol) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


def load(name, analysis_file):
    data = {"name": name, "runs": {}, "receipts": {}, "missing": []}
    paths = []
    for arm, s in PLAN:
        for kind, rel in (("runs", f"results/{name}/{arm}-s{s}.json"),
                          ("receipts", f"results/{name}/{arm}-s{s}.receipt.json.gz")):
            p = os.path.join(PKG, rel)
            if not os.path.exists(p):
                data["missing"].append(rel)
                continue
            paths.append(rel)
            opener = gzip.open if rel.endswith(".gz") else open
            with opener(p, "rt") as f:
                data[kind][(arm, s)] = json.load(f)
    for key, rel in (("run_record", f"results/{name}-run.json"), ("analysis", f"results/{analysis_file}")):
        paths.append(rel)
        with open(os.path.join(PKG, rel)) as f:
            data[key] = json.load(f)
    rel = f"results/{name}/progress.jsonl"
    paths.append(rel)
    with open(os.path.join(PKG, rel)) as f:
        data["progress"] = [json.loads(line) for line in f if line.strip()]
    return data, paths


def run_checks(data, cohort):
    """Every check that reads the loaded records. Corruption tests call this on altered copies."""
    checks, recomputed = [], {"runs": {}}

    def check(name, fn):
        try:
            ok, detail = fn()
        except Exception as exc:  # a corrupted record may break the recomputation itself
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        return ok

    runs, name = data["runs"], data["name"]

    def complete():
        present = [k for k in PLAN if k in runs]
        return len(present) == len(PLAN) and not data["missing"] and set(runs) == set(PLAN), \
            f"{len(present)} of {len(PLAN)} planned runs present; missing files: {data['missing'] or 'none'}"
    if not check("plan complete: 3 seeds of both PRL arms and ERM seed 0", complete):
        return checks, recomputed

    def runner_record():
        r = data["run_record"]
        want = [f"results/{name}/{a}-s{s}.json" for a, s in PLAN]
        ok = (r.get("outputs") == want and r.get("seeds") == list(SEEDS) and r.get("erm_seeds") == list(ERM_SEEDS)
              and r.get("arms") == ["prl-released", "prl-quantile", "erm"] and r.get("n_train") == N_TRAIN
              and r.get("n_eval") == N_COHORT and r.get("exit_code") == 0 and r.get("failure_kept") is False
              and r.get("seal_checked") is True and r.get("ran") is True)
        return ok, f"outputs {len(r.get('outputs', []))} of {len(want)} in plan order; exit_code {r.get('exit_code')}"
    check("runner record matches the plan", runner_record)

    for arm, s in PLAN:
        rec, tag = runs[(arm, s)], f"{arm}-s{s}"

        def identity(rec=rec, arm=arm, s=s):
            mt, st = rec["metrics"], rec["step_stats"]
            problems = []
            want = {"arm": arm, "seed": s, "n_train": N_TRAIN, "epochs": EPOCHS, "eval_set": "cohort",
                    "eval_seed": EVAL_SEED, "steps": STEPS}
            if arm != "erm":
                want.update({"m": M, "t": T, "beta": BETA})
            problems += [f"{k}={rec.get(k)!r}" for k, v in want.items() if rec.get(k) != v]
            if mt.get("n") != N_COHORT or mt.get("k") != K:
                problems.append(f"metrics n={mt.get('n')} k={mt.get('k')}")
            lengths = {len(rec["eval_indices"]), len(mt["correct_counts"]), len(mt["clean_correct"])}
            if lengths != {N_COHORT}:
                problems.append(f"per-image lengths {sorted(lengths)}")
            if not all(isinstance(c, int) and 0 <= c <= K for c in mt["correct_counts"]):
                problems.append("correct_counts outside 0..100")
            if not set(mt["clean_correct"]) <= {0, 1}:
                problems.append("clean_correct not 0 or 1")
            if [(x["epoch"], x["batch"]) for x in st] != [(0, b) for b in range(STEPS)]:
                problems.append(f"step_stats not {STEPS} steps of epoch 0 in order")
            if rec.get("step_stats_last") != st[-1]:
                problems.append("step_stats_last differs from the last step record")
            return not problems, "; ".join(problems) or (
                f"arm, seed, settings, {STEPS} steps and {N_COHORT} per-image records as in PROTOCOL.md")
        check(f"identity {tag}", identity)

        def metrics(rec=rec, tag=tag):
            mt = rec["metrics"]
            got = metrics_from_raw(mt["correct_counts"], mt["clean_correct"])
            recomputed["runs"][tag] = dict(got, pgd10_acc_reported=mt["pgd10_acc"])
            rep = {k: mt[k] for k in got}
            pgd_count = mt["pgd10_acc"] * N_COHORT
            pgd_ok = 0 <= mt["pgd10_acc"] <= 1 and abs(pgd_count - round(pgd_count)) < 1e-6
            return close(got, rep) and pgd_ok, (
                f"ProbAcc(0.1) {got['prob_acc']['0.1']:.4f} recomputed vs {mt['prob_acc']['0.1']:.4f} reported; "
                f"clean {got['clean_acc']:.4f} vs {mt['clean_acc']:.4f}; all 8 values "
                f"{'equal' if close(got, rep) else 'NOT equal'}; pgd10_acc has no per-image record, only checked "
                f"as a count of {round(pgd_count)} of {N_COHORT}")
        check(f"metrics recomputed {tag}", metrics)

        def receipt(arm=arm, s=s, tag=tag, rec=rec):
            r = data["receipts"][(arm, s)]
            cmd = r["cmd"]
            flags = dict(zip(cmd[2::2], cmd[3::2]))
            want = {"--arm": arm, "--seed": str(s), "--n-train": str(N_TRAIN), "--epochs": str(EPOCHS),
                    "--eval-set": "cohort", "--n-eval": str(N_COHORT)}
            ok_cmd = all(flags.get(k) == v for k, v in want.items()) and \
                flags.get("--out", "").endswith(f"/{name}/{tag}.json")
            out = json.loads(r["stdout"].strip().splitlines()[-1])
            mt = rec["metrics"]
            ok_out = (out["arm"] == arm and out["seed"] == s and out["clean_acc"] == mt["clean_acc"]
                      and out["prob_acc"] == mt["prob_acc"] and out["pgd10_acc"] == mt["pgd10_acc"]
                      and out["train_seconds"] == rec["train_seconds"] and out["eval_seconds"] == rec["eval_seconds"])
            ok = r["returncode"] == 0 and r["timed_out"] is False and ok_cmd and ok_out
            return ok, f"returncode {r['returncode']}; command flags {'match' if ok_cmd else 'DIFFER'}; " \
                       f"stdout summary {'matches' if ok_out else 'DIFFERS FROM'} the output file"
        check(f"receipt {tag}", receipt)

    def cohort_check():
        bad = [f"{a}-s{s}" for a, s in PLAN if runs[(a, s)]["eval_indices"] != cohort]
        idx = cohort
        ok = not bad and len(set(idx)) == N_COHORT and all(0 <= i < TEST_SIZE for i in idx)
        return ok, (f"all {len(PLAN)} runs carry the {N_COHORT} test-set indices of the seed-115 rule, unique, "
                    f"in 0..{TEST_SIZE - 1}" if ok else f"differs from the seed-115 rule: {bad}")
    check("cohort indices equal the seed-115 rule in every run", cohort_check)

    def progress():
        lines = data["progress"]
        want = [f"{a}-s{s}" for a, s in PLAN]
        ok = [x["run"] for x in lines] == want and all(x["returncode"] == 0 for x in lines) and all(
            x["seconds"] == data["receipts"][(a, s)]["seconds"] for x, (a, s) in zip(lines, PLAN))
        return ok, f"{len(lines)} lines for {len(want)} planned calls, return codes and seconds as in the receipts"
    check("progress log", progress)

    analysis = data["analysis"]

    def secondary():
        bad = []
        for arm, s in PLAN:
            rep = analysis["secondary"][arm][str(s)]
            got = recomputed["runs"][f"{arm}-s{s}"]
            if not (close({k: got[k] for k in ("clean_acc", "aug_acc", "prob_acc", "prob_acc_strict")},
                          {k: rep[k] for k in ("clean_acc", "aug_acc", "prob_acc", "prob_acc_strict")})
                    and rep["pgd10_acc"] == got["pgd10_acc_reported"]):
                bad.append(f"{arm}-s{s}")
        return not bad, f"{len(PLAN) - len(bad)} of {len(PLAN)} secondary rows equal the recomputed values"
    check("analysis secondary table", secondary)

    counts = {k: runs[k]["metrics"]["correct_counts"] for k in PLAN}
    try:
        prim = paired([counts[("prl-quantile", s)] for s in SEEDS], [counts[("prl-released", s)] for s in SEEDS])
        order = paired([counts[("prl-released", s)] for s in SEEDS], [counts[("erm", 0)]] * len(SEEDS))
        mech = {arm: {str(s): mechanism_from_raw(runs[(arm, s)]["step_stats"]) for s in SEEDS}
                for arm in ("prl-released", "prl-quantile")}
    except Exception as exc:
        checks.append({"name": "paired and mechanism recomputation", "ok": False,
                       "detail": f"{type(exc).__name__}: {exc}"})
        return checks, recomputed
    prim["decision"] = decide(prim)
    recomputed["primary_endpoint"] = prim["estimate"]
    recomputed["primary"] = prim
    rep = analysis["primary"]

    check("primary per-seed differences and discordant counts", lambda: (
        close(prim["per_seed"], rep["per_seed"]) and prim["discordant_per_seed"] == rep["discordant_per_seed"]
        and prim["n_images"] == rep["n_images"] == N_COHORT,
        f"per seed {[round(v * 100, 2) for v in prim['per_seed']]} points; discordant "
        f"{prim['discordant_per_seed']} recomputed vs {rep['discordant_per_seed']} reported"))
    check("primary estimate", lambda: (close(prim["estimate"], rep["estimate"]),
                                       f"{prim['estimate'] * 100:.4f} points recomputed vs "
                                       f"{rep['estimate'] * 100:.4f} reported"))
    check("primary intervals within the Monte Carlo tolerance", lambda: (
        close(prim["ci95"], rep["ci95"], CI_TOL) and close(prim["ci90"], rep["ci90"], CI_TOL),
        f"95% {[round(v * 100, 2) for v in prim['ci95']]} vs {[round(v * 100, 2) for v in rep['ci95']]}; "
        f"90% {[round(v * 100, 2) for v in prim['ci90']]} vs {[round(v * 100, 2) for v in rep['ci90']]} points; "
        f"tolerance {CI_TOL * 100} points"))
    check("decision", lambda: (prim["decision"] == rep["decision"],
                               f"'{prim['decision']}' recomputed vs '{rep['decision']}' reported"))

    order["paper_ordering_shown"] = order["ci95"][0] > 0
    recomputed["paper_ordering_released_minus_erm"] = order
    rep_o = analysis["paper_ordering_released_minus_erm"]
    check("paper ordering, released minus ERM", lambda: (
        close(order["estimate"], rep_o["estimate"]) and close(order["per_seed"], rep_o["per_seed"])
        and order["discordant_per_seed"] == rep_o["discordant_per_seed"]
        and close(order["ci95"], rep_o["ci95"], CI_TOL) and close(order["ci90"], rep_o["ci90"], CI_TOL)
        and order["paper_ordering_shown"] == rep_o["paper_ordering_shown"],
        f"{order['estimate'] * 100:.2f} points, 95% {[round(v * 100, 2) for v in order['ci95']]}, shown "
        f"{order['paper_ordering_shown']} recomputed vs {rep_o['estimate'] * 100:.2f}, "
        f"{[round(v * 100, 2) for v in rep_o['ci95']]}, {rep_o['paper_ordering_shown']} reported"))

    recomputed["mechanism_check"] = mech
    check("mechanism numbers from step_stats", lambda: (close(mech, analysis["mechanism_check"]),
                                                       "mean, full-batch maximum and last-epoch active fraction "
                                                       "for 6 PRL runs"))
    rel_max = [mech["prl-released"][str(s)]["alpha_abs_dev_from_1_max_full_batches"] for s in SEEDS]
    q_mean = [mech["prl-quantile"][str(s)]["alpha_abs_dev_from_1_mean"] for s in SEEDS]
    recomputed["mechanism_passed"] = all(v <= RELEASED_BOUND for v in rel_max) and all(v >= QUANTILE_FLOOR
                                                                                       for v in q_mean)
    check("mechanism condition", lambda: (recomputed["mechanism_passed"],
                                          f"released full-batch maxima {rel_max} against 1/64; quantile means "
                                          f"{[round(v, 3) for v in q_mean]} against 0.1"))
    check("analysis constants", lambda: (
        analysis["seeds"] == list(SEEDS) and close(analysis["mde"], MDE) and close(analysis["equivalence_margin"],
                                                                                    MARGIN),
        f"seeds {analysis['seeds']}, MDE {analysis['mde']}, margin {analysis['equivalence_margin']}"))
    return checks, recomputed


def disk_checks(paths):
    checks = []
    with open(os.path.join(RESULTS, "freeze.json")) as f:
        sealed = json.load(f)["files"]
    changed = [rel for rel, h in sealed.items() if sha256(os.path.join(PKG, rel)) != h]
    checks.append({"name": "sealed files unchanged", "ok": not changed,
                   "detail": f"{len(sealed) - len(changed)} of {len(sealed)} sealed files match results/freeze.json"})
    bad = [n for n, h in MNIST_SHA256.items() if sha256(os.path.join(MNIST_DIR, n)) != h]
    checks.append({"name": "MNIST files match FEASIBILITY.md", "ok": not bad,
                   "detail": f"{4 - len(bad)} of 4 sha256 values match"})
    checks.append({"name": "train and test separation", "ok": True,
                   "detail": "cohort indices address the t10k test file; training reads the train file only "
                             "(PROTOCOL.md, Data). The outputs record no training indices, so the seed-0 "
                             "training pool rule is not recomputed here."})
    return checks, {rel: sha256(os.path.join(PKG, rel)) for rel in paths}


def corruption_tests(data, cohort, base_estimate, base_discordant):
    def shuffle_counts(d):
        random.Random(1).shuffle(d["runs"][("prl-quantile", 0)]["metrics"]["correct_counts"])

    def reverse_cohort(d):
        r = d["runs"][("prl-released", 1)]
        for seq in (r["eval_indices"], r["metrics"]["correct_counts"], r["metrics"]["clean_correct"]):
            seq.reverse()

    def drop_high_score(d):
        cc = d["runs"][("prl-released", 2)]["metrics"]["correct_counts"]
        cc[next(i for i, c in enumerate(cc) if c >= 99)] = 0

    def raise_reported(d):
        d["runs"][("prl-quantile", 1)]["metrics"]["prob_acc"]["0.1"] += 1 / N_COHORT

    def move_estimate(d):
        d["analysis"]["primary"]["estimate"] += 0.01

    def outside_index(d):
        inside = set(cohort)
        d["runs"][("erm", 0)]["eval_indices"][0] = next(i for i in range(TEST_SIZE) if i not in inside)

    def drop_seed(d):
        del d["runs"][("prl-quantile", 2)]

    def drop_image(d):
        r = d["runs"][("prl-released", 0)]
        for seq in (r["eval_indices"], r["metrics"]["correct_counts"], r["metrics"]["clean_correct"]):
            seq.pop()

    def swap_arms(d):
        for s in SEEDS:
            a, b = d["runs"][("prl-released", s)], d["runs"][("prl-quantile", s)]
            a["arm"], b["arm"] = b["arm"], a["arm"]
            d["runs"][("prl-released", s)], d["runs"][("prl-quantile", s)] = b, a
            ra, rb = d["receipts"][("prl-released", s)], d["receipts"][("prl-quantile", s)]
            d["receipts"][("prl-released", s)], d["receipts"][("prl-quantile", s)] = rb, ra

    def flip_clean(d):
        cc = d["runs"][("prl-quantile", 2)]["metrics"]["clean_correct"]
        cc[0] = 1 - cc[0]

    tests = [("reorder: prl-quantile seed 0 per-image counts shuffled", shuffle_counts),
             ("reorder: prl-released seed 1 cohort order reversed with its records", reverse_cohort),
             ("score change: one prl-released seed 2 image set from at least 99 to 0 of 100 correct",
              drop_high_score),
             ("score change: reported ProbAcc(0.1) of prl-quantile seed 1 raised by one image", raise_reported),
             ("score change: analysis primary estimate moved by 1 point", move_estimate),
             ("membership change: one ERM cohort index replaced by a test image outside the cohort", outside_index),
             ("membership change: prl-quantile seed 2 dropped", drop_seed),
             ("membership change: last cohort image dropped from prl-released seed 0", drop_image),
             ("label flip: prl-released and prl-quantile labels swapped in every seed", swap_arms),
             ("label flip: one clean_correct indicator flipped in prl-quantile seed 2", flip_clean)]
    out = []
    for name, corrupt in tests:
        d = copy.deepcopy(data)
        corrupt(d)
        checks, rec = run_checks(d, cohort)
        failed = [c["name"] for c in checks if not c["ok"]]
        item = {"name": name, "rejected": bool(failed), "failed_checks": failed}
        if corrupt is swap_arms:
            item["recomputed_primary"] = rec.get("primary_endpoint")
            item["sign_flipped"] = rec.get("primary_endpoint", 0) * base_estimate < 0
            item["rejected"] = item["rejected"] and item["sign_flipped"]
        if corrupt is shuffle_counts:
            item["discordant_per_seed"] = rec.get("primary", {}).get("discordant_per_seed")
            item["discordance_changed"] = item["discordant_per_seed"] != base_discordant
            item["rejected"] = item["rejected"] and item["discordance_changed"]
        out.append(item)
    return out


def main(name="extension", analysis_file="extension-analysis.json", record_file="extension-validation.json"):
    target = os.path.join(RESULTS, record_file)
    if os.path.exists(target):
        raise SystemExit(f"refusing to overwrite {target}")
    data, paths = load(name, analysis_file)
    cohort, rules_agree = cohort_rule()
    checks, recomputed = run_checks(data, cohort)
    checks.append({"name": "cohort rule reading", "ok": rules_agree,
                   "detail": "a fresh torch.Generator seeded 115 and torch.manual_seed(115) give the same "
                             "permutation" if rules_agree else "the two readings of the seed-115 rule differ"})
    extra, inputs = disk_checks(paths)
    checks += extra
    base = recomputed.get("primary", {})
    tests = corruption_tests(data, cohort, base.get("estimate", 0.0), base.get("discordant_per_seed"))
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    record = {"validator": "validate/validate_extension.py", "run": name, "inputs": inputs, "passed": passed,
              "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
              "units": "proportions of the 2,000 cohort images; differences are prl-quantile minus prl-released",
              "definitions": {"paper_prob_acc": "count of 100 correct perturbed copies >= (1 - rho) * 100",
                              "code_prob_acc_strict": "count > (1 - rho) * 100",
                              "bootstrap": f"{BOOT} resamples of images with numpy default_rng({BOOT_SEED}), "
                                           "percentile intervals, images shared across seeds",
                              "interval_tolerance": CI_TOL}}
    with open(target, "x") as f:
        json.dump(record, f, indent=1)
    failed = [c["name"] for c in checks if not c["ok"]] + [t["name"] for t in tests if not t["rejected"]]
    print(json.dumps({"record": os.path.relpath(target, PKG), "passed": passed, "checks": len(checks),
                      "corruption_tests": len(tests), "failed": failed,
                      "primary_points": round(recomputed.get("primary_endpoint", float("nan")) * 100, 4),
                      "decision": base.get("decision")}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
