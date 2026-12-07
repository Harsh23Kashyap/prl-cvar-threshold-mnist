import json
import os
import sys

import pytest
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyze_extension  # noqa: E402
import prl  # noqa: E402
import run_extension  # noqa: E402
import train_eval  # noqa: E402


def variational(alpha, losses, beta):
    return alpha + torch.relu(losses - alpha.unsqueeze(1)).mean(1) / beta


def test_quantile_alpha_minimizes_the_cvar_objective():
    torch.manual_seed(0)
    losses = torch.rand(8, 10) * 3
    best = variational(prl.quantile_alpha(losses, 0.5), losses, 0.5)
    for a in torch.linspace(0, 3, 301):
        assert torch.all(best <= variational(torch.full((8,), float(a)), losses, 0.5) + 1e-6)


@pytest.mark.parametrize("beta", [0.5, 0.1])
def test_released_alpha_moves_at_most_step_over_batch(beta):
    torch.manual_seed(1)
    losses = torch.rand(64, 10) * 5
    new = prl.released_alpha_update(torch.ones(64), losses, beta, 1.0, 64)
    assert (new - 1).abs().max().item() <= max(1.0, 1 / beta - 1) / 64 + 1e-9


def test_prob_acc_inequalities():
    counts = torch.tensor([100, 99, 90, 89])
    assert prl.prob_acc(counts, 100, 0.01) == pytest.approx(0.5)
    assert prl.prob_acc(counts, 100, 0.01, strict=True) == pytest.approx(0.25)
    assert prl.prob_acc(counts, 100, 0.1) == pytest.approx(0.75)
    assert prl.prob_acc(counts, 100, 0.1, strict=True) == pytest.approx(0.5)


@pytest.mark.parametrize("rule", ["released", "quantile"])
def test_prl_step_runs_and_reports_threshold(rule):
    torch.manual_seed(2)
    model = prl.MNISTNet()
    opt = prl.make_optimizer(model)
    x, y = torch.rand(8, 1, 28, 28), torch.randint(0, 10, (8,))
    rec = prl.prl_step(model, opt, x, y, 0.5, 4, 2, rule)
    assert torch.isfinite(torch.tensor(rec["loss"]))
    if rule == "released":
        assert rec["alpha_abs_dev_from_1"] <= 1 / 8 + 1e-9


def test_split_is_disjoint_and_fixed():
    pool, held = prl.split_indices()
    assert len(set(pool.tolist()) & set(held.tolist())) == 0
    assert len(pool) == 50000 and len(held) == 10000
    assert torch.equal(prl.cohort_indices(50), prl.cohort_indices(50))


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_extension.preflight(str(tmp_path), str(tmp_path / "results" / "extension"))


def test_runner_refuses_on_changed_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("a")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal check failed"):
        run_extension.preflight(str(tmp_path), str(tmp_path / "results" / "extension"))


def test_runner_refuses_to_overwrite(tmp_path):
    (tmp_path / "results" / "extension").mkdir(parents=True)
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {}}))
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_extension.preflight(str(tmp_path), str(tmp_path / "results" / "extension"))


def test_worker_refuses_to_overwrite(tmp_path):
    out = tmp_path / "x.json"
    out.write_text("{}")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        train_eval.main(["--arm", "erm", "--seed", "0", "--n-train", "10", "--eval-set", "dev", "--n-eval", "10",
                         "--out", str(out)])


def test_decision_rule():
    win = {"estimate": 0.03, "ci95": [0.012, 0.048], "ci90": [0.015, 0.045], "per_seed": [0.03, 0.02, 0.04],
           "discordant_per_seed": [300, 280, 310]}
    assert analyze_extension.decide(win) == "quantile higher"
    assert analyze_extension.decide(dict(win, estimate=-0.03, ci95=[-0.048, -0.012],
                                         per_seed=[-0.03, -0.02, -0.04])) == "released higher"
    assert analyze_extension.decide(dict(win, per_seed=[0.05, -0.001, 0.04])) == "inconclusive"
    assert analyze_extension.decide(dict(win, discordant_per_seed=[40, 300, 300])) == "inconclusive"
    assert analyze_extension.decide(dict(win, estimate=0.02)) == "inconclusive"
    tie = {"estimate": 0.0, "ci95": [-0.017, 0.017], "ci90": [-0.014, 0.014], "per_seed": [0.0, 0.004, -0.004],
           "discordant_per_seed": [300, 280, 310]}
    assert analyze_extension.decide(tie) == "tie"


def test_analysis_runs_end_to_end_on_synthetic_records(tmp_path):
    rng = torch.Generator().manual_seed(3)
    run_dir = tmp_path / "extension"
    run_dir.mkdir()
    steps = [{"epoch": 0, "alpha_abs_dev_from_1": 0.01, "active_fraction": 0.4} for _ in range(5)]
    for arm, seeds in (("prl-released", (0, 1, 2)), ("prl-quantile", (0, 1, 2)), ("erm", (0,))):
        for s in seeds:
            counts = torch.randint(80, 101, (200,), generator=rng).tolist()
            rec = {"arm": arm, "seed": s, "epochs": 1, "step_stats": steps,
                   "metrics": {"k": 100, "correct_counts": counts, "clean_acc": 0.9, "aug_acc": 0.9,
                               "prob_acc": {}, "prob_acc_strict": {}, "pgd10_acc": 0.0}}
            (run_dir / f"{arm}-s{s}.json").write_text(json.dumps(rec))
    out = tmp_path / "analysis.json"
    analyze_extension.main(str(run_dir), str(out))
    res = json.loads(out.read_text())
    assert res["seeds"] == [0, 1, 2]
    assert res["primary"]["decision"] in ("quantile higher", "released higher", "tie", "inconclusive")
    assert res["primary"]["n_images"] == 200
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        analyze_extension.main(str(run_dir), str(out))
