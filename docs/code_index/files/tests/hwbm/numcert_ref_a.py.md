# `tests/hwbm/numcert_ref_a.py`

- Source: [tests/hwbm/numcert_ref_a.py](../../../../../tests/hwbm/numcert_ref_a.py)
- Kind: python
- Lines: 325

## Module docstring

> Job 0294 verifier A: high-precision (mpmath, 60 digits) references for the NUM-CERT quantities.

## Imports

### Internal (repo files)

- none

### External (third-party)

- `mpmath` (lines 11)
- `numpy` (lines 12)

### Standard library

- `__future__` (lines 7)
- `fractions` (lines 9)

### Unresolved internal-looking imports

- none

### Ambiguous imports (several candidate files)

- none

### Dynamic imports

- none

### sys.path additions

- none

## Imported by

- [tests/hwbm/test_numcert_a_blocks.py](test_numcert_a_blocks.py.md) (line 17, import)
- [tests/hwbm/test_numcert_a_ln.py](test_numcert_a_ln.py.md) (line 16, import)
- [tests/hwbm/test_numcert_a_theta.py](test_numcert_a_theta.py.md) (line 17, import)

## Top-level constants

- `ANG`
- `NX`
- `UX`
- `UY`

## Classes and functions

- **function `M`** [L23-31]: `def M(x)` - float / int / array -> mpf / object array (exact).
- **function `F`** [L34-35]: `def F(x) -> float`
- **function `maxerr`** [L38-49]: `def maxerr(got, ref) -> float`
- **function `ref_filter`** [L53-66]: `def ref_filter(T, E, pi, tokens)` - Scaled forward filter in mpf for one token row: returns (b_last, q_next).
- **function `ref_fourier`** [L69-75]: `def ref_fourier(pi_b_row, k_max=6)` - mu_k = sum_x pi_b[x] exp(i k theta_x) as (re, im) object arrays.
- **function `ref_moment`** [L79-89]: `def ref_moment(eta)`
- **function `ref_eta`** [L92-117]: `def ref_eta(target, start, iters=60)` - Damped Newton on mean(eta) = target in mpf, started at the float solution.
- **function `ref_iproj`** [L121-184]: `def ref_iproj(b_row, s)` - b_s = b exp(lam.u(theta_x)) / Z_y(lam) * m_y, lam solving mean = s * (x-marginal) @ U.
- **function `ref_standardiser`** [L188-197]: `def ref_standardiser(X)` - population mean / sd of the columns of the (float) X, in mpf; sd <= 1e-12 -> scale 1.
- **function `_solve`** [L200-202]: `def _solve(A, Bm)`
- **function `ref_ridge_fit`** [L205-216]: `def ref_ridge_fit(Xs, Y, lam)` - Centred ridge on standardised (mp) Xs [n,d], Y [n,k]: returns (W [d,k], b [k]).
- **function `ref_ridge_cv`** [L219-236]: `def ref_ridge_cv(X, Y, folds, grid)` - Mean held-fold squared error per lambda (the producer's rule), in mpf.
- **function `ref_ridge_predict`** [L239-250]: `def ref_ridge_predict(X, Xnew, Y, lam)` - Full fit on all rows with the CAL standardiser, prediction on Xnew (mpf object array).
- **function `ref_ridge_map_predict`** [L253-263]: `def ref_ridge_map_predict(m, Xnew)` - Prediction of a float RidgeMap exactly (mpf): ((X - mean)/scale) @ W + b.
- **function `ref_project_disk`** [L267-275]: `def ref_project_disk(m)`
- **function `ref_project_simplex`** [L278-292]: `def ref_project_simplex(p)` - Exact (Fraction) Euclidean projection of each float row onto the simplex.
- **function `ref_ln`** [L296-302]: `def ref_ln(a_row, gamma, beta, eps)`
- **function `ref_softmax`** [L305-310]: `def ref_softmax(z)`
- **function `ref_entropy`** [L313-315]: `def ref_entropy(p)`
- **function `errs`** [L318-325]: `def errs(got, ref) -> np.ndarray` - Elementwise |float64 - reference| as a float array (inf where a finite value meets nan).

