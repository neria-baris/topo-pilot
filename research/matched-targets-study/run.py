"""Train small matched transformers without access to the author packages."""
import argparse
from hashlib import sha256
import json
from math import cos, pi
from pathlib import Path

import numpy as np
from scipy.special import softmax
import torch
from torch import nn
from torch.nn import functional as F

from period import measure

SIDE = 12
LENGTH = 32
N = SIDE ** 2
SYMS = 36
UPDATES = 512
BATCH = 48
SEEDS = (91301, 91302, 91303)
ARMS = (
    ("lo0", 0.00, .015, False), ("lo25", .25, .015, False),
    ("lo50", .50, .015, False), ("lo75", .75, .015, False),
    ("lo100", 1.00, .015, False), ("hi0", 0.00, .030, False),
    ("hi100", 1.00, .030, False), ("square", 0.00, .030, True),
)
X, Y = np.indices((12, 12)).reshape(2, -1)
A, B = np.indices((6, 6)).reshape(2, -1)


def wrap(d):
    return (d + SIDE // 2) % SIDE - SIDE // 2


def dynamics(square=False):
    dx = X[:, None] - X
    if not square:
        dx = wrap(dx)
    T = .2 * (np.abs(dx) + np.abs(Y[:, None] - Y) == 1)
    np.fill_diagonal(T, 1 - T.sum(1))
    E = np.exp(-.5 * (wrap(X[:, None]-2*A-.5)**2 + (Y[:, None]-2*B-.5)**2) / 1.25**2)
    E /= E.sum(1, keepdims=True)
    np.testing.assert_allclose(T.sum(0), 1, atol=1e-15)
    return T, E


def draw(T, E, count, seed, stratified=False):
    gen = np.random.default_rng(seed)
    t, e = T.cumsum(1), E.cumsum(1)
    t[:, -1] = e[:, -1] = 1.0
    if stratified:
        if count % 12:
            raise ValueError("Unbalanced columns")
        x = np.repeat(np.arange(12), count // 12)
    else:
        x = gen.integers(12, size=count)
    z = 12*x + gen.integers(12, size=count)
    h = np.empty((count, LENGTH), dtype=np.uint8)
    for j in reversed(range(LENGTH)):
        h[:, j] = (gen.random(count)[:, None] >= e[z]).sum(1)
        z = (gen.random(count)[:, None] >= t[z]).sum(1)
    return h


def belief(T, E, h):
    """Vectorized exact 144-state Bayesian recursion."""
    b = np.full((len(h), N), 1/N)
    for obs in h.T:
        b = (b @ T) * E.T[obs]
        b /= b.sum(axis=1, keepdims=True)
    return b


def target_kernel(mix):
    z = (1-mix)*np.cos(2*pi*(X[:, None]/12-A/6))
    z += mix*np.cos(2*pi*(2*X[:, None]/12-A/6))
    return z


def gain(p):
    return float(np.mean(np.sum(p * np.log(SYMS*p), axis=1)))


def forecast(contrast, amp):
    return (1 + amp*contrast)/SYMS


def calibrate(contrast, requested):
    left, right = 0., .99
    if gain(forecast(contrast, right)) < requested:
        raise ValueError("Insufficient achievable signal under positivity constraint")
    for _ in range(50):
        mid = (left+right)/2
        if gain(forecast(contrast, mid)) < requested:
            left = mid
        else:
            right = mid
    return (left+right)/2


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(48), nn.LayerNorm(48)
        self.qkv, self.proj = nn.Linear(48, 144), nn.Linear(48, 48)
        self.ff = nn.Sequential(nn.Linear(48, 96), nn.GELU(), nn.Linear(96, 48))

    def forward(self, x):
        b, n, c = x.shape
        q, k, v = (z.reshape(b, n, 4, 12).transpose(1, 2)
                   for z in self.qkv(self.ln1(x)).chunk(3, dim=-1))
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.proj(y.transpose(1, 2).reshape(b, n, c))
        return x + self.ff(self.ln2(x))


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb = nn.Embedding(SYMS, 48)
        self.pos = nn.Parameter(torch.randn(LENGTH, 48) * .1)
        self.blocks = nn.Sequential(Block(), Block())
        self.ln, self.readout = nn.LayerNorm(48), nn.Linear(48, SYMS)

    def forward(self, h):
        state = self.ln(self.blocks(self.emb(h) + self.pos)[:, -1])
        return self.readout(state), state


def cross(p, q):
    return float(-(p*np.log(q)).sum(1).mean())


@torch.inference_mode()
def inference(net, h):
    logits, states = [], []
    for a in torch.from_numpy(h.astype(np.int64)).split(128):
        z, s = net(a)
        logits.append(z.double().numpy())
        states.append(s.double().numpy())
    return softmax(np.vstack(logits), axis=1), np.vstack(states)


def panel(h, exact, last_q, net, initial, arm, seed, rep, amp):
    def profile(x):
        return x.reshape(12, len(h)//12, -1).mean(1)

    p, state = inference(net, h)
    oh = np.eye(SYMS)[h]
    profiles = {k: profile(v) for k, v in {
        "state": state, "model": p, "exact": exact,
        "init": initial, "last": oh[:, -1], "hist": oh.mean(1),
    }.items()}
    g = gain(exact)
    result = {"arm": arm, "seed": seed, "panel": rep, "amp": amp, "available": g,
              "network_fit": 1 - (cross(exact,p) - cross(exact,exact))/g,
              "last_only_fit": 1 - (cross(exact,last_q) - cross(exact,exact))/g}
    result["cloud"] = {k: measure(z) for k, z in profiles.items()}
    return result, profiles


def run(arm, seed, out):
    arm_name, mix, level, square = arm
    stem = f"{seed}-{arm_name}"
    if (out / f"{stem}.json").exists():
        raise FileExistsError(stem)
    print(f"BEGIN {stem}", flush=True)
    T, E = dynamics(square)
    C = T @ target_kernel(mix)
    calibration = draw(T, E, 8192, 990016)
    amp = calibrate(belief(T, E, calibration) @ C, level)
    h = draw(T, E, UPDATES * BATCH, seed+100000)
    q = torch.from_numpy(forecast(belief(T, E, h) @ C, amp).astype(np.float32))
    h = torch.from_numpy(h.astype(np.int64))
    torch.manual_seed(seed)
    net = Net()
    hold = [draw(T, E, 12*96, seed+i, stratified=True) for i in (200000, 300000)]
    init = [inference(net, a)[1] for a in hold]
    optim = torch.optim.AdamW(net.parameters(), lr=.002, weight_decay=.01)
    losses = []
    for step in range(UPDATES):
        optim.param_groups[0]["lr"] = .0002+.0018*.5*(1+cos(pi*step/UPDATES))
        idx = slice(BATCH*step, BATCH*(step+1))
        z, _ = net(h[idx])
        loss = -(q[idx]*F.log_softmax(z, dim=1)).sum(1).mean()
        optim.zero_grad(set_to_none=True)
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.)
        optim.step()
        losses.append(float(loss.detach()))
    last_only = forecast((E.T/E.T.sum(1, keepdims=True)) @ C, amp)
    rows, profiles = [], {}
    for k, a in enumerate(hold):
        r, prof = panel(a, forecast(belief(T,E,a) @ C, amp), last_only[a[:, -1]],
                        net, init[k], arm_name, seed, k, amp)
        rows.append(r)
        profiles.update({f"{k}_{key}": value for key, value in prof.items()})
    profiles["loss"] = np.array(losses)
    np.savez_compressed(out / f"{stem}.npz", **profiles)
    np.savez_compressed(out / f"{stem}-weights.npz",
                        **{k:v.detach().numpy() for k,v in net.state_dict().items()})
    payload = {"model": stem, "result": rows}
    (out / f"{stem}.json").write_text(json.dumps(payload, indent=2, allow_nan=False)+"\n")
    print(f"DONE {stem}", flush=True)


def preflight():
    T, E = dynamics()
    h = draw(T,E,12,7,True)
    b = belief(T,E,h)
    np.testing.assert_allclose(b.sum(1),1,atol=1e-15)
    p, u = inference(Net(), h)
    assert p.shape == (12,36) and u.shape == (12,48)
    z = np.exp(2j*np.pi*np.arange(12)/12)
    pts = np.stack((z.real,z.imag),axis=1)
    assert measure(pts)["w1"]>.5 and measure(pts)["w2"]==0
    z2 = z**2
    pts2 = np.stack((z2.real,z2.imag),axis=1)
    assert measure(pts2)["w2"]>.35 and measure(pts2)["w1"]==0
    assert T[0,132] > .1 and dynamics(True)[0][0,132] == 0
    print("preflight: sampler, tensor shapes, seam, primitive and doubled periods pass")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, choices=SEEDS)
    p.add_argument("--out", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    if args.check:
        preflight()
    else:
        if not args.seed or args.out is None:
            p.error("--seed and --out are required")
        for line in Path(__file__).with_name("LOCK.sha256").read_text().splitlines():
            expected, name = line.split("  ")
            if sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() != expected:
                raise RuntimeError(f"scientific lock mismatch: {name}")
        args.out.mkdir(parents=True, exist_ok=True)
        for arm in ARMS:
            run(arm, args.seed, args.out)


if __name__ == "__main__":
    main()

