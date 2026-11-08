# HWBM API contract (job 0265)

Authority: frozen design `agent-handoff/planning/responses/HWBM-DESIGN-v1.md` (cited as "D§n"), addenda 44, 47, 48. Worktree `topo-pilot-hwbm`, branch `hwbm-impl`, base 6b4fdc4. This file is the only interface between the implementer and the two independent test authors; if code and this file disagree, the file wins and the disagreement is reported, not silently fixed.

Scope of this file: signatures, shapes, errors, determinism, the mathematical definition (with a design pointer), at least one hand-checkable case per function, the reuse map, the versioned meter adapter, data schemas, and the test split. It contains no payload, result or sealed value.

## 0. Global conventions

- **Layout.** New code only in `tools/hwbm/` (16 modules below, each at most 400 lines, checked by `tools/check_file_sizes.py`) and `tests/hwbm/`. No existing file is edited. Module names carry the prefix `hwbm_`. `hwbm_config` is the only module that edits `sys.path` (insert if absent), exactly as `hwsc_config` does; every other module imports reused code by basename through that convention.
- **dtype and shape.** Arrays are float64 unless stated; complex moments are complex128. `n` = rows, `d` = 128 (model width), `X` = 12 circular cells, `Y` = 12 axial cells, state index = `x*12 + y` (matches `hws_oracle.x_marginal(b, W=12, Hh=12)`, `hws_oracle.py:68-69`). Phase angles are radians in `[0, 2*pi)` for chart phase and `(-pi, pi]` for derived arguments (`np.arctan2`).
- **Errors.** Every declared failure raises `c1_records.C1GateFailure(status, reason)` (`tools/c1prime/c1_records.py:36-41`, attributes `.status`, `.reason`) with `status` from the D§13 precedence list (for example `"FAIL_TECHNICAL/NUMERICAL"`, `"INCONCLUSIVE/SUPPORT"`). `ValueError` is for programming errors (shape, dtype, bad argument), never for scientific outcomes. No function swallows a `C1GateFailure`.
- **Determinism and seeds.** No function has a default seed, default `rng`, default path or default global. Every function that draws takes an explicit `rng: np.random.Generator` or `master: int` plus scope strings. Streams are `SeedTree(master).generator(name, *scope)` (`src/topo_pilot/contracts/ids.py:129-131`, PCG64) built in `hwbm_jobs`/callers; library functions never construct a `SeedTree` from a constant. Same inputs give bitwise-identical outputs (single thread, `OMP/MKL/OPENBLAS=1`).
- **Mutable arguments.** No argument is mutated; functions return new arrays. Any function that writes a file takes the output directory explicitly and creates files exclusively (mode `"x"`) unless stated.
- **Row order.** Rows are in ascending sequence-ID order (as `hwsc_data.sample_block_c` returns, `hwsc_data.py:109-116`). The three models of a world share rows and histories.
- **Forbidden paths.** No module, test or tool opens `00_READ_ME_FIRST_Research_Summary_So_Far/`, `docs/research_summary/`, any `payload.npz`, `state.pt`, `sealed/` object, HIST array or checkpoint outside the registered readers. `hwsg_config.blinded`/`guard`/`read_json`/`read_bytes` (`hwsg_config.py:233-278`) are the only path-opening routes for store files.
- **Pure-function rule.** Everything except `hwbm_registry`, `hwbm_meter`, `hwbm_jobs`, `hwbm_dry`, and the file-writing parts of `hwbm_inference.write_*` is pure (no I/O).

## 1. Reuse map (verified against source, citations are file:line at 6b4fdc4)

| Need | Imported function / constant | Source | What was read there |
|---|---|---|---|
| Error type | `C1GateFailure(status, reason)` | `tools/c1prime/c1_records.py:36-41` | `.status`, `.reason` |
| Oracle filter run | `c1_oracle.run_oracle(T, E, pi, tokens32)` -> `{b31, b32, q, s, log_evidence, b_all}`; `b32 = res.b[:, 31]` shape `[n,144]`, `q = res.q[:, 32]` shape `[n,36]` | `tools/c1prime/c1_oracle.py:126-129` | emits first, `q = b T E` convention |
| Predictive from belief | `hws_oracle.predictive(b, T, E) = (b @ T) @ E` | `tools/hws/hws_oracle.py:59-60` | q = bTE |
| Cell marginal | `hws_oracle.x_marginal(b, W, Hh)` | `hws_oracle.py:68-69` | `reshape(n,W,Hh).sum(axis=2)` |
| KL / entropy rows | `hws_oracle.kl_rows(p, q)`, `entropy_rows(p)` | `hws_oracle.py:72-92` | p=0 terms are 0 |
| Sampling one block | `hwsc_data.sample_block_c(T, E_canon, pi, split, block, n)` -> `(canon32 uint8 [n,32], ids int64 [n])`; `block_generator`, `block_ids` | `tools/hwsc/hwsc_data.py:98-116` | one `HMMSampler.sample`, sorted by id |
| p_D2a / H2 | `hwsc_data.p_d2a_check`, `registry_risk` (`rows * p <= 1/100`) | `hwsc_data.py:236-245` | |
| Process rebuild | `hwsc_data.build_process_c`, `process_identity`; `hwsg_oracle.build_process_g` | `hwsc_data.py:33-56` | O-0 |
| Readout basis | `c2_model.readout_basis(model64)` -> `{gamma, beta, WU, N1, Q0, R_diag, rank_ok, M, WUbeta, ln_eps}`; `readout_coords`, `closed_logits(y, basis) = WUbeta + y @ M.T`, `placed` | `tools/c2_readout/c2_model.py:114-151` | unembed has no bias |
| Activations | `c2_model.activations3(model64, inputs, batch=1024)` -> dict keys `resid_post_2`, `resid_post_3`, `ln_final_out`, each `[n,128]` | `c2_model.py:80-82` | |
| Patch path | `c2_model.patched_logits(model64, inputs, site, rep, policy, kind, batch=1024)` -> `[n,36]` logits at position 32 | `c2_model.py:90-99` | needs `policy.require(kind)` |
| Logit policy | `c2_driver.LogitPolicy` (`begin`, `end`, `require`, `require_write`) | `tools/c2_readout/c2_driver.py:50-73` | refuses logits out of gate order |
| Model load | `c1_model.load_model64(checkpoint)`, `state_sha`; tail identity `tail_logits` | `tools/c1prime/c1_model.py:20-38, 80-83` | |
| qr with positive diag | `c1_fit.qr_pos(M)` | `tools/c1prime/c1_fit.py:84-86` | `Q * sign(diag R)` |
| Quantile / fraction | `c1_gates.q99` (`inverted_cdf`), `c1_gates.frac_beyond(DM, q)` (strict `>`) | `tools/c1prime/c1_gates.py:57-63` | |
| N2 support | `c2_code.n2_fit(a2_fit, w32_fit)`, `dm(h, w32, fit)` (dimension-agnostic, `W = Sigma^-1/2`, class means `mu[36,d]`, `status`) | `tools/c2_readout/c2_code.py:218-240` | N_CLASS = 36 |
| Chart extension | `k4b_charts.require_frozen(out)`, `extend(prod, gauge, Q, cfg, timed=None)`, `c0_val_gate(models, prod, val_X, ids_val, out, cfg, ...)` | `tools/k4b/k4b_charts.py:156-197` | extension phase checked in [0, 2pi) |
| Sha-phase decoy | `k4b_scores.sha_phase(canon32)` | `tools/k4b/k4b_scores.py:49-51` | uses `row[28:32]` |
| Sealing | `k4b_stats.write_sealed(out, arrays)` (exclusive create of `SEALED_VALIDATION.json`, returns sha256), `check_unsealed(report)` (refuses `SEALED_KEYS`) | `tools/k4b/k4b_stats.py:185-204` | stores `means` only; HWBM needs a wider payload, see `hwbm_inference.write_sealed_hwbm` |
| Ridge grid / standardiser | `k4b_decoder.GRID = (1e-3,1e-2,1e-1,1.0,10.0)`; `x4f_scores.standardizer(X_fit)` (CAL mean, population sd, sd<=1e-12 -> scale 1); `RidgeProbe._solve` form `W=(XcT Xc + lam I)^-1 XcT Yc` with unpenalised intercept | `tools/k4b/k4b_decoder.py:19`; `src/topo_pilot/analysis/x4f_scores.py:16-20`; `src/topo_pilot/prediction/ridge.py:20-51` | fold logic is new |
| RFF | `x4f_scores.rbf_bandwidth`, `rbf_map`, `rbf_features` | `x4f_scores.py:57-75` | secondary family |
| Learning gate | `hwsb_eval.b1(q, p)` (`q` dict with keys 1 and 32; `captured`, `status`) | `tools/hwsb/hwsb_eval.py:88-105` | |
| Problem-O oracle model | `hwsu_oracle.problem_o(o_fit, w32_fit, K=None, euclidean=False)` | `tools/hwsu/hwsu_oracle.py:175-183` | report-only |
| Registry | `hwsg_registry.build(version, out_dir, root=None, scratch=None, worlds=gc.TAGS, extra=None, sources_fn=None)`; `source_obligation(store, bound=None, opener=None)`; `separation_g(reg, tables_by_world)` | `tools/hwsg/hwsg_registry.py:118-151, 318-350, 373` | `sources_fn` dict/callable overrides keys `dry, inventory, scratch, own` |
| Own-draw pattern | `hwsg_config._own_draw`, `certificate_inv` (path test `"/<store>/worlds/" ... "/stages/S3/HIST_" or "/stages/S7/HIST_"`) | `tools/hwsg/hwsg_config.py:172-188` | pattern copied, not imported |
| World table | `hwsg_config.WORLDS`, `TAGS`, `W_STAR`, `world(w)` | `hwsg_config.py:69-70, 154-165` | `WorldDef` gives key, process, masters |
| Bootstrap pattern | `c1_means.bootstrap_means(arrays, seed, draws)` (rng `PCG64(seed)`, `idx = rng.integers(0, n, n)` per draw) | `tools/c1prime/c1_means.py:31-43` | HWBM recomputes ratios per draw, so uses its own index stream with the same idiom |
| Head-edit pattern | `nd_decoy.head_edit("DNULL1", WU, Q0, P_S)` = `WU @ (I - Pi_S)`; `pi_S(Q0, P_S) = Q0 P_S Q0^T` | `tools/c2_nd/nd_decoy.py:59-75` | HWBM rebuilds with `Pi_B` of the carrier (KI2b) |
| Meter | `meter.limit_reason`, `meter.OUTPUT_CAP` (module global, read at call time, default 128 MiB), `meter.parse` (`--max-cpu` default 600.0), `meter.main` | `tools/x4_oracle_profile/meter.py:56-100, 254-281` | per-run CPU test is `child >= args.max_cpu` |
| Inherited binding | `k4b_meter_bind.bind` (sets `CAP_S = STOP_NEW_S = inf`, `OUTPUT_CAP = 4 GiB`, `MEMORY_CAP = 12 GiB`), `rewrite_argv` (forces `--max-cpu inf --max-wall inf`), `make_limiter`, `disk_reason`, `child_env`, `classify_stop` | `tools/k4b/k4b_meter_bind.py:30-110` | the two defects RC-10 fixes |

