"""Train one arm with one seed and evaluate it. Writes one JSON file that must not exist yet."""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

import prl  # noqa: E402

ARMS = ("erm", "prl-released", "prl-quantile")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--arm", choices=ARMS, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--n-train", type=int, required=True)
    p.add_argument("--epochs", type=int, default=1)
    p.add_argument("--eval-set", choices=("dev", "cohort"), required=True)
    p.add_argument("--n-eval", type=int, required=True)
    p.add_argument("--m", type=int, default=10)
    p.add_argument("--t", type=int, default=2)
    p.add_argument("--beta", type=float, default=0.5)
    p.add_argument("--k", type=int, default=100)
    p.add_argument("--eval-seed", type=int, default=0)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    if os.path.exists(a.out):
        raise SystemExit(f"refusing to overwrite {a.out}")

    started = time.time()
    x_train, y_train = prl.load_mnist("train")
    pool, held = prl.split_indices()
    tr = pool[:a.n_train]
    if a.eval_set == "dev":
        ev_x, ev_y, ev_idx = x_train[held[:a.n_eval]], y_train[held[:a.n_eval]], held[:a.n_eval]
    else:
        x_test, y_test = prl.load_mnist("test")
        ev_idx = prl.cohort_indices(a.n_eval)
        ev_x, ev_y = x_test[ev_idx], y_test[ev_idx]

    model, stats = prl.train(a.arm, x_train[tr], y_train[tr], a.seed, a.epochs, beta=a.beta, m=a.m, t=a.t)
    trained = time.time()
    res = prl.evaluate(model, ev_x, ev_y, k=a.k, seed=a.eval_seed)
    res["clean_correct"] = prl.clean_correct(model, ev_x, ev_y).long().tolist()
    record = {
        "arm": a.arm, "seed": a.seed, "n_train": a.n_train, "epochs": a.epochs, "m": a.m, "t": a.t,
        "beta": a.beta, "eval_set": a.eval_set, "eval_indices": ev_idx.tolist(), "eval_seed": a.eval_seed,
        "train_seconds": round(trained - started, 2), "eval_seconds": round(time.time() - trained, 2),
        "steps": len(stats), "step_stats_last": stats[-1], "step_stats": stats,
        "metrics": res,
    }
    with open_new(a.out) as f:
        json.dump(record, f)
    print(json.dumps({k: record[k] for k in ("arm", "seed", "train_seconds", "eval_seconds")}
                     | {"clean_acc": res["clean_acc"], "prob_acc": res["prob_acc"], "pgd10_acc": res.get("pgd10_acc")}))


def open_new(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    return open(path, "x")


if __name__ == "__main__":
    main()
