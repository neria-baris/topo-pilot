"""Numerical checks of the mathematical statements of the paper (sections on circular moments
and Appendix E), with NumPy only. Usage: python -I -B internal/theory_checks.py
"""
import sys

import numpy as np

ok = True


def need(cond, msg):
    global ok
    print(("ok   " if cond else "FAIL ") + msg)
    ok = ok and bool(cond)


n = 12
theta = 2 * np.pi * np.arange(n) / n


def moment(beta, k=1):
    return np.sum(beta * np.exp(1j * k * theta))


def entropy(p):
    p = p[p > 0]
    return float(-(p * np.log(p)).sum())


# --- E1: the first moment bounds the entropy from above only
two = np.zeros(n); two[[2, 10]] = 0.5                  # mass 1/2 on cells -2 and +2
mix = np.full(n, 0.5 / n); mix[0] += 0.5               # point mass at 0 mixed with uniform
need(abs(moment(two) - 0.5) < 1e-12 and abs(moment(mix) - 0.5) < 1e-12, "both examples have M1 = 0.5")
need(abs(entropy(two) - np.log(2)) < 1e-12 and abs(entropy(mix) - 1.789) < 1e-3,
     f"their entropies are {entropy(two):.3f} and {entropy(mix):.3f} nats")
opp = np.zeros(n); opp[[0, 6]] = 0.5
need(abs(moment(opp)) < 1e-12 and abs(moment(np.full(n, 1 / n))) < 1e-12,
     "uniform and two opposite point masses both have M1 = 0")
# maximum-entropy distribution with first moment (0.5, 0) is an exponential tilt
eta = 0.0
for _ in range(200):                                    # Newton on the scalar tilt
    w = np.exp(eta * np.cos(theta)); p = w / w.sum()
    m, v = (p * np.cos(theta)).sum(), (p * np.cos(theta) ** 2).sum() - (p * np.cos(theta)).sum() ** 2
    eta += (0.5 - m) / v
need(abs(moment(p) - 0.5) < 1e-10 and entropy(p) > entropy(mix) > entropy(two),
     f"the tilt with M1 = 0.5 has entropy {entropy(p):.3f}, above both examples")
rng = np.random.default_rng(0)
worst = 0.0
for _ in range(2000):                                   # random feasible perturbations stay below the tilt
    d = rng.normal(size=n); A = np.vstack([np.ones(n), np.cos(theta), np.sin(theta)])
    d -= A.T @ np.linalg.lstsq(A @ A.T, A @ d, rcond=None)[0]
    q = p + 0.01 * d / np.abs(d).max()
    if q.min() > 0:
        worst = max(worst, entropy(q) - entropy(p))
need(worst <= 1e-12, "no distribution with the same first moment has larger entropy (2,000 perturbations)")

# --- E2: the next-step forecast mixes the moments j and j + 6
sigma, s = 1.25, 0.2
centres = 0.5 + 2 * np.arange(6)
dist = np.abs(np.arange(n)[:, None] - centres[None, :]); dist = np.minimum(dist, n - dist)
Ex = np.exp(-dist ** 2 / (2 * sigma ** 2)); Ex /= Ex.sum(1, keepdims=True)
need(np.allclose(np.exp(-dist ** 2 / (2 * sigma ** 2)).sum(1), np.exp(-dist[0] ** 2 / (2 * sigma ** 2)).sum()),
     "the emission normaliser along the periodic axis is the same for every cell")
Tx = np.zeros((n, n))
for x in range(n):
    Tx[x, x] = s + (1 - s) / 2
    Tx[x, (x + 1) % n] = Tx[x, (x - 1) % n] = (1 - s) / 4
lam = lambda k: 1 - (1 - s) * (1 - np.cos(2 * np.pi * k / n)) / 2  # noqa: E731
need(all(np.allclose(Tx @ np.exp(1j * k * theta), lam(k) * np.exp(1j * k * theta)) for k in range(n)),
     "eigenvalues of the walk: lambda_k = 1 - (1 - s)(1 - cos(k theta))/2")
phi = 2 * np.pi * centres / n                           # angle of a symbol's column
e1 = Ex @ np.exp(1j * phi)                              # e_1(x)
coef = np.fft.fft(e1) / n                               # e1(x) = sum_k coef[k] exp(i k theta_x)
need(np.abs(np.delete(coef, [1, 7])).max() < 1e-12, "e_1 lies in the span of the modes 1 and 7")
A, B = coef[1] * lam(1), coef[7] * lam(7)
need(abs(A.imag) < 1e-12 and abs(A.real - 0.76394) < 5e-6 and abs(abs(B) - 0.001192) < 5e-7,
     f"A = {A.real:.5f}, |B| = {abs(B):.6f}")