**Not reused (by design, D§6.4/D§15):** `c2_code.haar_frames` (placebo frames are HWBM's own), `c1_fit.haar_frames`.

## 2. Module list

| # | Module | Role | D§ |
|---|---|---|---|
| 1 | `hwbm_config` | constants, margins, seeds, world/model tables, paths, error constructors | 3, 7.2, 14 |
| 2 | `hwbm_oracle` | moments, max-ent eta, I-projection, polygon cap, confounds, Tier 2 | 1.2, 5, 6.4 |
| 3 | `hwbm_carrier` | carrier fit (a0, B1, N, D, D_eta), coordinates | 4 |
| 4 | `hwbm_probes` | ridge CV, folds, projections, RFF | 4 |
| 5 | `hwbm_placebo` | rank-two placebo frames and arms | 6.4 |
| 6 | `hwbm_ln` | LayerNorm closed form, carrier-annihilating head | 6.4, 11 |
| 7 | `hwbm_intervention` | doses, eligibility, A_rad, entropy agreement, mode retention | 6.4 |
| 8 | `hwbm_support` | N2 support per arm | 6.4 |
| 9 | `hwbm_estimands` | per-row losses and the 28-statistic Theta | 6 |
| 10 | `hwbm_inference` | bootstrap, simultaneous bounds, P1 ladder, sealing | 7 |
| 11 | `hwbm_decide` | gates, outcome vector, world and cross-world | 8, 13 |
| 12 | `hwbm_known` | synthetic known cases KS/KI/KP, KC-R | 11 |
| 13 | `hwbm_registry` | registry adapter, namespace search | 12 |
| 14 | `hwbm_meter` | versioned meter adapter (RC-10) | 14 |
| 15 | `hwbm_jobs` | stage drivers, stage records | 14 |
| 16 | `hwbm_dry` | synthetic dry run, scenarios 1-11 | 10 |

Import direction (no cycles): config <- oracle <- carrier/probes/placebo/ln <- intervention <- support <- estimands <- inference <- decide <- known/registry/meter <- jobs <- dry.

## 3. `hwbm_config`

Constants (all `Final`, no mutable globals; values are D§ design constants):

```
SCOPE = "hwbm-v1"; DRY_SCOPE = "hwbm-dry-v1"
MASTERS = {"hist": 621101, "rff": 621102, "placebo": 621103, "valprec": 621104,
           "endpoint": 621105, "oracle": 621106, "dry": 621191}
RESERVATIONS = ("RES-HWBM-ORACLE", "RES-HWBM-MODEL")
TAU0 = 1e-12            # zero moment / zero code (D§1.2)
M_MARGIN = 0.01         # D§7.2
ADEQ = 0.10             # E1, E_prec adequacy
A_RAD_MIN = 0.10; A_SPEC_MIN = 0.01; ENT_MIN = 0.50; MODE_MIN = 0.90; POWER = 0.80
DOSE = 0.1; N_PLACEBO = 32
RIDGE_GRID = k4b_decoder.GRID; N_FOLDS = 5
ROWS = {"oracle_fit": 8192, "oracle_feas": 8192, "cal": 8192, "val": 4096, "test_unit": 8192}
TEST_RUNGS = (8192, 16384, 32768)
B_END = 20000; B_VAL = 2000; B_ORC = 20000
COND_MAX = 1e8; SIGMA_RATIO_MIN = 1e-6; IDENT_TOL = 1e-10
CFID_MIN = 0.80; SUP_FLOOR = Fraction(1, 20); SUP_SLACK = Fraction(1, 50)
COV_HIGH = 0.80; COV_LOW = 0.20
DELTA = {"increment": 2*M_MARGIN, "E1": 0.05, "E_prec": 0.05, "dE": M_MARGIN, "A_rad": 0.10,
         "A_rad_minus_placebo": 0.01, "entropy_agreement": 0.10, "mode_retention": 0.05,
         "coverage": 0.10}            # D§7.3 delta table
OUTPUT_CAP = 16 * 1024**3             # also asserted in hwbm_meter
```

Functions:

- `world_key(tag: str) -> str`: the `WorldDef.key` of `hwsg_config.world(tag)` for tag in the three registered worlds (`w*`, `lo`, `mid`); `hi` and `w0` raise `ValueError` (out of scope, D§2). Known case: the key of `w*` equals `"W12-q1-s1.75-p0.2"`.
- `model_table() -> tuple[ModelId, ...]` of the nine `ModelId(world_tag, model_id, seed, step=5000)`; seeds (620301-620303, 620611-620613, 620621-620623, D§2). Known case: length 9, three per world, seeds sorted.
- `seed_for(role: str) -> int`: lookup in `MASTERS`; unknown role raises `ValueError`. No default.
- `hwsus_forbidden(token: str) -> bool`: True for names or integers belonging to HWSUS (`hwsus-`, `RES-HWSUS-`, 640201-640220, 649941-649960). Known case: `hwsus_forbidden("640205")` True, `"621101"` False.
- `fail(status: str, reason: str) -> NoReturn`: raises `C1GateFailure`; `status` is validated against the D§13 precedence list (`ValueError` otherwise).

## 4. `hwbm_oracle`

All functions pure; `pi_b` arrays are `[n, 12]` cell marginals, `theta_x = 2*pi*x/12`.

- `cell_marginal(b: ndarray[n,144]) -> ndarray[n,12]`: pi_b(x) = sum_y b(x,y), via `hws_oracle.x_marginal(b, 12, 12)` (D§1.2). Raises `ValueError` if columns != 144. Known case: b = one-hot at index 3*12+5 gives pi = e_3.
- `fourier_moments(pi_b: ndarray[n,12], k_max: int = 6) -> ndarray[n,k_max] complex128`: mu_k = sum_x pi_b(x) exp(i k theta_x) (D§1.2). The k=6 entry is real to 1e-15. Known cases: point mass at x=3, k=1 gives `1j` (to 1e-15); uniform gives 0 for k=1..5; mass 1/2 at x=0 and 1/2 at x=6 gives mu1 = 0, mu2 = 1.
- `kappa_psibar(mu1: ndarray[n] complex) -> tuple[ndarray[n], ndarray[n]]`: `(kappa, psibar)`, psibar = 0 and flag by the zero rule when `kappa <= TAU0` (D§1.2, the c2 zero-override convention `c2_code.py:189-200`). Known case: mu1 = 0.3 + 0.4j gives kappa 0.5 and psibar atan2(0.4, 0.3); mu1 = 1e-13 gives (1e-13, 0.0).
- `transition_multiplier(p: float, k: int) -> float`: lambda_k = 1 - 2n[1 - cos(2*pi*k/12)], n = (1-p)/4 (D§1.2). Known cases: p=1 gives 1 for all k; p=0.2, k=6 gives 0.2 (n=0.2, 1-cos(pi)=2, 1-0.8); p=0.2, k=3 gives 0.6.
- `transition_multiplier_exact(p: Fraction, k: int) -> Fraction` defined for k in {0,2,3,4,6,8,9,10} (cos rational: 1, 1/2, 0, -1/2, -1, -1/2, 0, 1/2); other k raises `ValueError`. Known case: p=Fraction(1,5), k=6 gives `Fraction(1,5)`.
- `check_multiplier_against_T(T: ndarray[144,144], p: float, tol: float = 1e-12) -> dict`: for each k=1..6 builds f_k(x,y) = exp(i k theta_x) and returns `{"k": max_abs((T @ f_k) - lambda_k f_k)}` (right action on states); raises `C1GateFailure("FAIL_TECHNICAL/ORACLE", ...)` if any entry > tol (O-1). Known case: the identity matrix with p=1 gives all 0.
- `polygon_radial(psi: ndarray[n]) -> ndarray[n]`: h(psi), radial function of the regular 12-gon with vertices `exp(i theta_x)`; with `r = psi mod (pi/6)`, `h = cos(pi/12) / cos(r - pi/12)` (D§1.2). Known cases: psi=0 gives 1.0 (vertex); psi=pi/12 gives cos(pi/12) = 0.9659258262890683; periodic in pi/6.
- `cap_moment(mu1: ndarray[n] complex) -> ndarray[n] complex`: mu1 * min(1, 0.99*h(psibar)/kappa); kappa <= TAU0 returned unchanged (0). Known cases: mu1 = 1 gives 0.99; mu1 = 0.5 gives 0.5.
- `max_ent_eta(mu1c: ndarray[n] complex, tol: float = 1e-13, max_iter: int = 200) -> tuple[ndarray[n,2], ndarray[n] bool, ndarray[n] int]`: eta solving grad log Z(eta) = (Re mu1c, Im mu1c), Z(eta) = sum_x exp(eta . (cos theta_x, sin theta_x)); damped Newton from eta = 0 (backtracking on the residual norm); `converged` False if not within `tol` in `max_iter`. A caller raises `FAIL_TECHNICAL/NUMERICAL` on non-convergence (D§1.2). Known cases: mu1c = 0 gives eta = 0 in 0 iterations; mu1c = 1e-3 gives eta ~ (2e-3, 0) within 1% (Var of cos under the uniform 12-gon is 1/2); round trip: eta0 = (1, 0), mu = grad log Z(eta0) recovers eta0 to 1e-10.
- `maxent_moments(eta: ndarray[n,2], k_max: int) -> ndarray[n,k_max] complex`: mu_k of pi_eta(x) proportional to exp(eta . u(theta_x)). Known case: eta = 0 gives 0 for all k.
- `i_projection(b: ndarray[144], s: float, tol: float = 1e-12, max_iter: int = 200) -> dict`: b_s = argmin KL(b_s || b) s.t. mu1(b_s) = s*mu1(b), axial marginal of b kept, b_s >= 0 (D§6.4); solution form b_s(x,y) = b(x,y) exp(lam . u(theta_x) + nu_y), dual Newton on (lam in R^2, nu in R^12). Returns `{"b_s", "feasible": bool, "residual": float, "iterations": int}`; infeasible rows (target outside the convex hull of the support) return `feasible=False` and `b_s=None`; never raises for infeasibility. Known cases: s=1 returns b itself (residual 0, 0 iterations); two-cell support at x=0 weight 0.75 and x=6 weight 0.25 (y=0): s=1.1 gives weight 0.775 at x=0, s=0.9 gives 0.725; weight 1.0 at x=0 with s=1.1 is infeasible.
- `predictive_rows(b: ndarray[n,144], T, E) -> ndarray[n,36]`: `hws_oracle.predictive`. Known case: one-hot b gives the corresponding row of `T @ E`.
- `oracle_rows(T, E, pi, canon32: ndarray[n,32] uint8) -> dict`: calls `c1_oracle.run_oracle`, returns `{"b32", "q", "pi_b", "mu": ndarray[n,6] complex, "kappa", "psibar"}`. Known case: a 1-row, 1-step toy process whose posterior is hand-computed (test author builds T, E, pi explicitly).
- `confound_tier1(canon32, ... ) -> ConfoundTable`: groups g=1..8 as feature matrices (D§5): `onehot_w32` (36), `last4_onehots` (4x36), `freq_full` (36), `freq_last_{4,8,16}`, `recency` (36, capped 32), `norms` (4 columns: ||a||, ||a-a0||, ||a_perp||, sigma(a)), `seam_recency` (1, capped 32; steps since the circular label of the observed symbol last changed between 5 and 0), `phase_basis` (cos k mu_hat, sin k mu_hat, k=1..3). Signature: `confound_tier1(canon32: ndarray[n,32] uint8, a: ndarray[n,128], a0: ndarray[128], a_perp: ndarray[n,128], sigma_a: ndarray[n], mu_hat: ndarray[n]) -> dict[int, ndarray]` keyed 1..8. Raises `ValueError` on shape mismatch. Known cases: a history with all symbols equal has `freq_full` = one-hot and `recency` zero for that symbol; seam recency is 0 when the last symbol is the first after a 5 to 0 label change, and 32 (cap) when no change occurred.
- `tier1_phase_free(canon32) -> dict[int, ndarray]` groups 1-5 and 7 only (the model-free C*, D§9), same keys.
- `tier2_functionals(T, E, pi, canon32) -> dict[str, ndarray[n]]`: keys `expected_seam_crossings`, `time_since_crossing`, `axial_mean`, `axial_var`, `joint_entropy_b32`, `last_symbol_surprisal` (D§5 Tier 2). The first two use the augmented filter (state x counter, expectations propagated linearly as in the forward recursion of a count/age statistic); sampled hidden paths are never used. Known cases (brute force on a 2x2 toy process the test author enumerates exactly): expected crossings equals the sum over steps of the filtered probability of a crossing transition; surprisal of a symbol of predictive probability 1/4 is `ln 4`.
- `harmonic_basis(angle: ndarray[n], k_max: int) -> ndarray[n, 2*k_max]`: cos/sin k angle; a zero-flagged row (angle conventionally 0) yields cos=1, sin=0 per D§1.2. Known case: angle pi/2, k_max=2 gives [0, 1, -1, 0].

## 5. `hwbm_carrier`

Definitions per D§4 (per model, on supported CAL rows).

- `fit_carrier(a: ndarray[n,128], phi: ndarray[n], supported: ndarray[n] bool) -> Carrier`; `Carrier` is a frozen dataclass with `a0 (128,)`, `B (128, 6)` (harmonics 1-3 loadings, columns cos1 sin1 cos2 sin2 cos3 sin3), `B1 (128,2)`, `B1_pinv (2,128)`, `N (128, m)` (orthonormal basis of span of harmonic 2,3 loadings orthogonalised against B1), `N_pinv`, `cond_B1`, `sigma_ratio_B1`. OLS `a = a0 + B f3(phi)`; raises `C1GateFailure("INCONCLUSIVE/CARRIER_UNIDENTIFIABLE", ...)` if `cond(B1) > COND_MAX` or sigma ratio < `SIGMA_RATIO_MIN` or rank < 6. Pure; no row or symbol origin; no oracle label. Known case: a = e1*cos(phi) + e2*sin(phi) + 5*e3 exactly gives `B1 = [e1 e2]`, `a0 = 5*e3`, `B1_pinv @ B1 = I` to 1e-12.
- `carrier_coords(carrier: Carrier, a: ndarray[n,128]) -> dict`: `{"c": ndarray[n,2] (= (a-a0) @ B1_pinv.T), "a_par": (n,128) = c @ B1.T, "a_perp": (n,128) = (a-a0) - a_par, "n": ndarray[n,m]}`. Identities (asserted, tol `IDENT_TOL`): `B1.T @ a_perp = 0`, `a_par + a_perp = a-a0`, projector P = B1 B1_pinv idempotent and symmetric. Known case (d=4 toy): B1 = [e1,e2], a0 = 0, a = (2,0,3,4) gives c = (2,0), a_perp = (0,0,3,4).
- `fit_D(c_cal: ndarray[n,2], mu1_cal: ndarray[n] complex) -> ndarray[2,2]`: no-intercept 2x2 OLS from c to (Re mu1, Im mu1); raises `INCONCLUSIVE/CARRIER_UNIDENTIFIABLE` if `cond(D) > COND_MAX` (D§4). Known cases: mu1 = 0.5*(c0 + i c1) gives D = 0.5*I; mu1 = c0 - i c1 gives D = diag(1, -1).
- `fit_D_eta(c_cal: ndarray[n,2], eta_cal: ndarray[n,2]) -> ndarray[2,2]`: same OLS to eta(mu1). Known case: eta = 2 c gives 2 I.
- `moment_estimate(D: ndarray[2,2], c: ndarray[n,2]) -> tuple[ndarray[n] complex, ndarray[n], ndarray[n]]`: `(z, mu_hat, r)`, z = D c as complex, r = |z|, mu_hat = arg z with the zero rule (|z| <= 1e-12 * median |z| on CAL, passed as `zmed_cal`) giving 0. Signature: `moment_estimate(D, c, zmed_cal: float)`. Known case: D = I, c = (3, 4) gives z = 3+4j, r = 5.
- `secondary_code(...)`: the C2 recipe at `ln_final_out` refitted on CAL (D§4 "Secondary code"): `fit_secondary_code(u_cal: ndarray[n,128], w32_cal, nuis_cal: ndarray[n,5], phi_cal, basis: dict) -> SecondaryCode` and `secondary_coords(code, u, w32, nuis) -> dict` returning the same keys as `carrier_coords` where defined (`c`, `a_perp`). Implementation reuses `c2_model.readout_coords` and `c2_code.fwl/gls/code_pair`; a fit failure raises `INCONCLUSIVE/CARRIER_UNAVAILABLE`. Report-only. Known case: not independent of c2 (the c2 tests already cover its internals); the HWBM test only checks shapes and that `c` equals `c2_code.code_pair` on a planted problem.
- `chart_agreement(c: ndarray[n,2], phi_val: ndarray[n], supported) -> float`: circular agreement of arg c (gauge-mapped by a rotation/reflection fitted on CAL, passed as `gauge: dict(sign, offset)`) with phi, as the fraction with |wrapped difference| < pi/2 ... Definition fixed by the implementer from `c1_gates.v1`'s agreement statistic (`c1_gates.py:86-95`) and recorded in the code docstring (open question OQ-3). Known cases: c = (cos phi, sin phi) gives agreement 1.0; c = (cos(-phi), sin(-phi)) with sign=-1 gauge gives 1.0.

## 6. `hwbm_probes`

- `contiguous_folds(n: int, k: int = N_FOLDS) -> list[tuple[ndarray, ndarray]]`: (train_idx, held_idx) with held blocks contiguous and sizes differing by at most 1. Known case: n=10, k=5 gives held blocks [0,1],[2,3],[4,5],[6,7],[8,9].
- `fit_ridge(X: ndarray[n,p], Y: ndarray[n,q], lam: float, std: tuple[ndarray, ndarray]) -> RidgeMap`: standardise by the passed CAL (mean, sd) (population sd, sd<=1e-12 gives scale 1), unpenalised intercept, `W = (Xc^T Xc + lam I)^-1 Xc^T Yc` (the `RidgeProbe._solve` form). Known case: X=[[-1],[1]], Y=[[-1],[1]], lam=1 gives slope 2/3, intercept 0.
- `select_and_fit(X_cal, Y_cal, grid=RIDGE_GRID, k=N_FOLDS) -> RidgeMap`: lam by mean held-fold squared error, ties to the smaller lam; `grid` and `k` are keyword-required (no default beyond the constants). Same standardisation, folds and evaluation rows for every nested comparison (a `FoldPlan` object built once per model is passed to every call: `select_and_fit(X, Y, plan: FoldPlan)`). Known case: noiseless linear Y selects the smallest lam.
- `predict(m: RidgeMap, X) -> ndarray`.
- `project_disk(m: ndarray[n] complex) -> ndarray[n] complex` (clip modulus to 1); `project_simplex(p: ndarray[n,k]) -> ndarray[n,k]` (Euclidean projection onto the simplex); `clip_unit(x)` (to [0,1]). Known cases: 3+4j -> 0.6+0.8j; [0.5,0.5,0.5] -> [1/3,1/3,1/3]; [2,0,0] -> [1,0,0].
- `predictor_sets(cx: dict) -> dict[str, ndarray]`: names `c`, `c_r`, `a_perp`, `c_a_perp`, `c_n` and the Tier-1/Tier-2 compositions `phase`, `phase_r`, `C`, `C_r`, `C_T2`, `C_T2_r`, `C_minus_g` (g=1..7), `C_r_a_perp`, `B_k` (harmonic baselines). Pure column assembly in a fixed order (documented column index map returned alongside). Known case: shapes and column counts for a 3-row toy.
- `rff_features(X_std, omega, b)`: wrapper of `x4f_scores.rbf_features`; the draw `omega, b` comes from `rbf_map(d, n_features, ell, rng)` with `rng = SeedTree(621102).generator(...)` built by the caller (secondary family only). Known case: shape `(n, 1024)` and `sqrt(2/F) cos(0)` at X=0, b=0.

## 7. `hwbm_placebo`

- `placebo_frames(B1: ndarray[128,2], master: int, world_key: str, model_id: str, count: int = 32) -> ndarray[count,128,2]`: G_p standard normal from `SeedTree(master).generator("placebo", "hwbm-v1", world_key, model_id, p)`, p=1..count; Pi_perp = I - B1 (B1^T B1)^-1 B1^T; `Q_p = qr_pos(Pi_perp @ G_p)`; rank check sigma_2/sigma_1 >= 1e-6, else `C1GateFailure("FAIL_TECHNICAL/NUMERICAL", ...)` with no redraw (D§6.4). `master` is the caller-supplied 621103 (the argument has no default). Known cases: columns of every Q_p are orthonormal and satisfy `B1.T @ Q_p = 0` to 1e-12; same arguments give bitwise-equal output; changing `p` changes the frame.
- `placebo_arms(a: ndarray[n,128], a0, B1, c: ndarray[n,2], Q: ndarray[128,2], dose: float) -> dict`: returns `{"plus", "minus": ndarray[n,128], "fallback": ndarray[n] bool}`: `v = Q Q^T (a-a0)`, `delta = dose*||B1 c|| * v/||v||`, `a_pm = a +- delta`; if `||v|| <= 1e-12*||a-a0||`, `v := Q[:,0]` and `fallback=True` (D§6.4). Known cases (d=4): B1 = [e1,e2], Q = [e3,e4], a-a0 = (2,0,3,4), dose 0.1 gives `delta = 0.2*(0,0,0.6,0.8) = (0,0,0.12,0.16)`; a-a0 = (2,0,0,0) gives `delta = 0.2*e3`, fallback True.
- `fallback_rate(fallback_by_p: ndarray[32,n_E] bool) -> float` max over p of the fraction of E using the fallback; `placebo_degenerate(rate) -> bool` True iff rate > 1/1000 (then the intervention family is `INCONCLUSIVE/PLACEBO_DEGENERATE`). Known case: 1 of 1000 rows in one p gives rate 0.001, not degenerate; 2 of 1000 is degenerate.

## 8. `hwbm_ln`

LayerNorm closed form of the final stage (D§6.4, D§11, RC-1). `J` is the centring operator `I - 11^T/128`; `sigma(x) = (mean((Jx)^2) + eps)^(1/2)`.

- `sigma(x: ndarray[n,d], eps: float) -> ndarray[n]`. Known case: x = (1,-1,1,-1), eps 0 gives 1.
- `ln_out(a: ndarray[n,d], gamma, beta, eps) -> ndarray[n,d]` = `gamma * (J a)/sigma(a) + beta` (this is `ln_final_out`). Known cases: gamma=1, beta=0, eps=0, a=(1,-1,1,-1) gives a; scale invariance `ln_out(2a) = ln_out(a)` at eps=0.
- `closed_form_logits(a: ndarray[n,d], WU: ndarray[36,d], gamma, beta, eps) -> ndarray[n,36]` = `ln_out(a) @ WU.T` (independent route; D§6.4 agreement <= 1e-9 relative with `patched_logits` at `resid_post_3`). Known case: WU = I (d=4, 36 replaced by 4 in the test), gamma=1, beta=0, eps=0 gives `Ja/sigma`.
- `softmax(z: ndarray[n,k]) -> ndarray[n,k]` max-shifted. Known case: z=(0,0) gives (0.5,0.5).
- `relative_agreement(x, y) -> float`: `max|x-y| / max(1, max|y|)` (the formula the technical gates use; the implementer records it in the docstring). Known case: identical arrays give 0.
- `annihilating_head(WU, gamma, B1) -> ndarray[36,d]`: `W' = WU (I - Pi_B)`, `Pi_B` the orthogonal projector onto `span(diag(gamma) J B1)` (KI2b; the `nd_decoy.head_edit("DNULL1", ...)` pattern with `Pi_B` replacing `Pi_S`, `nd_decoy.py:63-75`). Known cases: `W' @ (gamma[:,None] * (J @ B1)) = 0` to 1e-12; if the span is empty (B1 = 0) returns `WU`.
- `ln_mediated_logits(Wp, a, a_pm, gamma, beta, eps) -> ndarray[n,36]` = `Wp @ beta + (sigma(a)/sigma(a_pm))[:,None] * ((ln_out(a)-beta) @ Wp.T)` (KI2b closed form). Known case: with `a_pm = a` returns `ln_out(a) @ Wp.T` exactly; with eps = 0 and a_pm = 2a, sigma(a)/sigma(a_pm) = 1/2 and the result equals `Wp @ ln_out(2a)`, which equals `Wp @ ln_out(a)` by scale invariance; the test asserts all three agree to 1e-12 when Wp annihilates nothing (Wp = WU).
- `direct_ln_patch_delta(gamma, J, B1, c, sigma_a, dose) -> ndarray[n,d]` = `dose * gamma * (J B1 c) / sigma_a` (KI2c direction at `ln_final_out`). Known case: with `Wp` from `annihilating_head`, `Wp @ delta = 0` to 1e-12.

## 9. `hwbm_intervention`

Definitions per D§6.4. Row sets are boolean masks on TEST (or VAL) rows.

- `dose_states(a, a0, B1, c, dose: float) -> tuple[ndarray, ndarray]`: **dose is a required positional argument** (no default; the registered value `DOSE=0.1` is passed by the caller). Returns `(a_plus, a_minus) = a +- dose * (c @ B1.T)`; asserts (tol 1e-10) `B1_pinv (a_pm - a0) = (1 +- dose) c`, `a_perp` unchanged, phase unchanged. Known case: d=4, B1=[e1,e2], a0=0, a=(2,0,3,4), dose 0.1 gives `(2.2,0,3,4)` and `(1.8,0,3,4)`; dose 0 gives `a` bitwise (KI6).
- `oracle_reference(b: ndarray[n,144], T, E, s_plus: float, s_minus: float) -> dict`: per row `i_projection` for s=1.1 and 0.9, `q_s = b_s T E`; returns `{"q_plus", "q_minus", "q_nat": ndarray[n,36], "feasible": ndarray[n] bool (both doses)}`. Known case: s=1 reference equals natural q bitwise-equal within 1e-12.
- `eligibility(q_plus, q_nat, q_minus, kappa, feasible) -> ndarray[n] bool`: both doses feasible, `H(q_plus) < H(q_nat) < H(q_minus)`, a unique argmax common to all three, `kappa > TAU0` (D§6.4). Known case: q_plus=(0.7,0.2,0.1), q_nat=(0.6,0.3,0.1), q_minus=(0.5,0.3,0.2) (entropies increasing, common argmax 0) is eligible; swapping q_nat and q_minus is not.
- `coverage(mask) -> float` = mean of mask. Known case: [T,F,F,T] gives 0.5.
- `a_rad(p_plus, p_minus, q_plus, q_minus, mask) -> float`: `sum_E (p_+ - p_-) . d / sum_E ||d||^2`, `d = q_plus - q_minus`; returns `nan` if `sum_E ||d||^2 = 0` (the caller treats it as `INCONCLUSIVE/ORACLE_INELIGIBLE`). Known cases: one row, d=(0.1,-0.1,0), p_+ - p_- = (0.05,-0.05,0) gives 0.5; p_+ - p_- = d gives 1; negated gives -1.
- `entropy_agreement(p_plus, p_nat, p_minus, mask) -> float`: fraction of E with `H(p_+) < H(p_0) < H(p_-)`. Known case: 2 rows, one satisfying and one not, gives 0.5.
- `mode_retention(p_plus, p_nat, p_minus, mask) -> float`: fraction of E with `argmax p_- = argmax p_0 = argmax p_+`. Known case: as above.
- `placebo_effects(p_pl_plus, p_pl_minus, d, mask) -> ndarray[32]`: `A_p` for each placebo on the primary E. `mean_placebo = A.mean()`, `max_placebo = A.max()` (point). Known case: identical placebo outputs to the dose outputs give A_p = A_rad.
- `phase_arm(a, a0, B1, c, dose) -> tuple[ndarray, ndarray]`: rotate c by the angle whose chord equals `dose*|c|` (angle `2*arcsin(dose/2)`), report-only. Known case: dose 0.1, c = (1,0): `c_+ = (cos t, sin t)`, `c_- = (cos t, -sin t)` with `t = 2 arcsin(0.05)`.
- `patched_logits_at(model64, inputs, site, rep, policy, kind) -> ndarray`: thin wrapper around `c2_model.patched_logits` that asserts `rep.shape == (n,128)` and finite, and records the site/kind. Raises `FAIL_TECHNICAL/NUMERICAL` on non-finite output.

## 10. `hwbm_support`

- `fit_support(a_cal_site: ndarray[n,128], w32_cal: ndarray[n]) -> dict`: `c2_code.n2_fit` (status must be `"PASS"` else `INCONCLUSIVE/SUPPORT`). Fitted per model on CAL `resid_post_3` (RC-2); the secondary site fits its own on CAL `ln_final_out`.
- `arm_fraction(fit, w32, states: ndarray[n,128], mask) -> float`: `c1_gates.frac_beyond(dm(states[mask], w32[mask], fit), fit["q99"])`. Known case: states equal to a class mean give distance 0 and fraction 0.
- `support_gate(fit, w32, nat: ndarray, arms: dict[str, ndarray], mask) -> dict`: `F_D` = natural fraction on E; `cap = max(1/20, F_D + 1/50)` in exact `Fraction`s; per-arm `ok = F_arm <= cap` (dose arms `a_plus`, `a_minus`, 64 placebo arms, two phase arms). Returns `{"F_D", "cap", "arms": {name: {"F", "ok"}}, "dose_ok": bool, "placebo_unsupported": [names], "status": "PASS"|"INCONCLUSIVE/SUPPORT"}`; a failing dose arm sets the status, failing placebo arms are only listed (no selection). Known cases: F_D = 0 gives cap 0.05; F_D = 0.04 gives 0.06; a dose arm at 0.07 with F_D = 0.04 fails.

## 11. `hwbm_estimands`

All losses use paired rows; `V_Y` = CAL variance (trace for vectors); `V_Y < 1e-10` marks the target UNIDENTIFIABLE (estimand not computed; the dependent outcomes become INCONCLUSIVE) (D§6).

- `row_loss(Y: ndarray[n,k], F: ndarray[n,k]) -> ndarray[n]` = `sum_j (Y-F)^2` per row. `loss(Y, F) = row_loss.mean()`. Known case: Y=(1,2), F=(0,0) gives 5.
- `variance_norm(Y_cal) -> float` = trace of the population covariance (`ddof=0`); raises `ValueError` for non-2-D. Known case: Y_cal = [[0],[2]] gives 1.0.
- `increment(l_base: ndarray[n], l_full: ndarray[n], V: float) -> ndarray[n]` = `(l_base - l_full)/V` per row; the estimand is its mean. Known case: l_base = 1, l_full = 0.5, V = 1 gives 0.5 per row.
- `ESTIMANDS: dict[str, EstimandSpec]` the data table defining all 28 per-model statistics (name, family, kind in {`normalised_loss`, `increment`, `ratio`, `fraction`}, target, base predictor set, full predictor set, direction of the decision bound). Entries (D§6): `E1` (target mu1, map `D`), `E_prec` (target eta, map `D_eta`), `dE = E_prec - E1`, `G_R` (target kappa; phase vs phase+r), `G_RC` (C vs C+r), `G_RC_T2` (C+T2 vs C+T2+r), `G_perp_R` (C+r vs C+r+a_perp, kappa), `G_perp_pi` (c vs c+a_perp, target pi_b), `G_c_pi` (a_perp vs a_perp+c, pi_b), `G_{k,S}`, `G_{k,N}`, `G_{k,perp}` for k=2,3 (target mu_k, baseline `B_k` vs `B_k+X`, X in {c, n, a_perp}), `I_C` (target r; phase vs C), `I_g` g=1..7 (target r; C minus group g vs C), `A_rad`, `A_rad_minus_placebo`, `entropy_agreement`, `mode_retention`, `coverage`. The family labels are `representation` {E1,E_prec,dE,G_R,G_RC,G_RC_T2}, `confound` {I_C,I_1..I_7}, `nontriviality` {G_perp_R,G_perp_pi,G_c_pi}, `harmonic2`, `harmonic3`, `intervention` {A_rad, A_rad_minus_placebo, entropy_agreement, mode_retention, coverage} (28 statistics per model, 252 over nine models). Known case: `len(ESTIMANDS) == 28`, family sizes 6, 8, 3, 3, 3, 5.
- `row_arrays(model_frozen, test_rows) -> dict[str, ndarray[n_rows]]`: the per-row arrays from which every statistic is a function of means (loss arrays for the increments and E1/E_prec; for the intervention statistics, the row-level numerators `(p_+ - p_-).d`, denominators `||d||^2`, indicator arrays and the eligibility mask). Key naming `"<stat>.num"`, `"<stat>.den"` for ratios; all other statistics are `"<stat>"` (the mean is the estimate). Raises `FAIL_TECHNICAL/NUMERICAL` on non-finite entries.
- `theta_from_rows(rows: dict[str, ndarray], V: dict[str, float], idx: ndarray | None) -> ndarray[28]` (`idx=None` means all rows; no defaults): evaluates the 28 statistics for the (possibly resampled, `idx`) rows in the fixed order of `ESTIMANDS`; ratio statistics `A_rad = sum num / sum den` over the resampled eligible rows (jointly, D§6.4); `dE = E_prec - E1`; `A_rad_minus_placebo = A_rad - mean_p A_p`. Known cases: constant losses [1]*4 / [0.5]*4 with V=1 give `G` = 0.5; for the ratio, num=[0.01, 0.0], den=[0.02, 0.0] gives 0.5 and the same value on idx = [0] but not defined on idx = [1] (returns nan).

## 12. `hwbm_inference`

- `index_stream(n: int, draws: int, rng: np.random.Generator) -> Iterator[ndarray[n]]`: yields `rng.integers(0, n, size=n)` per draw (the `c1_means.bootstrap_means` idiom, `c1_means.py:37-40`); the caller creates `rng = SeedTree(master).generator("boot", scope, world_key)` so the three models of a world share indices and worlds use independent streams. Known case: two calls with equal generators yield equal sequences; `n=1` yields zeros.
- `bootstrap_theta(stat_fn: Callable[[ndarray], ndarray[J]], n: int, draws: int, rng) -> ndarray[draws, J]`: stacks `stat_fn(idx)` per draw. Known case: `stat_fn = lambda idx: np.array([data[idx].mean()])` for data [0,1] has sd about `0.5/sqrt(2)` for large draws; draws=1 returns shape (1,J).
- `simultaneous_bounds(theta_hat: ndarray[J], boot: ndarray[B,J], eps: ndarray[J], *, alpha: float) -> dict`: `se_j` = bootstrap sd (ddof=1); `T = (boot - theta_hat)/se`; `c_alpha` = 0.95 quantile (`inverted_cdf`) of `max_j |T_j^b|` over the non-excluded coordinates; interval `theta_hat_j +- (c_alpha*se_j + eps_j)` (D§7.1); coordinates with `se_j < 1e-12` are excluded from the max, get `theta_hat +- eps_j` and `flag="SE_ZERO"`. Returns `{"se","c_alpha","lower","upper","flag"}`. `alpha` is keyword-required. Known cases: J=1, boot = theta_hat + {-1, 0, 1} repeated, eps = 0 gives, for J=1 and eps=0, a half-width equal to `c_alpha*se`, which equals the 0.95 `inverted_cdf` quantile of `|boot - hat|` exactly (T is that quantity divided by se); a zero-variance coordinate gets flag SE_ZERO and half-width eps.
- `centred_val_report(boot_val: ndarray[B_v,J], theta_hat_val: ndarray[J]) -> dict`: **sealed-aware**: returns only `se_V` (bootstrap sd) and `c_alpha_V` (0.95 quantile of `max_j |theta_b - hat|/se_V`), never `theta_hat` (D§7.3). Known case: output has exactly the keys `{"se_V","c_alpha_V","zero_se"}`; no key contains the estimate.
- `projected_halfwidth(se_V, c_alpha_V, eps, N) -> ndarray`: `c_alpha_V * se_V * sqrt(4096/N) + eps`. Known case: se_V=0.01, c=3, eps=0, N=16384 gives 0.015.
- `projected_power(delta, eps, se_V, c_alpha_V, N) -> ndarray`: `Phi((delta - eps)/se(N) - c_alpha_V)` with `se(N) = se_V*sqrt(4096/N)`; if `delta <= eps` returns 0 ("precision fails"); statistics with `se_V < 1e-12` return 1 and are flagged. Known cases: delta - eps = se(N)*c_alpha_V gives 0.5; delta - eps = se(N)*(c_alpha_V + 0.8416212335729143) gives 0.80.
- `rung_rule(families: dict[str, list[str]], se_V, c_alpha_V, eps, delta, M_margin, excluded=()) -> dict`: for N in `TEST_RUNGS` a family passes iff every statistic has power >= 0.80 and half-width <= `M` (increments, dE) or `<= delta_j` (others); `N_f` = smallest passing rung else `"UNDERPOWERED"`, or `"NOT_APPLICABLE"` when every name of the family is in `excluded` (job 0309 F-8: statistics disabled by the O gates of their world carry no claim; they leave the family's power and N*, stay in Theta); `N_star = max N_f` over qualified families or `None` (draw no TEST rows). Returns `{"N_f": {...}, "N_star": int|None, "per_stat": {...}}`. Known cases: all families passing at 8192 gives `N_star = 8192`; one family passing only at 32768 and the rest at 8192 gives 32768; no family passing gives `None`; a failed family stays reported.
- `write_sealed_hwbm(out: Path, payload: dict) -> str`: exclusive create of `SEALED_VALIDATION.json` (`hwbm-store`), written through `k4b_stats.write_sealed`-compatible semantics (mode `"x"`, sort keys, protocol sha). It accepts the VAL signed means/effects/model comparisons and returns the file sha256; a second call raises `FileExistsError`. Known case: second write fails; file absent from the unsealed report (`check_unsealed` passes on the unsealed report and refuses a report containing any sealed key).
- `open_sealed(out: Path, endpoint_done: bool) -> dict`: refuses (`C1GateFailure("INVALID", ...)`) unless `endpoint_done` is True; writes `SEALED_OPENED.json` (exclusive) and returns `{"sealed_sha256", "opened_sha256"}`. Both appear in STAGE_COMPLETE (D§3). Known case: `open_sealed(..., False)` raises; `True` creates the marker once.
- `num_cert_bounds(...)`: the NUM-CERT bound set `eps_j` per Theta statistic (D§8 NUM-CERT): `eps_for(stat_name, ctx) -> float` returning the certified bound or raising `INCONCLUSIVE/NUMERICAL` for the statistic's family when none can be certified. The bound table is a data file `tools/hwbm/num_cert.json` produced by the J-B1 job, read here by name; values are never invented in code.

## 13. `hwbm_decide`

Pure classifiers over statistic records; no I/O.

- `Interval = {"estimate","lower","upper"}` dicts keyed by statistic name; a model record `stats[model_id][name]`.
- `form_preference(stats, o4_ok: bool, M) -> str`: `PRECISION_PREFERRED` if upper(dE) < -M; `MOMENT_PREFERRED` if lower(dE) > M; else `FORM_UNRESOLVED`; `o4_ok` False returns `PARAMETERIZATION_UNRESOLVED`. Known cases: dE in [-0.05,-0.02] with M=0.01 gives PRECISION_PREFERRED; dE in [0.02,0.05] gives MOMENT_PREFERRED; [-0.005, 0.005] gives FORM_UNRESOLVED.
- `classify_model(stats, gates, o_gates, margins) -> dict`: implements the D§13 per-model vector: `form`, `moment_compatible`, `precision_parameter_compatible`, `radial_belief_information`, `angle_only_within_margin`, `confound_associated_radius` (with `groups`), `few_harmonics` (`where` in {carrier, nearby, complement}), `first_moment_only`, qualifiers `certainty_elsewhere`, `carrier_unique`, `complement_adds`, `specific`, `radial_concentration_response` (with named failure causes aligned-small, placebo-unspecific, entropy-inconsistent, mode-unstable, reversed, underpowered, unavailable), `positive_below_margin` list, `summary_class`. `gates` carries the CFID/SUP/LRN/O-2..O-6 pass flags per D§8.1 scope. Known cases (M=0.01): lower G_RC = 0.02, lower G_R = 0.02, upper E1 = 0.08, CFID true gives `moment_compatible` True; upper G_RC = 0.005 and upper G_R = 0.005, O-2 and O-3 passed gives `angle_only_within_margin`; lower I_g = 0.03 for g=3 and upper G_RC = 0.008 gives `confound_associated_radius` with groups [3]; lower G_RC = 0.004, upper G_RC = 0.03 gives `positive_below_margin` or unresolved but never a positive class; precedence: an INVALID or FAIL_TECHNICAL gate suppresses the scientific vector.
- `apply_precedence(gate_outcomes: list[str]) -> str`: the first outcome in the D§13 precedence list. Known case: `["INCONCLUSIVE/SUPPORT", "FAIL_TECHNICAL/IDENTITY"]` gives `FAIL_TECHNICAL/IDENTITY`.
- `failure_scope(failure: str, model, world) -> set[str]`: affected scope per the D§8.1 table (`"all"`, `"world:<tag>"`, `"model:<id>"`, `"family:<name>"`). Known cases: `S0` -> all; `H1` -> that world; `NOT_LEARNED` -> that model; `O-4` -> `family:form`.
- `world_claim(per_model: list[dict], key: str) -> dict`: 3/3 same entry gives `claim`, 2/3 gives `MAJORITY_IN_WORLD`, otherwise none; failed models stay in the denominator. Known case: entries [A, A, FAILED] gives MAJORITY_IN_WORLD, not a claim.
- `cross_world(world_claims: dict[str, dict], key: str) -> dict`: "in all three tested worlds" needs 3/3 worlds; "in w* and one other world" is an annotation; never "universal". Known case: [claim, claim, none] gives annotation only.
- `causal_sentence(coverage_lower: float, coverage_point: float) -> str`: the tier label ("high-coverage conditional causal licence" if lower >= 0.80, "low-coverage conditional causal licence" if 0.20 <= lower < 0.80, else none) plus the mandatory eligibility sentence "This estimate applies only to histories satisfying the registered oracle eligibility conditions; eligible coverage was ... . No effect is established on excluded histories." Known case: 0.85 gives high, 0.50 gives low, 0.10 gives None.
- `oracle_gates(o_stats, margins) -> dict`: evaluates O-2..O-6 pass flags and licence tier from stage-O statistics (D§9): lower bounds `Omega_2 > 2M`, `Omega_3 > 2M`, `S_1,S_2,S_3 > 2M`, `H_k > 2M and h_k <= M`, `Delta > 1e-10` with the coverage tiers. Known case: all lowers = 0.03, M = 0.01 passes O-2, O-3; lower Omega_2 = 0.015 fails (needs > 0.02).

## 14. `hwbm_known`

Deterministic synthetic fixtures; no real roots; each builder takes an explicit `rng`.

- `PlantedModel`: attributes `W_U, gamma, beta, eps, B1, a0` and methods `activations3(inputs) -> dict`, `patched_logits(inputs, site, rep)` mirroring `c2_model` (including a real LayerNorm and unembed); `PlantedChart` with `extend(rows) -> phase`.
- `make_ks(case: str, rng, n: int) -> KnownCase` for case in `KS1..KS10`, `make_ki(case, rng, n)` for `KI1, KI2a, KI2b, KI2c, KI2d, KI3, KI4, KI5, KI6`, and `make_kp()` for `KP1`. `KnownCase` carries `rows`, `expected` (the required outcome string from D§11), `statistics` (the pure estimand inputs) and a `tolerance` dict.
- `run_known_case(kc: KnownCase) -> dict`: runs the production pipeline functions on the fixture and returns `{"observed", "expected", "pass": bool}`. Hand-checkable expectations (D§11 table): KS1 `ANGLE_ONLY_WITHIN_MARGIN`; KS2 `MOMENT_COMPATIBLE`; KS3 `PRECISION_PARAMETER_COMPATIBLE` separated from KS2; KS4 `FEW_HARMONICS` (nearby); KS5 `CONFOUND_ASSOCIATED_RADIUS` naming the frequency group; KS6 `ANGLE_ONLY` plus `CERTAINTY_ELSEWHERE`; KS7 no mu2 licence; KS8 zero rule applied and no angle claim; KS9 `UNDERPOWERED`; KS10 `SPECIFICITY_NOT_ESTABLISHED`; KI1 `RADIAL_CONCENTRATION_RESPONSE` with mode kept; KI2a `|A_rad| <= 1e-12`; KI2b response equals `ln_mediated_logits` within 1e-9 relative; KI2c `|A_rad| <= 1e-12`; KI2d `A_rad` equals its closed-form value and is not 0; KI3 no radial specificity; KI4 upper `A_rad` < 0; KI5 attenuation equals the closed form; KI6 `s=1` logits bitwise natural; KP1 fallback and rank check behave as D§6.4. Any failure raises `C1GateFailure("FAIL_TECHNICAL/KNOWN_CASE", name)`.
- KC-R on real activations: `kc_r(model64, basis, B1, rows, policy) -> dict` with `KR1` (head `annihilating_head`, patched response equals the LayerNorm-mediated closed form within 1e-9 relative at `resid_post_3`), `KR2` (same head at `ln_final_out`, response within 1e-12 of natural), `KR3` (SHA-phase decoy carrier fitted on `k4b_scores.sha_phase` must not give lower `G_RC > M`; value goes to the sealed file, only pass/fail unsealed). Known case: not hand-checkable on real models; the synthetic twin (`PlantedModel`) is asserted by tests.

## 15. `hwbm_registry`

- `own_draw(path: str|Path) -> bool`: `True` for paths of the form `.../hwbm-store/worlds/<w>/stages/S3|S7/HIST_*.npz` (HWBM's own E1/E2 draws; copy of the `hwsg_config._own_draw` pattern). Known cases: `X:/.../hwbm-store/worlds/lo/stages/S3/HIST_cal_0.npz` True; `.../hwsg-store/worlds/lo/stages/S3/HIST_cal_0.npz` False; a `.json` file False.
- `certificate_inv(inv: dict) -> dict`: drops own-draw `history_files`/`history_shapes` from the `hwbm-store` row (the `hwsg_config.certificate_inv` pattern, `hwsg_config.py:178-188`). Known case: an inventory with one own-draw file and one other loses exactly the own-draw entry.
- `inventory_table(root: Path) -> dict`: the frozen table of every top-level folder of the root and of `topo-scratch` (covered by name; unknown folder raises `C1GateFailure("INCONCLUSIVE/REGISTRY_INCOMPLETE", ...)`, fail closed). The table is a data file `tools/hwbm/registry_inventory.json` fixed at freeze; HWSUS paths are "absent-expected" and cause failure if present.
- `hwbm_sources(root, scratch, worlds) -> dict`: the `sources_fn` override mapping for `hwsg_registry.build`: includes `hwsg-store` via `hwbm_hwsg_source.source_hwsg_store` (job 0309 F-1: hwsg-store has no obligation file; per-world TRAIN ObservationSets, every `HIST_*.npz` under `stages/S3|S7` at any depth through the token reader, the study's own `registry/*_digests.npz` with `K-REG2_digests.npz` required, an explicit frozen name rule for the non-history arrays, every other array `other` = fail closed; checkpoints are never opened), `hwsu-store` and `hwsd-store` via obligations or frozen readers, `X:/Downloads/topo-archive/`, and the own-draw projection. Unresolved store gives `REGISTRY_INCOMPLETE`.
- `build_registry(version: str, out_dir, root, scratch, worlds, extra=None) -> dict`: calls `hwsg_registry.build(version, out_dir, root=root, scratch=scratch, worlds=worlds, extra=extra, sources_fn=hwbm_sources)`; `version` in {`REHEARSAL`, `K-REG1`, `K-REG2`} as `hwsg_registry.REG["versions"]`. Never opens `sealed/`, `payload.npz`, `state.pt`.
- `separation(reg, tables_by_world: dict) -> dict`: `hwsg_registry.separation_g` plus the within-HWBM disjointness of oracle-fit, oracle-feas, cal, val, (test) (H2, H2F, O-8): collision returns `FAIL_TECHNICAL/LINEAGE`; no rejection redraw. Known case: two tables sharing one ID give a nonzero collision count.
- `namespace_search(tree_root: Path, tokens: Iterable[str], exclude: Iterable[str]) -> list[dict]`: whole-token search of `tools`, `src`, `tests` (excluding the forbidden public-summary paths and `.git`), each hit `{"path","line","token"}`; the freeze stops on any collision with `MASTERS` values or `hwsus_forbidden` tokens. Known case: a temp tree with `621101` in a comment returns one hit; `1621101` (not a whole token) returns none; an excluded path is never opened.

## 16. `hwbm_meter` (versioned adapter, RC-10)

Purpose: preserve a finite per-attempt CPU bound and the 16 GiB output cap through the inherited K4b binding, which otherwise rewrites `--max-cpu` to `inf` (`k4b_meter_bind.py:77-92`) and sets a 4 GiB cap (`k4b_meter_bind.py:40-41`).

```
ADAPTER_VERSION = "hwbm-meter-1"
OUTPUT_CAP = 16 * 1024**3          # asserted equal to hwbm_config.OUTPUT_CAP
STORE_TEMP = "X:/Downloads/projects/topo-pilot/hwbm-store"   # job temp lives under it (OQ-4)
```

- `rewrite_argv(argv: list[str], max_cpu: float) -> list[str]`: removes every `--max-cpu`/`--max-wall` token (both `--flag value` and `--flag=value` forms) from the meter argv and inserts `--max-cpu <repr(max_cpu)> --max-wall inf` before the first `--`, or appends them if there is none; `max_cpu` must be finite and > 0 (`ValueError` otherwise; `inf`, `nan`, `0`, negative refused). Known cases: `["--label","x","--max-cpu","600","--","python","j.py"]` with `max_cpu=5000.0` gives `["--label","x","--max-cpu","5000.0","--max-wall","inf","--","python","j.py"]`; `"--max-cpu=inf"` is removed; two inherited flags are both removed.
- `watchdog_for(stage: str, n_star: int | None = None, world_count: int = 1) -> float`: the D§14 per-attempt bounds `{J-B1: 5000, O: 12000, J-B2: 7500, KC: 12000, ID+REG1: 2500, E1: 15000 (per world), REL: 2500, E2: 7500 * N*/8192 (per world), export: 1000}`; unknown stage raises `ValueError`. For E1 and E2 the launch bound is the per-world value times `world_count`, the number of worlds in the launch (job 0290; default 1; other stages ignore it; a non-positive or non-integer count raises `ValueError`). `n_star` is required for E2 and must be one of `TEST_RUNGS`. Known cases: `watchdog_for("E2", 16384) == 15000.0`; `watchdog_for("E2", 8192) == 7500.0`; `watchdog_for("O") == 12000.0`.
- `bind(job_id, task_sha256, out, worker_session, max_cpu: float) -> dict`: calls `k4b_meter_bind.bind(...)` then **re-sets** `meter.OUTPUT_CAP = OUTPUT_CAP` and returns `{"adapter": ADAPTER_VERSION, "max_cpu": max_cpu, "output_cap": meter.OUTPUT_CAP, "memory_cap": winjob.MEMORY_CAP, "cap_s": meter.CAP_S}` (the effective values for the stage record). Known case: after `bind`, `meter.OUTPUT_CAP == 16*1024**3` and `meter.CAP_S == inf` (cumulative cap stays a reporting line, D§14).
- `effective_args(argv: list[str], max_cpu: float) -> argparse.Namespace`: parses the rewritten argv with `meter.parse` semantics and returns `args` (so a test can assert `args.max_cpu == max_cpu` and `args.max_wall == inf`). Known case: as above.
- `classify_stop(reason: str, state: str) -> str`: delegates to `k4b_meter_bind.classify_stop`, plus `"per-run CPU limit"` (the `meter.limit_reason` text, `meter.py:85`) mapped to `"VOID/WATCHDOG"` (attempt void, rerun with GATES/STAGES suffixes on the same seeds, D§14). Known cases: reason `"per-run CPU limit 5000.0"` gives `"VOID/WATCHDOG"`; `"output cap 17179869184 bytes"` gives `"INCONCLUSIVE/RESOURCE"`.
- `make_limiter(op_marker, disk=..., legacy=None, clock=time.time)`: `k4b_meter_bind.make_limiter` unchanged, installed by `main`.
- `main() -> int`: the HWBM launcher entry (`--release`, `--kind`, `--task-sha256`, `--session`, `--max-cpu`); verifies the release as `k4b_meter_bind.main` does, binds, installs the limiter, sets `os.environ` from `child_env`, rewrites `sys.argv` through `rewrite_argv(argv, max_cpu)`, and calls `meter.main()`. Missing `--max-cpu` returns exit code 2 (no silent `inf`).

**Launcher-level tests the adapter must pass (test author B; they run the actual launcher entry, never mocks of `rewrite_argv` alone):**
1. *Effective arguments.* Invoke `hwbm_meter.main` with a fake release in a scratch store and a trivial child (`python -c pass` written as a script file); capture the parsed `args` through the `meter.main` hook: `args.max_cpu == requested`, `args.max_wall == inf`, finite.
2. *Inherited rewrite is not used.* A direct call to `k4b_meter_bind.rewrite_argv` on the same argv yields `inf`; the HWBM launcher yields the finite value (guards against regression to the inherited path).
3. *Effective output cap.* After `bind`, read `meter.OUTPUT_CAP == 16 GiB` at the time `meter.limit_reason` is evaluated (not only at `bind`'s return); a fake output directory larger than 4 GiB (sparse file) but under 16 GiB does not trigger the stop; larger than 16 GiB does (use a stubbed `output_bytes`).
4. *Process-tree watchdog.* A planted runaway child (busy loop that spawns a grandchild) with `max_cpu` of a few seconds is terminated with its whole tree; the ledger entry records CPU and the reason `"per-run CPU limit"`; `classify_stop` returns `VOID/WATCHDOG`; no `STAGE_COMPLETE` is written (D§10 scenario 11).
5. *Missing bound refused.* Launcher without `--max-cpu`, with `inf`, or with `0` exits non-zero before any child starts.
6. *Disk and memory.* `disk_reason` with a stubbed `shutil.disk_usage` (C: < 2 GB, X: < 30 GB) stops; `winjob.MEMORY_CAP == 12 GiB` after `bind`.
7. *Lock identity.* `RUN.lock` with a different worker session returns code 3 (inherited behaviour unchanged).

## 17. `hwbm_jobs`

Stage drivers; each is one metered stage (D§14). All take a `StageContext` frozen dataclass: `job_id: str`, `stage: str` (one of `JB1, O, JB2, KC, ID_REG1, E1, REL, E2, EXPORT`), `store: Path` (`hwbm-store`), `release: dict`, `worker_session: str`, `dry: bool`, `attempt_suffix: str` (`""`, `"GATES"`, `"STAGES"`), `policy: LogitPolicy`, `ledger_label: str` (unique per rerun; `hwsb_ledger_add` sums a label across jobs), `max_cpu: float`.

- `run_stage(ctx: StageContext) -> dict`: dispatches to `stage_*`, writes one `gates.jsonl` line per gate and `STAGE_COMPLETE.json` atomically (temp + `os.replace`); on `C1GateFailure` writes the failure record, never `STAGE_COMPLETE`. Never reads sealed values before END.
- `stage_O(ctx)`, `stage_E1(ctx, worlds: tuple[str, ...])` (worlds serial), `stage_REL(ctx)`, `stage_E2(ctx, n_star: int)`, `stage_export(ctx)`; `stage_JB1`, `stage_JB2`, `stage_KC`, `stage_ID_REG1` call the suites/registry. Gate order per D§8 table; failure scope per D§8.1 (`hwbm_decide.failure_scope`).
- `main(argv: list[str]) -> int` CLI: `--stage`, `--job`, `--release`, `--world`, `--dry`, `--suffix`, `--n-star`; no defaults for `--release` and `--job`.
- Roles and streams (explicit): `data_generator(split, world_key, role, block) = SeedTree(MASTERS["hist"]).generator("data", SCOPE, world_key, role, block)` is passed into `hwsc_data.sample_block_c` via the `block_generator` convention.

Known cases: `run_stage` on the dry synthetic fixture for `O` produces `gates.jsonl` with gates O-0, O-1, ..., O-8 in order and a STAGE_COMPLETE whose `cpu_s` is a float; a forced failure at H2 produces a failure record and no STAGE_COMPLETE.

## 18. `hwbm_dry`

- `run_dry(job_id: str, scenario: int | str, scratch_root: Path, rng_master: int) -> dict`: scenario in 1..11 or `"all"`; the master must equal `MASTERS["dry"] = 621191` (refuses otherwise); creates `X:/Downloads/topo-scratch/hwbm-dry-<job>/` before REG1, inventories it, and runs the actual stage driver on a small cylinder process with planted models and a planted chart; no real root read or written; unique ledger labels; failed scenarios get no release token.
- Scenario table (D§10), expected computed (never planted) outcome:

| # | Scenario | Expected |
|---|---|---|
| 1 | moment code with radial readout use | `MOMENT_COMPATIBLE` + `RADIAL_CONCENTRATION_RESPONSE` |
| 2 | angle-only, adequate power | `ANGLE_ONLY_WITHIN_MARGIN` |
| 3 | confound radius | `CONFOUND_ASSOCIATED_RADIUS` |
| 4 | added mu2 | `FEW_HARMONICS` |
| 5 | oracle-infeasible stop | stop at O |
| 6 | VAL precision failure | `UNDERPOWERED` |
| 7 | unlisted scratch file | `INCONCLUSIVE/REGISTRY_INCOMPLETE`, rerun with GATES/STAGES suffixes restores and passes |
| 8 | marker race, output cap, basetemp containment | contained |
| 9 | O-4 failure | `PARAMETERIZATION_UNRESOLVED`, other families continue |
| 10 | dose arm outside N2 support | intervention `INCONCLUSIVE/SUPPORT`, representation continues |
| 11 | watchdog stop of a planted runaway | attempt void, rerun with suffixes |

Known case: `run_dry(..., scenario=5, ...)["outcome"] == "ORACLE_INFEASIBLE_STOP"` and no E1 gate record exists.

## 19. Data schemas (JSON; field names and types)

All JSON is UTF-8 without BOM, `sort_keys`, written atomically; `null` allowed only where marked `| null`. Hex digests are lowercase 64-char sha256.

**Gate record** (one line of `gates.jsonl`):
```
{"gate": str,                       # S0, PF, NUM-CERT, DRY, O-0..O-8, KC, G0, H1, REG1, H2, ORC, LRN, CF, CR, CFID, KC-R, SUP, P1, REL, H2F, T-PRE, END
 "job": str, "stage": str, "attempt_suffix": str,
 "world": str|null, "model": str|null,
 "status": "PASS"|"FAIL"|"SKIPPED",
 "outcome": str|null,               # e.g. "FAIL_TECHNICAL/LINEAGE" (D§13 precedence vocabulary)
 "scope": "all"|"world"|"model"|"family",
 "values": object,                  # unsealed numerical diagnostics only
 "inputs_sha256": {str: str},
 "cpu_s": number, "ts_utc": str}
```

**Statistic record** (one element of `stats.json`, 28 per model):
```
{"name": str, "family": "representation"|"confound"|"nontriviality"|"harmonic2"|"harmonic3"|"intervention",
 "world": str, "model": str, "n_hist": int,
 "estimate": number|null, "se": number|null, "half_width": number|null,
 "lower": number|null, "upper": number|null, "eps": number,
 "flag": "SE_ZERO"|"UNIDENTIFIABLE"|"NUM_UNCERTIFIED"|null,
 "margin": number|null, "decision": "ABOVE"|"BELOW"|"UNRESOLVED"|"NA"}
```

**Per-model outcome record** (D§13; `outcome_<model>.json`):
```
{"world": str, "model": str,
 "gate_outcome": str|null,                  # highest-precedence non-scientific outcome, or null
 "form": "PRECISION_PREFERRED"|"MOMENT_PREFERRED"|"FORM_UNRESOLVED"|"PARAMETERIZATION_UNRESOLVED",
 "flags": {"moment_compatible": bool, "precision_parameter_compatible": bool,
           "radial_belief_information": bool, "angle_only_within_margin": bool,
           "confound_associated_radius": bool, "few_harmonics": bool,
           "radius_size_not_separable": bool,        # amendment 1 A2
           "first_moment_only_within_tested_family": bool,
           "certainty_elsewhere": bool, "carrier_unique": bool, "complement_adds": bool,
           "specific": bool, "radial_concentration_response": bool},
 "groups": [int],                           # Tier-1 groups named by CONFOUND_ASSOCIATED_RADIUS
 "harmonics_where": "carrier"|"nearby"|"complement"|null,
 "response_failure_causes": [str],
 "positive_below_margin": [str],
 "licence_tier": "high-coverage"|"low-coverage"|null, "coverage": number|null,
 "summary_class": str,                      # adds RADIUS_SIZE_NOT_SEPARABLE after FEW_HARMONICS
 # E2 (job 0315 H-1), written before the sealed file is opened, never in STAGE_COMPLETE:
 "stats": {name: {"estimate", "lower", "upper"}}, "eps": {name: number}, "c_alpha": number,
 "zero_se": [name], "n_test": int, "numerical_families": [str],
 "max_placebo": number, "degenerate": bool, "sup": status, "disabled": [family],
 "disabled_causes": {family: status}, "fallback_rate": number,   # job 0316 J-4: what the decision used
 "report_only": {"G_RC_no_norms"|"G_RC_complement_norm"|"R2_norms": {"value", "lower", "upper",
                 "interval": "marginal, not simultaneous"}} | {"error": str}}
A model E1 did not reach has {"failed": true, "cause": status, "world", "model", "flags": all false}
and counts as FAILED in `stage_export`'s world claims (D 8.1); so does each model of a world that failed in E2 (cause = the world's status, J-5). `stage_export` reads only a finished E2: STAGE_COMPLETE.json must exist and list every outcome file with its sha256, else INCONCLUSIVE/AUTHORITY (J-1). E2 records are Python json: they can hold NaN and Infinity tokens. `licence_tier` is the oracle stage's O-6 tier; a report takes the licence from the flag and the endpoint's lower bound (`stats.coverage.lower`), not from `licence_tier`.
```

**World and cross-world record:** `{"world": str, "claims": {str: "CLAIM"|"MAJORITY_IN_WORLD"|"NONE"}, "denominator": 3, "failed_models": [str]}`; `{"cross": {str: "ALL_THREE_WORLDS"|"WSTAR_AND_ONE"|"NONE"}}`.

**P1 record** (unsealed `p1.json`): `{"world": str, "se_V": {stat: number}, "c_alpha_V": number, "zero_se": [str], "rung": {family: 8192|16384|32768|"UNDERPOWERED"}, "N_star": int|null, "excluded": [str]}` (E1 writes `N_f` for `rung` and the excluded statistic names; E2 reads it through `hwbm_inference.load_p1` with release key `e1_suffix`, checks its sha256 against the E1 stage record, and passes every `UNDERPOWERED` or `INCONCLUSIVE/NUMERICAL` family in `gates["disabled"]` with `gates["disabled_causes"]`); **never** an estimate (checked by `check_unsealed`). Job 0315 adds `reached` (["tag:model"]) and `not_reached` ({"tag:model": status}, from `world_failures` and LRN); E2 draws no TEST rows for a key outside `reached`, fails INCONCLUSIVE/AUTHORITY on an outcome for one, and outside dry needs `reached` and a string release key `e1_suffix`. `stage_export` reads E2's directory through the release key `e2_suffix` ("" allowed; required in `STAGE_KEYS["EXPORT"]`) and fails INCONCLUSIVE/AUTHORITY with no outcome files. Claim keys: moment_compatible, angle_only_within_margin, radial_concentration_response, radius_size_not_separable.

**Report-only statistics (amendment 1 A1; `hwbm_reportonly`)**: G_{R|C, no norms} (group 6 removed from C), G_{R|C, complement norm} (group 6 reduced to the complement norm, column 2), R2_norms (OLS of r on group 6, CAL fit, TEST score, SST about the TEST mean). Endpoint only (`run_pipeline(report_only=True)`), on the endpoint's own bootstrap draws, marginal intervals, none in Theta, `STAT_ORDER`, c_alpha, P1, N* or a licence; any failure is recorded as `{"error": repr}` and the primary path is unchanged. **A2**: `radius_size_not_separable` = CFID and representation family live and lower G_R > M and lower G_RC finite and not > M; group 6 is then dropped from `groups` (the norms contain the radius), so CONFOUND_ASSOCIATED_RADIUS holds only with another named group.

**Sealed payload** (`SEALED_VALIDATION.json`): `{"protocol_sha256": str, "means": {stat: number}, "signed_effects": {stat: number}, "model_comparisons": {str: number}}`; written once, exclusive.

**Stage record** (`STAGE_COMPLETE.json`):
```
{"job": str, "stage": str, "attempt_suffix": str, "protocol_sha256": str, "freeze_sha256": str,
 "code_head": str, "worker_session": str, "release_sha256": str|null,
 "gates": [str], "outputs": {relpath: sha256}, "cpu_s": number,
 "meter": {"adapter": str, "max_cpu": number, "output_cap": int, "memory_cap": int},
 "n_star": int|null,
 "sealed_sha256": str|null, "opened_sha256": str|null,      # E2 only: both present at END
 "started_utc": str, "ended_utc": str}
```

**Failure record** (`FAILURE.json`, no STAGE_COMPLETE): `{"job","stage","gate","status","reason","scope","cpu_s","ts_utc"}`. **Watchdog void record:** `{"job","stage","attempt_suffix","cpu_s","reason","status":"VOID/WATCHDOG"}`.

**Registry manifest additions:** the `hwsg_registry.build` manifest plus `{"hwbm_inventory_sha256": str, "namespace_search": [{"path","line","token"}], "own_draw_projection": [str]}`.

## 20. Gates (D§8) as testable predicates

| Gate | Function (module) | Input | Pass predicate |
|---|---|---|---|
| S0 | `hwbm_jobs.gate_s0(freeze, request)` | sha256s and protected-path diff | exact equality; diff only under `tools/hwbm`, `tests/hwbm`, `docs/code_index` |
| PF | `hwbm_jobs.gate_pf(paths)` | file sizes, basetemps | every file <= 400 lines; basetemp outside root with a `test_hwbm-*` component |
| NUM-CERT | `hwbm_inference.eps_for` | table | every Theta statistic certified |
| ORC | `hwbm_oracle.check_stochastic(q, ref)` | rows | row sums within 1e-12; reference rows within 2e-12 relative |
| LRN | `hwsb_eval.b1` | VAL | `status == "PASS"` per model |
| CF | `k4b_charts.c0_val_gate` | VAL | 3/3 PASS, extension certificate <= 1e-4, no retry |
| CR | `hwbm_carrier.fit_carrier`, `fit_D` | CAL | cond <= 1e8, sigma ratio >= 1e-6, identities <= 1e-10 |
| CFID | `hwbm_carrier.chart_agreement` | VAL | >= 0.80 |
| SUP | `hwbm_support.support_gate` | arms | per-arm cap |
| H2/H2F | `hwbm_registry.separation` | tables | collisions 0, `rows * p_D2a <= 1/100` |
| T-PRE | `hwbm_jobs.t_pre` | 512 VAL rows | bitwise determinism |
| END | `hwbm_jobs.end_gate` | endpoint | ranks checked, sealed file opened inside STAGE_COMPLETE |

## 21. Test split

Tests live in `tests/hwbm/`, `test_a_*.py` and `test_b_*.py`; neither author sees the other's files or the implementation. Files are never run through `ruff format` as a tree (format builder files by name only). Basetemps are outside the root with a `test_hwbm-*` component. Each author uses only this file and the cited sources.

**Author A (mathematics, estimands, inference, classifications):**
- `hwbm_oracle`: `fourier_moments`, `kappa_psibar`, `transition_multiplier(_exact)`, `polygon_radial`, `cap_moment`, `max_ent_eta`, `maxent_moments`, `i_projection` (two-cell closed form), `harmonic_basis`, `tier2_functionals` brute-force toy.
- `hwbm_carrier` algebra (projector identities, `fit_D`, `fit_D_eta`, `moment_estimate`); `hwbm_probes` (`contiguous_folds`, `fit_ridge`, projections); `hwbm_estimands` (losses, `increment`, `theta_from_rows`, 28-statistic table and families); `hwbm_inference` (`simultaneous_bounds`, `projected_power`, `projected_halfwidth`, `rung_rule`, `centred_val_report` keys); `hwbm_decide` (`form_preference`, `classify_model`, `apply_precedence`, `world_claim`, `cross_world`, `causal_sentence`, `oracle_gates`).
- Property checks: determinism under repeated calls, no mutation of inputs, zero-moment rule, denominator rule (`V_Y < 1e-10`).

**Author B (patching, LayerNorm cases, lineage, sealing, registry, metering, end-to-end):**
- `hwbm_ln` (closed form, `annihilating_head`, `ln_mediated_logits`); `hwbm_intervention` (`dose_states`, `a_rad`, entropy agreement, mode retention, eligibility on a small oracle fixture); `hwbm_placebo` (orthogonality, bitwise determinism, zero-projection fallback, degenerate rate); `hwbm_support` (cap arithmetic); `hwbm_known` (KS1-KS10, KI1-KI6, KP1 via the planted fixtures; KI2a-d assertions with the stated tolerances); real-activation KC-R twin on a randomly initialised transformer fixture.
- Lineage and sealing: `hwbm_registry` (own-draw, certificate_inv, namespace search, separation, unknown folder fails closed), `write_sealed_hwbm` exclusivity, `open_sealed` ordering, `check_unsealed` refusal.
- Metering: the seven launcher-level tests of section 16; `hwbm_jobs.run_stage` failure scope, atomic markers, unique ledger labels; `hwbm_dry` scenarios 1-11 end to end.

**Both authors** assert, independently, the defaults audit: no function in `hwbm_*` has a default seed, default path, default `rng`, or mutable default; reuse is by import only (a source scan finds no copied body of a reused function, except the explicitly allowed copied path-pattern functions).

## 22. Open questions (for the coordinator)

- **OQ-1 Seam definition for Tier-2 and Tier-1 group 7.** The design says "circular label ... between a = 5 and a = 0" for the observed seam and "oracle-expected seam-crossing count" on hidden cells, but gives no cell-to-label map. This contract fixes the interface; the implementer must read the process module for the label map and record it in the docstring; the test authors build the toy from this contract's brute-force definition.
- **OQ-2 Hidden-state indexing.** This contract assumes 144 states indexed `x*12 + y` with 12 circular and 12 axial cells (from `x_marginal(b, 12, 12)`); if the world process indexes differently the oracle module must re-map and tests adjust.
- **OQ-3 CFID statistic.** D§8 says "circular agreement of arg c (gauge-mapped) with phi on VAL >= 0.80" without a formula; the contract points to `c1_gates.v1`'s agreement and leaves the exact formula to be fixed in the docstring before freeze; the coordinator should confirm.
- **OQ-4 Store paths.** `hwbm-store` location (`X:/Downloads/projects/topo-pilot/hwbm-store`, by analogy with `k4b-store`) and the job temp root are assumed; the freeze must set them.
- **OQ-5 NUM-CERT table.** Error bounds `eps_j` are produced by J-B1, not by code constants; the file name `tools/hwbm/num_cert.json` is a proposal.
- **OQ-6 Max-ent eta on the cap.** The 0.99 cap on the radial function can make `eta` very large near the polygon boundary; `max_iter = 200` non-convergence is a `FAIL_TECHNICAL/NUMERICAL` per D§1.2; a statistic using it may be declared uncertified by NUM-CERT instead (coordinator to confirm the preferred scope).
- **OQ-7 O-1 identity.** `check_multiplier_against_T` assumes axial moves at the boundary do not change the circular coordinate, so `f_k(x,y) = e^{ik theta_x}` is an eigenfunction of `T` exactly; if the world kernel has a boundary rule that breaks this, O-1 fails by design and the identity must be restated for the actual `T`.
- **OQ-8 Ridge standardisation ddof.** `x4f_scores.standardizer` uses the population sd; this contract adopts it (`ddof=0`) for probes and `variance_norm`.
- **OQ-9 E2 watchdog scaling.** `watchdog_for("E2", N)` follows D§14 `7500 * N*/8192` per world; the contract takes the E1 bound 15,000 per world as stated.

## 23. Real gate chain (job 0280; rulings of job 0278)
- `hwbm_gates` holds the gate functions and `run(ctx, env, log, name, ...)`. In the real env (`ctx.dry` False) `env["gates"]` must provide every gate (`REAL_E1`, `REAL_E2`, `REL`); an absent gate is `FAIL_TECHNICAL`. Dry envs carry no `gates` table and run unchanged. `hwbm_real_gates.RealGates` binds the real implementations.
- E1 order per D§14: `G0` (once), then per world `H1`, `H2`, `ORC`; per model `LRN`, `CF` (chart fidelity plus the extension certificate, max B <= 1e-4 else `INCONCLUSIVE/CHART_UNAVAILABLE`), `CR`, `CFID`, `KC-R`, `SUP`; then `P1`. REL stage: `REL` (ACCEPT, N* rung, REG2 sha256, worker session). E2 per world `H2F`, per model `T-PRE`, then `SUP`, `END`.
- The O record (`oracle_stats.json`) carries `maps_sha256` per world; `ORC` and `T-PRE` require the recomputed oracle maps digest to equal it.
- Parent stores are opened with `hwbm_readonly.readonly_store`; process builders run through `check_process`: an absent, incomplete or altered spec is `FAIL_TECHNICAL/IDENTITY`, and no write reaches a parent store.
- Stage E1 lives in `hwbm_estage` (re-exported by `hwbm_jobs`): LRN gate line with the captured value, the VAL intervention rows through the E2 path (policy `KINDS["intervention"] = ("E1", "E2")`), KR3 inside the real KC-R (pass/fail in the line; values to `model_comparisons` of the sealed file; rng `SeedTree(valprec).generator("kr3", scope, world_key, model)`).
- `kc_r` and `kr3` live in `hwbm_kcr` (re-exported by `hwbm_known`); stage records and the gate log live in `hwbm_records` (re-exported by `hwbm_jobs`).
- (job 0282) REL validates release A only; it builds K-REG2, writes `registry_ref` into its stage record, and the gate re-hashes the built manifest against that record. The coordinator makes release B (`kreg2_path`, `kreg2_sha256`) from REL's stage record; H2F and E2 verify those. `REF_ROWS = 64` (config): the Decimal reference set is the 64 lowest-ID rows per role.
