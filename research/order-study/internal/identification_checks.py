"""Identification of the belief along the periodic axis from prediction targets.

Usage: python -I -B internal/identification_checks.py        (from the package folder)

For the five environments of the article this script builds the walk T_x and the column
emission E_x along the periodic axis (12 cells, 6 symbol columns) and checks, with NumPy only:

1. the Fourier coefficient of the column forecast as the article defines it,
   Z_j = sum_a Q(a) exp(2 pi i j (0.5 + 2a) / 12), and the reconstruction bound of the
   first moment from the next-step forecast, |alpha_7| / alpha_1;
2. the number of belief coordinates that three prediction targets identify: the next
   observation (5 of 11), all future single-time forecasts (9 of 11) and the joint
   distribution of the next two observations (11 of 11);
3. the block formulas behind the proof in Appendix E;
4. singular values and condition numbers, exact recovery of random beliefs from the joint
   forecast, and the amplification of a forecast error.

Prints one table and ends with PASS if every check holds.
"""
import sys

import numpy as np

n, ncol = 12, 6
theta = 2 * np.pi * np.arange(n) / n
phi = 2 * np.pi * (0.5 + 2 * np.arange(ncol)) / n       # angles of the six symbol columns
ENVS = [("Original", 1.25, 0.2), ("Wider", 1.75, 0.2), ("Slow walk", 1.25, 5 / 6),
        ("Noisier", 2.0, 0.2), ("Noisiest", 2.5, 0.5)]
ZERO_SUM = np.eye(n) - 1 / n
rng = np.random.default_rng(20261214)
ok, count = True, 0


def need(cond, msg):
    global ok, count
    count += 1
    if not cond:
        ok = False
    print(("ok   " if cond else "FAIL ") + msg)


def build(sigma, s):
    centres = 0.5 + 2 * np.arange(ncol)
    dist = np.abs(np.arange(n)[:, None] - centres[None, :])
    dist = np.minimum(dist, n - dist)
    Ex = np.exp(-dist ** 2 / (2 * sigma ** 2))
    Ex /= Ex.sum(1, keepdims=True)
    Tx = np.zeros((n, n))
    for x in range(n):
        Tx[x, x] = s
        Tx[x, (x + 1) % n] += (1 - s) / 4
        Tx[x, (x - 1) % n] += (1 - s) / 4
        Tx[x, x] += (1 - s) / 2                          # a vertical step leaves the column
    return Tx, Ex


def lam(k, s):
    return 1 - (1 - s) * (1 - np.cos(2 * np.pi * k / n)) / 2


def moment(beta, k):
    return (beta * np.exp(1j * k * theta)).sum()


def modes(f):
    """Coefficients c[k] with f(x) = sum_k c[k] exp(i k theta_x)."""
    return np.fft.fft(f) / n


def rank(m):
    return int(np.linalg.matrix_rank(m, tol=1e-11))