need(abs(abs(B) / A.real - 0.00156) < 5e-6, f"reconstruction error bound |B|/A = {abs(B) / A.real:.5f}")
err1 = err2 = 0.0
for _ in range(200):
    beta = rng.dirichlet(np.full(n, 0.3))
    q1, q2 = beta @ Tx @ Ex, beta @ Tx @ Tx @ Ex
    z1, z2 = q1 @ np.exp(1j * phi), q2 @ np.exp(1j * phi)
    m1, m7 = moment(beta, 1), moment(beta, 7)
    err1 = max(err1, abs(z1 - (A * m1 + B * m7)))
    err2 = max(err2, abs((z2 - lam(7) * z1) / (A * (lam(1) - lam(7))) - m1))
need(err1 < 1e-12, "z1 = A M1 + (complex B) M7 for 200 random beliefs")
need(err2 < 1e-10, "M1 = (z2 - lambda7 z1) / [A (lambda1 - lambda7)] for 200 random beliefs")
F = np.array([[np.real((np.eye(n)[x] @ Tx @ Ex)[a]) for x in range(n)] for a in range(6)])
need(np.linalg.matrix_rank(F) == 6 and np.linalg.matrix_rank(F - F.mean(1, keepdims=True)) == 5,
     "six column probabilities: five free values against eleven of the belief")
# longer horizons recover four of the six hidden dimensions, not all of them
zero_sum = np.eye(n) - 1 / n
stack = np.vstack([(np.linalg.matrix_power(Tx, h) @ Ex).T for h in range(1, 13)])
need(np.linalg.matrix_rank(F @ zero_sum, tol=1e-10) == 5 and np.linalg.matrix_rank(stack @ zero_sum, tol=1e-10) == 9,
     "open-loop column forecasts see 5 belief dimensions at one step and 9 over all horizons")
need(abs(lam(3) - lam(9)) < 1e-15 and np.abs(stack @ np.cos(6 * theta)).max() < 1e-12,
     "lambda_3 = lambda_9, and the moment M6 enters no column forecast")

# --- the first moment also bounds the entropy from below: p_max <= (1 + r)/2
h2 = lambda c: float(-c * np.log(c) - (1 - c) * np.log(1 - c))  # noqa: E731
anti = np.zeros(n); anti[0], anti[6] = 0.75, 0.25
need(abs(moment(anti) - 0.5) < 1e-12 and abs(entropy(anti) - h2(0.75)) < 1e-12 and abs(h2(0.75) - 0.5623) < 1e-4,
     f"two opposite cells with masses 0.75 and 0.25 have M1 = 0.5 and attain H = h2(0.75) = {h2(0.75):.4f}")
low = min(entropy(b) - h2((1 + abs(moment(b))) / 2) for b in rng.dirichlet(np.full(n, 0.2), 5000))
need(low > -1e-12, "H >= h2((1 + r)/2) for 5,000 random distributions")

# --- E4: entropy under a change of logits
z = rng.normal(size=36); dz = rng.normal(size=36)
sm = lambda v: np.exp(v - v.max()) / np.exp(v - v.max()).sum()  # noqa: E731
p0, h = sm(z), 1e-6
num = (entropy(sm(z + h * dz)) - entropy(sm(z - h * dz))) / (2 * h)
cov = (p0 * z * dz).sum() - (p0 * z).sum() * (p0 * dz).sum()
need(abs(num + cov) < 1e-8, "dH = -Cov_p(z, dz)")
need(-((p0 * z * z).sum() - (p0 * z).sum() ** 2) < 0, "a uniform scaling of the logits lowers the entropy")
# with the final normalisation: dz/d(eps) = v - rho z_c
d_model = 128
Wm, g, a, sdir = rng.normal(size=(36, d_model)), rng.normal(size=d_model), rng.normal(size=d_model), rng.normal(size=d_model)
cen = lambda v: v - v.mean()  # noqa: E731
sig = lambda v: np.sqrt((cen(v) ** 2).mean())  # noqa: E731
logit = lambda v: Wm @ (g * cen(v) / sig(v))  # noqa: E731
num = (logit(a + h * sdir) - logit(a - h * sdir)) / (2 * h)
v_, zc, rho = Wm @ (g * cen(sdir)) / sig(a), logit(a), (cen(a) * cen(sdir)).mean() / sig(a) ** 2
need(np.abs(num - (v_ - rho * zc)).max() < 1e-6, "dz/d(eps) = v - rho z_c under the final normalisation")

# --- E5: the share of a projector is linear and not monotone
dvec, M, dy = rng.normal(size=8), rng.normal(size=(8, 10)), rng.normal(size=(50, 10))
share = lambda P: np.mean(dy @ P.T @ M.T @ dvec) / np.mean(dy @ M.T @ dvec)  # noqa: E731
P1, P2 = np.diag([1.0] * 2 + [0.0] * 8), np.diag([1.0] * 5 + [0.0] * 8)[:10, :10]
need(abs(share(P1) + share(np.eye(10) - P1) - 1) < 1e-9, "shares of complementary projectors sum to one")
need(abs(share(P2) - share(P1) - share(P2 - P1)) < 1e-9, "the share is linear in the projector")

print("\nPASS" if ok else "\nFAIL")
sys.exit(0 if ok else 1)
