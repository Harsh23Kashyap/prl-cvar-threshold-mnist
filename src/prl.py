"""Reduced-scale ERM and PRL (CVaR_SGD) on MNIST.

MNISTNet, the uniform perturbation sampler and the released threshold rule follow
advbench at bd2071d3ddf36775100819a99137a042da9e7d8e (MIT, Copyright (c) 2021 Alex Robey).
"""
import gzip
import hashlib
import os

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
MNIST_DIR = os.environ.get("PRL_MNIST_DIR", os.path.join(HERE, "..", "..", "..", "cache", "datasets", "mnist"))

# sha256 of the four files whose md5 matched the list in torchvision 0.29.2 on 2026-12-02
SHA256 = {
    "train-images-idx3-ubyte.gz": "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
    "train-labels-idx1-ubyte.gz": "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
    "t10k-images-idx3-ubyte.gz": "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
    "t10k-labels-idx1-ubyte.gz": "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
}

EPS = 0.3
SPLIT_SEED = 0
HELD_OUT = 10000


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def _read_idx(path):
    with gzip.open(path, "rb") as f:
        data = f.read()
    ndim = data[3]
    shape = [int.from_bytes(data[4 + 4 * i:8 + 4 * i], "big") for i in range(ndim)]
    return np.frombuffer(data, dtype=np.uint8, offset=4 + 4 * ndim).reshape(shape)


def load_mnist(split, root=MNIST_DIR):
    prefix = "train" if split == "train" else "t10k"
    arrays = []
    for kind in ("images-idx3", "labels-idx1"):
        name = f"{prefix}-{kind}-ubyte.gz"
        path = os.path.join(root, name)
        if _sha256(path) != SHA256[name]:
            raise ValueError(f"checksum mismatch: {path}")
        arrays.append(_read_idx(path))
    x = torch.from_numpy(arrays[0].copy()).float().div_(255.0).unsqueeze(1)
    y = torch.from_numpy(arrays[1].astype(np.int64))
    return x, y


def split_indices():
    """Fixed split of the 60,000 training images: a training pool and a held-out development block."""
    perm = torch.randperm(60000, generator=torch.Generator().manual_seed(SPLIT_SEED))
    return perm[:60000 - HELD_OUT], perm[60000 - HELD_OUT:]


def cohort_indices(n, seed=115):
    """First n test images under a fixed permutation of the 10,000-image MNIST test set."""
    perm = torch.randperm(10000, generator=torch.Generator().manual_seed(seed))
    return perm[:n]


class MNISTNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 32, 3, 1)
        self.conv2 = nn.Conv2d(32, 64, 3, 1)
        self.dropout1 = nn.Dropout(0.25)
        self.dropout2 = nn.Dropout(0.5)
        self.fc1 = nn.Linear(9216, 128)
        self.fc2 = nn.Linear(128, 10)

    def forward(self, x):
        x = F.relu(self.conv1(x))
        x = F.relu(self.conv2(x))
        x = F.max_pool2d(x, 2)
        x = self.dropout1(x)
        x = torch.flatten(x, 1)
        x = F.relu(self.fc1(x))
        x = self.dropout2(x)
        return F.log_softmax(self.fc2(x), dim=1)


def make_optimizer(model):
    return torch.optim.SGD(model.parameters(), lr=0.01, momentum=0.9, weight_decay=3.5e-3)


def perturb(x, eps=EPS):
    return (x + 2 * eps * torch.rand_like(x) - eps).clamp(0.0, 1.0)


def erm_step(model, opt, x, y):
    opt.zero_grad()
    loss = F.cross_entropy(model(x), y)
    loss.backward()
    opt.step()
    return {"loss": loss.item()}


def released_alpha_update(alpha, losses, beta, step_size, batch_size):
    """Threshold update of advbench CVaR_SGD: the gradient is divided by the batch size."""
    indicator_avg = (losses > alpha.unsqueeze(1)).float().mean(dim=1)
    return alpha - step_size * (1 - indicator_avg / beta) / batch_size


def quantile_alpha(losses, beta):
    """Exact minimizer of alpha + mean((loss - alpha)_+) / beta over alpha: the (1 - beta) quantile per point."""
    return torch.quantile(losses, 1.0 - beta, dim=1)