rows = []
for name, sigma, s in ENVS:
    Tx, Ex = build(sigma, s)
    L = [lam(k, s) for k in range(n)]
    e = [Ex @ np.exp(1j * j * phi) for j in range(n)]    # e_j(x) = sum_a E_x(x, a) exp(i j phi_a)
    c = [modes(f) for f in e]                            # c[j][k]

    # ---- 1. Fourier coefficient as defined in the article, and the first moment
    need(all(np.abs(np.delete(c[j], [j % n, (j + 6) % n])).max() < 1e-12 for j in range(6)),
         f"{name}: e_j lies in the span of the modes j and j + 6, for j = 0..5")
    a1, a7 = c[1][1] * L[1], c[1][7] * L[7]              # Z_1 = a1 M_1 + a7 M_7
    need(abs(a1.imag) < 1e-12 and abs(a7.real) < 1e-12 and a1.real > 0,
         f"{name}: Z_1 = alpha_1 M_1 + i alpha_7 M_7 with real alpha_1 = {a1.real:.6f}, alpha_7 = {a7.imag:.6f}")
    plain = Ex @ np.exp(2j * np.pi * np.arange(ncol) / ncol)          # the definition without the half-cell offset
    need(np.allclose(e[1], np.exp(1j * np.pi / n) * plain) and abs((modes(plain)[1] * L[1]).imag) > 1e-3,
         f"{name}: without the offset 0.5 the coefficients carry the phase exp(-i pi/12) and are not real")
    bound = abs(a7) / a1.real
    worst = 0.0
    for _ in range(300):
        beta = rng.dirichlet(np.full(n, rng.choice([0.1, 0.5, 2.0])))
        z1 = (beta @ Tx @ Ex) @ np.exp(1j * phi)
        need_val = abs(z1 - (a1 * moment(beta, 1) + a7 * moment(beta, 7)))
        assert need_val < 1e-12
        worst = max(worst, abs(z1 / a1 - moment(beta, 1)))
    need(worst <= bound + 1e-12 and bound < 0.005,
         f"{name}: |Z_1/alpha_1 - M_1| <= |alpha_7|/alpha_1 = {bound:.6f} (largest of 300 beliefs {worst:.6f})")

    # ---- 2. three prediction targets
    O1 = Tx @ Ex                                          # next observation, 12 x 6
    Oall = np.hstack([np.linalg.matrix_power(Tx, h) @ Ex for h in range(1, 25)])
    # joint distribution of the next two observations, 12 x 36:
    # O2[x, (a, b)] = sum_{u, v} T(x, u) E(u, a) T(u, v) E(v, b)
    O2 = np.einsum("xu,ua,uv,vb->xab", Tx, Ex, Tx, Ex).reshape(n, ncol * ncol)
    need(np.allclose(O2.sum(1), 1) and np.allclose(O2.reshape(n, ncol, ncol).sum(2), O1)
         and np.allclose(O2.reshape(n, ncol, ncol).sum(1), Tx @ Tx @ Ex),
         f"{name}: the joint forecast is a distribution and contains both single-time forecasts")
    r1, rall, r2 = rank(ZERO_SUM @ O1), rank(ZERO_SUM @ Oall), rank(ZERO_SUM @ O2)
    need((r1, rall, r2) == (5, 9, 11) and rank(O2) == 12,
         f"{name}: identified coordinates of the belief: next observation {r1}, all single-time forecasts {rall}, "
         f"joint two-step forecast {r2} of 11; rank of the joint operator {rank(O2)} of 12")

    # ---- 3. block formulas of the proof
    # joint coefficient Z_{j1 j2} = sum_{a, b} Q12(a, b) exp(i (j1 phi_a + j2 phi_b))
    #                           = L[m] P M_m + L[m + 6] R M_{m + 6},  m = j1 + j2 (mod 12)
    def PR(j1, j2):
        g = modes(e[j1] * (Tx @ e[j2]))
        m = (j1 + j2) % n
        assert np.abs(np.delete(g, [m, (m + 6) % n])).max() < 1e-12
        return m, g[m], g[(m + 6) % n]
    beta = rng.dirichlet(np.full(n, 0.4))
    q12 = (beta @ O2).reshape(ncol, ncol)
    err = 0.0
    for j1 in range(6):
        for j2 in range(6):
            m, P, R = PR(j1, j2)
            z = (q12 * np.exp(1j * (j1 * phi[:, None] + j2 * phi[None, :]))).sum()
            err = max(err, abs(z - (L[m] * P * moment(beta, m) + L[(m + 6) % n] * R * moment(beta, m + 6))))
    need(err < 1e-12, f"{name}: Z_j1j2 = lambda_m P M_m + lambda_(m+6) R M_(m+6) with m = j1 + j2")
    # (i) moments 1, 2 (and their conjugates 5, 4): one-step and two-step single-time forecasts
    need(all(abs(L[m] - L[m + 6]) > 1e-3 and abs(c[m][m]) > 1e-6 and abs(c[m][m + 6]) > 1e-9 for m in (1, 2)),
         f"{name}: lambda_m differs from lambda_(m+6) for m = 1, 2, so two horizons separate M_m and M_(m+6)")
    # (ii) M_6: the joint coefficient (1, -1) is  lambda_0 P M_0 + lambda_6 R M_6  with R = c_1 c_7 (lambda_1 - lambda_7)
    # and lambda_6 = s, the factor of the first transition
    g = modes(e[1] * (Tx @ np.conj(e[1])))               # e_(-1) is the conjugate of e_1
    R, c1, c7 = g[6], c[1][1], c[1][7]
    need(np.abs(np.delete(g, [0, 6])).max() < 1e-12 and abs(R - c1 * c7 * (L[1] - L[7])) < 1e-12 and abs(L[6] * R) > 1e-9 and abs(L[6] - s) < 1e-12
         and abs((L[1] - L[7]) - (1 - s) * np.cos(np.pi / 6)) < 1e-12,
         f"{name}: M_6 enters the joint coefficient (1, -1) with weight s c_1 c_7 (lambda_1 - lambda_7), |.| = {abs(L[6] * R):.2e}")
    # (iii) M_3: the joint coefficient (1, 2) is a M_3 + b conj(M_3) with |a| != |b|
    m, P, R = PR(1, 2)
    need(m == 3 and abs(L[3] - L[9]) < 1e-15 and abs(abs(P) - abs(R)) > 1e-3,
         f"{name}: lambda_3 = lambda_9 and the joint coefficient (1, 2) has |P| = {abs(P):.4f}, |R| = {abs(R):.2e}")
    m3 = c[3][3] * L[3], c[3][9] * L[9]
    need(abs(abs(m3[0]) - abs(m3[1])) < 1e-12 and abs(c[0][6]) < 1e-12,
         f"{name}: single-time forecasts see one real combination of M_3 and nothing of M_6")

    # ---- 3b. the proof by a witness minor (internal/JOINT_FORECAST_THEOREM.md)
    p_move, t = (1 - s) / 4, np.exp(-1 / sigma ** 2)
    dist = np.abs(np.arange(n)[:, None] - (0.5 + 2 * np.arange(ncol))[None, :])
    dist = np.minimum(dist, n - dist)
    need(all(sorted(dist[x]) == [r + 0.5 for r in range(ncol)] for x in range(n)),
         f"{name}: from every cell the six column distances are 0.5, 1.5, ..., 5.5, each once")
    r_ = dist - 0.5
    Dt = sum(t ** (r * (r + 1) / 2) for r in range(ncol))
    need(np.allclose(Dt * Ex, t ** (r_ * (r_ + 1) / 2)) and np.allclose(Tx, (1 - 2 * p_move) * np.eye(n) + p_move * (np.roll(np.eye(n), 1, 1) + np.roll(np.eye(n), -1, 1))),
         f"{name}: D(t) E_x has the monomial entries t^(r(r+1)/2) with t = exp(-1/sigma^2); T_x = (1 - 2p) I + p A, p = {p_move:.4f}")
    F0 = np.zeros((n, ncol))
    for a in range(ncol):
        F0[[2 * a, 2 * a + 1], a] = 1
    pairs = [(a, (a + d) % ncol) for a in range(ncol) for d in (-1, 1)]       # the twelve ordered adjacent pairs
    B0 = np.stack([F0[:, a] * (Tx @ F0[:, b]) for a, b in pairs], axis=1)
    need(np.allclose(B0, p_move * np.eye(n)), f"{name}: at t = 0 the minor of the twelve ordered adjacent pairs is p I")
    minor = O2.reshape(n, ncol, ncol)[:, [a for a, _ in pairs], [b for _, b in pairs]]
    sv_minor = np.linalg.svd(minor, compute_uv=False)
    need(rank(minor) == 12, f"{name}: the twelve adjacent-pair probabilities alone determine the belief "
                            f"(smallest singular value of the minor {sv_minor[-1]:.1e})")
    v_ = (-1.0) ** np.arange(n)
    w_ = np.array([1, -1, -1, 1] * 3, dtype=float)
    need(np.abs(v_ @ Oall).max() < 1e-12 and np.abs(w_ @ Oall).max() < 1e-12 and rank(np.hstack([Tx @ Ex, Tx @ Tx @ Ex])) == 10,
         f"{name}: the checkerboard and the period-four vector are invisible to every single-time forecast; horizons one and two reach rank 10")

    # ---- 4. conditioning and recovery
    def spectrum(O):
        sv = np.linalg.svd(ZERO_SUM @ O, compute_uv=False)
        return sv[sv > 1e-11]
    sv1, svall, sv2 = spectrum(O1), spectrum(np.hstack([Tx @ Ex, Tx @ Tx @ Ex])), spectrum(O2)
    need(len(sv2) == 11, f"{name}: joint operator on zero-sum differences: singular values from "
                         f"{sv2[0]:.3f} down to {sv2[-1]:.2e}, condition number {sv2[0] / sv2[-1]:.1e}")
    pinv = np.linalg.pinv(O2)
    worst = 0.0
    for _ in range(300):
        beta = rng.dirichlet(np.full(n, rng.choice([0.1, 0.5, 2.0])))
        worst = max(worst, np.abs((beta @ O2) @ pinv - beta).max())
    need(worst < 1e-6, f"{name}: 300 random beliefs recovered from their joint forecasts, largest error {worst:.1e}")
    # two beliefs that differ only in M_6 have equal single-time forecasts at every horizon
    d6 = np.cos(6 * theta) / n
    need(np.abs(d6 @ Oall).max() < 1e-12 and np.abs(d6 @ O2).max() > 1e-12,
         f"{name}: a change of M_6 alone is invisible to every single-time forecast and visible in the joint one "
         f"(largest change {np.abs(d6 @ O2).max():.1e} for a belief change of {np.abs(d6).max():.3f} per cell)")
    rows.append((name, sigma, s, bound, r1, rall, r2, sv1[-1], svall[-1] if len(svall) else 0, sv2[-1], sv2[0] / sv2[-1], len(svall)))