def prl_step(model, opt, x, y, beta, m, t, rule, step_size=1.0):
    """One PRL update. rule 'released' follows advbench; rule 'quantile' sets alpha in closed form."""
    opt.zero_grad()
    b = x.size(0)
    alpha = torch.ones(b)
    if rule == "released":
        with torch.no_grad():
            for _ in range(t - 1):
                losses = torch.stack([F.cross_entropy(model(perturb(x)), y, reduction="none") for _ in range(m)], 1)
                alpha = released_alpha_update(alpha, losses, beta, step_size, b)
    losses = torch.stack([F.cross_entropy(model(perturb(x)), y, reduction="none") for _ in range(m)], 1)
    if rule == "quantile":
        alpha = quantile_alpha(losses.detach(), beta)
    elif rule != "released":
        raise ValueError(rule)
    cvar = (alpha + F.relu(losses - alpha.unsqueeze(1)).sum(1) / (m * beta)).mean()
    cvar.backward()
    opt.step()
    active = (losses.detach() > alpha.unsqueeze(1)).float().mean().item()
    return {"loss": cvar.item(), "alpha_mean": alpha.mean().item(),
            "alpha_abs_dev_from_1": (alpha - 1).abs().mean().item(), "active_fraction": active}


def train(arm, x, y, seed, epochs, batch_size=64, beta=0.5, m=10, t=2, log=None):
    torch.manual_seed(seed)
    model = MNISTNet()
    opt = make_optimizer(model)
    gen = torch.Generator().manual_seed(seed)
    stats = []
    for epoch in range(epochs):
        model.train()
        order = torch.randperm(x.size(0), generator=gen)
        for i in range(0, x.size(0), batch_size):
            idx = order[i:i + batch_size]
            if arm == "erm":
                rec = erm_step(model, opt, x[idx], y[idx])
            else:
                rec = prl_step(model, opt, x[idx], y[idx], beta, m, t, rule=arm.split("-", 1)[1])
            rec.update(epoch=epoch, batch=i // batch_size)
            stats.append(rec)
            if log is not None:
                log(rec)
    return model, stats


def prob_acc(correct_counts, k, rho, strict=False):
    """Fraction of points whose share of correct perturbed predictions is >= 1 - rho (paper) or > 1 - rho (code)."""
    share = correct_counts.double() / k
    hit = share > 1 - rho + 1e-12 if strict else share >= 1 - rho - 1e-12
    return hit.double().mean().item()


@torch.no_grad()
def correct_under_noise(model, x, y, k=100, seed=0, chunk=500):
    model.eval()
    torch.manual_seed(seed)
    counts = torch.zeros(x.size(0), dtype=torch.long)
    for i in range(0, x.size(0), chunk):
        xs, ys = x[i:i + chunk], y[i:i + chunk]
        for _ in range(k):
            counts[i:i + chunk] += (model(perturb(xs)).argmax(1) == ys).long()
    return counts


@torch.no_grad()
def clean_correct(model, x, y, chunk=1000):
    model.eval()
    return torch.cat([(model(x[i:i + chunk]).argmax(1) == y[i:i + chunk]) for i in range(0, x.size(0), chunk)])


def pgd_correct(model, x, y, steps=10, step_size=0.1, eps=EPS, chunk=500):
    model.eval()
    out = []
    for i in range(0, x.size(0), chunk):
        xs, ys = x[i:i + chunk], y[i:i + chunk]
        adv = perturb(xs, eps).detach()
        for _ in range(steps):
            adv.requires_grad_(True)
            grad, = torch.autograd.grad(F.cross_entropy(model(adv), ys), adv)
            adv = torch.min(torch.max(adv.detach() + step_size * grad.sign(), xs - eps), xs + eps).clamp(0, 1)
        with torch.no_grad():
            out.append(model(adv).argmax(1) == ys)
    return torch.cat(out)


def evaluate(model, x, y, k=100, seed=0, rhos=(0.1, 0.05, 0.01), pgd=True):
    counts = correct_under_noise(model, x, y, k=k, seed=seed)
    res = {"n": int(x.size(0)), "k": k, "clean_acc": clean_correct(model, x, y).double().mean().item(),
           "aug_acc": (counts.double() / k).mean().item(),
           "prob_acc": {str(r): prob_acc(counts, k, r) for r in rhos},
           "prob_acc_strict": {str(r): prob_acc(counts, k, r, strict=True) for r in rhos},
           "correct_counts": counts.tolist()}
    if pgd:
        res["pgd10_acc"] = pgd_correct(model, x, y).double().mean().item()
    return res