# ---- 5. the table of Appendix E.3 of the article (bound, smallest singular value, condition number)
ARTICLE = {"Original": ("0.001560", "1.0e-03", "6.5e+02"), "Wider": ("0.000048", "1.5e-05", "3.3e+04"),
           "Slow walk": ("0.004972", "8.7e-04", "8.1e+02"), "Noisier": ("0.000147", "2.1e-05", "2.1e+04"),
           "Noisiest": ("0.001341", "8.5e-05", "4.1e+03")}
for name, sigma, s, bound, r1, rall, r2, s1, sall, s2, cond, nall in rows:
    got = (f"{bound:.6f}", f"{s2:.1e}", f"{cond:.1e}")
    need(got == ARTICLE[name], f"{name}: the article's table row {ARTICLE[name]} matches {got}")
need(max(r[3] for r in rows) < 0.005, "the bound on the error of M_1 is below 0.005 in every environment")

print()
print("environment  sigma  stay  bound on |Z1/a1 - M1|   identified (1 step / single-time / joint)   "
      "smallest singular value: 1 step, joint   condition number of the joint operator")
for name, sigma, s, bound, r1, rall, r2, s1, sall, s2, cond, nall in rows:
    print(f"{name:10s}  {sigma:4.2f}  {s:5.3f}   {bound:.6f}                {r1} / {rall} / {r2} of 11"
          f"                              {s1:.3e}  {s2:.3e}              {cond:.2e}")
print()
print(f"{count} checks")
print("PASS" if ok else "FAILED")
sys.exit(0 if ok else 1)
