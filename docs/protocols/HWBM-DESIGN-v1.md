STATUS: DESIGN FREEZE (coordinator 4a7fa244, 2026-11-04; reviews coord-belief-moment-20261104-review, .v2confirm, .v3confirm; owner addendum 48: all defaults adopted)

# HWBM-MERGED-v2: which part of the belief does the circle code keep?

Status: revision of HWBM-MERGED-v1 after the result-blind review `coord-belief-moment-20261104-review.codex.md` (RC-1..RC-9, all accepted by the coordinator, `coord-20261104-rulings.md`); merge rulings C1-C17 adopted. Frozen as HWBM-DESIGN-v1 (owner answers in §17, addendum 48). Self-contained: no section depends on the merge note. Labels: **[V]** checked in code or a record (file:line); **[H]** inherited record value; **[W]** design, desk reasoning or forecast. No [H] or [W] value is a gate; every gate constant below is a design constant registered now, before any draw. Paths: `tp/` = `X:/Downloads/projects/topo-pilot/topo-pilot/`, `ah/` = `X:/Downloads/projects/topo-pilot/agent-handoff/`.

## 0. What the writers saw (disclosure)
| Seen | Source | Used for |
|---|---|---|
| Stage C SUPPORT 3/3; lower bounds ≈ 0.0406/0.0395/0.0402; Δ4_orc ≈ 0.0473 [H] | `tp/tools/hwsu/PROTOCOL_HWSU_v1.md:54` | cohort rule only |
| lo, mid SUPPORT 3/3; hi CHART_UNAVAILABLE, fidelity 0.942/0.966/0.517 [H] | `ah/jobs/0264/review.md:3-9`; `ah/jobs/0255/review.md:5-6` | cohort rule only |
| Use study RESPONDS 3/3; share INCONCLUSIVE [H] | `ah/jobs/0237/review.md` | §16 only |
| C2 USED, shares ≈ 0.84; "radial support screen" caveat [H] | `ah/jobs/0115/review.md:12`; `ah/jobs/0101/review.md:14` | caveat carried |
| HWSUS §0 values and seeds 640201–640220, 649941–649960 [H] | `ah/planning/responses/HWSUS-DESIGN-v1.md` | disclosure format, avoidance |
| CPU ledgers by stage and attempt [H] | `ah/HWSC_CPU_LEDGER.json`, `HWSU_CPU_LEDGER.json`, `HWSG_CPU_LEDGER.json` | budget only (§14) |
| `hwsg-store/RUN.lock` (job 0264) and `OPERATION_ACTIVE.json` = `{"stage":"REG2","state":"idle"}` [V] | store listing | G0 |

**Not seen:** any value of a model's code length, of concentration, of μ2, or of any quantity this study estimates. No constant below is set from a seen value.

## 1. Question, hypotheses and predictions

### 1.1 Registered facts [V]
- Chart phase φ: the gauged phase of the frozen production chart at `resid_post_3`/32, extended to new rows by `k4b_charts.extend` (`tp/tools/k4b/k4b_charts.py:168`), bound by each parent `PRODUCTION_FROZEN.json` (`require_frozen`, `:156`).
- The earlier C2 code: FWL of 127-d readout coordinates of `ln_final_out`/32 on [w32 one-hot, 5 standardised nuisance, harmonics 1–3 of φ] (`tp/tools/c2_readout/c2_code.py:50-58`, `tp/tools/c1prime/c1_fit.py:32-35`), GLS with P_S Γ = 0 (`c2_code.py:104-148`); the nuisance are (ȳ, Var y, |m32|, entropy, |second x-harmonic|) (`c2_oracle.py:137-145`). It is therefore purged of additive certainty and |μ2| directions. `code_phase` returns phase and modulus (`c2_code.py:176-179`).
- After `resid_post_3` only `ln_final` and the unembed follow (`tp/tools/c1prime/c1_model.py:83`; `tp/src/topo_pilot/learner/patch.py:65-117`). The unembed has no bias: logits = W_U β + M y with y = (u − β)Q0 the 127-d readout coordinates of u = `ln_final_out` (`c2_model.closed_logits`, `readout_coords`, `readout_basis`, `c2_model.py:114-146`); LN parameters γ, β, ε are read from the model (`:128-135`).
- Oracle: `c1_oracle.run_oracle` gives b32 (144 states) and q (`c1_oracle.py:126-129`); filtering emits first, transitions between observations, q = bTE (`tp/tools/hws/hws_oracle.py:51-69`).
- Patch path: `c2_model.patched_logits(model64, inputs, site, rep, policy, kind)` (`c2_model.py:90`) at sites `resid_post_2`, `resid_post_3`, `ln_final_out` (`c2_config.py:102`).
- Notation: K4b's m1, m2, m4 are window posterior means; this protocol writes cyclic harmonics as μ_k.

### 1.2 Oracle quantities [W definitions, registered]
π_b(x) = Σ_y b(x, y); μ_k = Σ_x π_b(x) e^{ikθ_x}, θ_x = 2πx/12; κ = |μ1|, ψ̄ = arg μ1. Independent Fourier coordinates: complex μ1…μ5, real μ6. Transition multiplier per cyclic mode λ_k = 1 − 2n[1 − cos(2πk/12)], n = (1 − p)/4 exact (stage-A Fractions), verified against T by O-1 before use.

**Zero moment.** κ ≤ τ_0 = 1e-12 (the inherited zero modulus, `tp/tools/c2_readout/CONTRACT.json:150` [V]) → ψ̄ := 0 and the phase basis of that row is set to 0 (the c2 zero-override convention, `c2_code.py:189-200` [V]). The same rule applies to the model carrier: |z| ≤ 1e-12 × CAL median |z| → μ̂ := 0, phase basis 0.

**Precision comparator (executable).** For the 12 cells, μ1 lies in the regular 12-gon 𝒫 = conv{e^{iθ_x}}. Let h(ψ) be the radial function of 𝒫 (distance from 0 to ∂𝒫 in direction ψ). Capped moment μ1^c = μ1 · min(1, 0.99·h(ψ̄)/κ). Natural parameter η(μ1) ∈ ℝ² is the unique solution of ∇log Z(η) = (Re μ1^c, Im μ1^c), Z(η) = Σ_x exp(η·(cos θ_x, sin θ_x)), by damped Newton from η = 0 to ‖∇log Z − μ1^c‖ ≤ 1e-13 (≤ 200 iterations, else FAIL_TECHNICAL/NUMERICAL). The continuous A⁻¹(min(κ, 0.99)) is reported only.

### 1.3 Hypotheses and predictions [W]
| Hypothesis | Representation prediction | Intervention prediction |
|---|---|---|
| H-angle | c ≈ a·u(ψ̄); radius adds < M to κ beyond phase and confounds | no oracle-aligned change beyond placebos (mechanical sharpening possible, §6.5) |
| H-moment | Dc ≈ μ1 with one fixed D, no intercept; r tracks κ linearly; r → 0 as κ → 0 | scaling r at fixed phase moves p in the direction of the oracle's q_s |
| H-precision | Dc ≈ η(μ1); r convex in κ, large as μ1 nears ∂𝒫 | as H-moment |
| H-harmonics | carrier, nearby (h2–3 loadings) or complement predict μ2, μ3 beyond a strong μ1 baseline | — |
| H-other | radius varies; registered confounds explain it; adjusted κ increment absent | placebo-level |

Ring-attractor (Kutschireiter et al. 2023) parametrises the belief as K(cos, sin), amplitude monotone in certainty; a population code predicts gain ∝ precision. Mean and natural forms differ most where κ > ≈ 0.8 (A⁻¹(0.8) ≈ 2.8, A⁻¹(0.9) ≈ 5.3). For unimodal beliefs μ2 is nearly a function of μ1 (von Mises I₂/I₀; wrapped normal κ⁴); a μ2 residual needs non-unimodal beliefs (aliasing between cells with similar emissions); stage O measures it (O-5). The predictive log q is closer to linear in natural parameters for concentrated beliefs, so the natural form is a priori plausible near the readout [W].

## 2. Models, worlds, sites
**Rule.** Whole three-model cohorts of every world whose stage reached its endpoint with SUPPORT 3/3 and whose production charts passed C0-VAL. In: w\* `W12-q1-s1.75-p0.2` (620301–620303), lo `W12-q1-s1.25-p0.8333333333333334` (620611–620613), mid `W12-q1-s2.0-p0.2` (620621–620623) [V `tp/tools/hwsg/CONTRACT.json:63-105`; `ah/planning/responses/HWSG-DESIGN-v1.md:102-104`]. Out: hi (one model's chart failed; a partial cohort would select on a chart outcome), original-world K4b models (different lineage and AUTH). Step 5000 checkpoints only, selected by training record and immutable `payload_sha256`; step 0 used once per model as a report-only control. No ranking, replacement or training.

**Sites.** Primary `resid_post_3`/32 (128-d, float64, `c2_model.activations3`, `c2_model.py:80` [V]): representation, intervention and the support screen (§6.4, RC-2). Secondary report-only `ln_final_out`/32 with the C2 code recipe refitted on CAL, its own intervention arm and its own support screen (§6.4). `resid_post_2` diagnostics are report-only.

## 3. Sampling, roles, seeds, sealing
| Role (scope `hwbm-v1/<role>`) | Rows per world | Use | Logits |
|---|---|---|---|
| oracle-fit | 8,192 | oracle baselines (ĝ, max-ent maps, B_k maps, O-stage maps), frozen | — |
| oracle-feas | 8,192 | stage O gates | — |
| cal | 8,192 | carrier, D, harmonic loadings, probes, normalisers V_Y, N2 references, placebo frames | no |
| val | 4,096 | chart fidelity (512 lowest IDs), learning re-check, KC-R, P1 (centred), sealed means | yes (sealed) |
| test | 8,192 · k, k ∈ {1, 2, 4} | single endpoint | yes |
| dry | small | `hwbm-dry-v1`, `X:/Downloads/topo-scratch/hwbm-dry-<job>/` | — |

The three models of a world share its histories. Streams: `SeedTree(master).generator("data", "hwbm-v1", world_key, role, block)`, world key carrying σ and p; one `HMMSampler.sample` per block on the canonical emission (`hwsc_data.sample_block_c`, `hwsc_data.py:109` [V]). Masters: 621101 histories, 621102 probe features (RFF), 621103 placebo frames, 621104 validation precision (P1 bootstrap), 621105 endpoint inference, 621106 oracle inference, 621191 dry [W; no whole-token hit in `tp/tools`, `src`, `tests` at 39b4416]. Reservations RES-HWBM-ORACLE, RES-HWBM-MODEL. Before freeze a whole-tree whole-token search (excluding forbidden paths) classifies every hit; collision stops the freeze. No `hwsus-*`, `RES-HWSUS-*`, 6402xx or 6499xx.

**Sealing.** CAL is visible to stage code only (frozen maps and hashes). VAL scientific means, signed effects and model comparisons are written by `k4b_stats.write_sealed` (exclusive create) into `hwbm-store/SEALED_VALIDATION.json`; the unsealed VAL report has identity, chart/support diagnostics, numerical bounds, centred standard errors and widths, precision flags and the selected rung only (`check_unsealed`). ENDPOINT writes its result, then opens the sealed file, writes `SEALED_OPENED.json`, and both are in STAGE_COMPLETE.

## 4. Carrier and probes
**Carrier [W].** On supported CAL rows, per model: a = a0 + B_h f3(φ) + ε, f3 = harmonics 1–3 of the frozen gauged φ, OLS with rank checks; B1 ∈ ℝ^{128×2} = the harmonic-1 columns. c = B1⁺(a − a0) (Moore–Penrose); P = B1B1⁺ (Euclidean orthogonal projector onto col B1); a⊥ = (I − P)(a − a0) ∈ ker(B1ᵀ). Nearby space N = span of the harmonic-2,3 loadings orthogonalised against B1; coordinates n = N⁺(a − a0). a0, B1, B1⁺, N frozen per model; no row or symbol origin; no oracle label enters. D: one no-intercept 2×2 OLS map from c to (Re μ1, Im μ1) on CAL; z = Dc, μ̂ = arg z, r = |z| (moment units); |c| reported. cond(D) > 1e8 → CARRIER_UNIDENTIFIABLE. D_η: the analogous no-intercept 2×2 map from c to η(μ1). Affine D is report-only and cannot rescue H-moment.

**Secondary code [W].** The C2 recipe (§1.1) at `ln_final_out`, refitted on CAL; its modulus is reported with the same estimands, labelled "additive certainty purged by construction".

**Probes [W].** Ridge, grid {1e-3, 1e-2, 1e-1, 1, 10} (`tp/tools/k4b/k4b_decoder.py:20` [V]), chosen by 5 contiguous CAL folds only; identical standardisation (CAL mean/sd), folds and evaluation rows across nested comparisons. Predictor sets: c; (c, r); a⊥; (c, a⊥) (= full residual); (c, n). Targets: μ1, κ, μ2, μ3 (μ4–6 secondary), π_b, joint b (secondary). Predicted moments projected to the unit disk, beliefs to the simplex, κ clipped to [0, 1]. Nonlinear (secondary family): 1,024 random Fourier features plus linear terms, CAL median-distance bandwidth, master 621102.

## 5. Confounds (fixed now)
**Tier 1 (non-belief; held in primary estimands), groups g = 1…8:** (1) canonical w32 one-hot; (2) last-four-symbol one-hots; (3) full-history symbol-frequency vector; (4) frequency vectors over the last 4, 8, 16; (5) per-symbol recency (capped 32); (6) residual norm ‖a‖, centred norm ‖a − a0‖, complement norm ‖a⊥‖, final-LN denominator σ(a); (7) observed seam recency: steps since the circular label of the observed symbol last changed between a = 5 and a = 0 (capped 32); (8) phase basis cos kμ̂, sin kμ̂, k = 1–3. Position is constant.
**Tier 2 (belief functionals; specificity only):** oracle-expected seam-crossing count and time since last crossing (augmented filter), oracle axial mean and variance, joint entropy of b32, surprisal of the last symbol. Sampled hidden paths are never features.
**Norm.** Primary increments hold group (6); the increments without (6) are reported only. SPECIFIC needs the Tier 1 ∪ Tier 2 adjusted increment.

## 6. Estimands (per model, on TEST, maps frozen on CAL)
L_Y(f) = mean over rows of ‖Y − f(X)‖², paired rows; V_Y = CAL variance (trace for vectors) of Y. **Denominators:** V_Y < 1e-10 (all targets lie in [−1, 1] or a simplex) → target UNIDENTIFIABLE for that model, recorded; the estimand is not computed and dependent outcomes are INCONCLUSIVE. C = Tier 1 (groups 1–8).

### 6.1 Representation
- **E1** = L_μ1(Dc)/V_μ1 (fixed-map moment error).
- **E_prec** = L_η(D_η c)/V_η; **ΔE = E_prec − E1**.
- **G_R** = [L_κ(f_phase) − L_κ(f_phase,r)]/V_κ (phase = group 8).
- **G_{R|C}** (primary) = [L_κ(f_C) − L_κ(f_{C,r})]/V_κ.
- **G_{R|C,T2}** = [L_κ(f_{C∪T2}) − L_κ(f_{C∪T2,r})]/V_κ (specificity).
- **I_C** (radius-confound) = [L_r(f_phase) − L_r(f_C)]/V_r; **I_g** (g = 1…7, leave-one-group-out) = [L_r(f_{C∖g}) − L_r(f_C)]/V_r.
- Reported: G_{R|C} without group 6; λ = partial corr(log r, κ | Tier 1); E[r | κ decile]; intercept ratio of an affine fit.

### 6.2 Non-triviality (mandatory)
- **G_{⊥,R}** = [L_κ(f_{C,r}) − L_κ(f_{C,r,a⊥})]/V_κ (certainty added by the complement).
- **G_{⊥,π}** = [L_π(f_c) − L_π(f_{c,a⊥})]/V_π (cyclic belief added beyond the carrier).
- **G_{c,π}** = [L_π(f_{a⊥}) − L_π(f_{a⊥,c})]/V_π (carrier's unique belief information).
- Reported: R²-share descriptives σκ, σ1, σb; joint-belief versions (secondary).

### 6.3 Harmonics
For k = 2, 3: baseline B_k = [exact μ1, real polynomials of (Re μ1, Im μ1) to degree 3, max-ent predicted μ_k (moments of π_{η(μ1)}), Tier 1], with polynomial and max-ent maps frozen on oracle-fit rows. **G_{k,S}**, **G_{k,N}**, **G_{k,⊥}** = [L_{μk}(f_{B_k}) − L_{μk}(f_{B_k,X})]/V_{μk}, X = c, n, a⊥ respectively. k = 4–6 secondary. cos kμ̂ is never treated as μ_k.

### 6.4 Intervention (primary at `resid_post_3`)
- **Doses.** a_± = a ± 0.1·B1c (s = 1.1, 0.9), so c_± = (1 ± 0.1)c, a⊥ unchanged, phase fixed; identities checked ≤ 1e-10 on every arm. p_± = softmax of the logits from `patched_logits` at (`resid_post_3`, 32) and from an independent closed form W_U(γ⊙J a_±/σ(a_±) + β), J centring, σ(x) = (mean((Jx)²) + ε)^{1/2}; agreement ≤ 1e-9 relative is a technical gate. p_0 = natural.
- **Oracle reference.** b_s = argmin KL(b_s‖b) s.t. μ1(b_s) = s·μ1(b), axial marginal of b kept, b_s ≥ 0 (dual Newton, residual ≤ 1e-12); q_s = b_s T E. Infeasible → row ineligible; other moment changes recorded.
- **Eligible population E** (fixed by the oracle only): both doses feasible; H(q_{1.1}) < H(q_1) < H(q_{0.9}); one unique argmax common to q_{0.9}, q_1, q_{1.1}; κ > τ_0. Coverage = |E|/rows, reported with its simultaneous bound.
- **A_rad** = Σ_E (p_+ − p_−)·d / Σ_E ‖d‖², d = q_{1.1} − q_{0.9} (ratio estimated jointly in each draw).
- **Entropy agreement** = fraction of rows in E with H(p_+) < H(p_0) < H(p_−). **Mode retention** = fraction of rows in E with argmax p_− = argmax p_0 = argmax p_+. Both on exactly E.
- **Placebos (RC-3, explicit; the inherited `c2_code.haar_frames` is not used).** Per model and p = 1…32: G_p = 128×2 standard normal from `SeedTree(621103).generator("placebo", "hwbm-v1", world_key, model_id, p)`; Π⊥ = I − B1(B1ᵀB1)⁻¹B1ᵀ; Q_p = qr_pos(Π⊥G_p) (`c1_fit.qr_pos`), rank check σ₂(Π⊥G_p) ≥ 1e-6·σ₁, else FAIL_TECHNICAL/NUMERICAL (no redraw). Per row: v_p = Q_pQ_pᵀ(a − a0), δ_p = ‖0.1·B1c‖ · v_p/‖v_p‖, a_{p,±} = a ± δ_p. **Zero-projection rule:** if ‖v_p‖ ≤ 1e-12·‖a − a0‖ the row uses v_p := Q_p e_1 for that p (recorded); if more than 1/1000 of E uses the fallback for any p, the intervention family is INCONCLUSIVE/PLACEBO_DEGENERATE. A_p = Σ_E (p_{p,+} − p_{p,−})·d / Σ_E ‖d‖², on exactly the primary E. Ā_P = mean_p A_p; max_p A_p (point).
- **Phase arm** (rotate c by the angle whose chord equals the 0.1 dose) reported for specificity, not a null.
- **Support (RC-2).** N2 references `n2_fit` (`c2_code.py:218-235` [V], dimension-agnostic) fitted per model on CAL `resid_post_3` activations with w32 classes; distances `dm` and `c1_gates.frac_beyond` per arm (`c2_code.py:238`; `c1_gates.py:61` [V]). F_D = natural fraction beyond q99 on E. Each arm separately — a_+, a_−, each of the 64 placebo arms a_{p,±}, and the two phase arms — must have F_arm ≤ max(1/20, F_D + 1/50) (constants `CONTRACT.json:141-142` [V]). Any dose arm over cap → intervention family INCONCLUSIVE/SUPPORT; a placebo arm over cap → that placebo is reported unsupported and A_rad's placebo comparisons use all 32 anyway (no selection). Secondary site: references on CAL `ln_final_out`, screening the arms patched there. Licence wording "radial support screen only".
- **Also reported:** model–oracle mode agreement, dose monotonicity, full displacement error; secondary quartile arm (r set to CAL q25/q75) and its oracle comparator θ_I; the same at `ln_final_out` with the C2 code.

### 6.5 Caveat registered now [W]
Scaling a mode-aligned plane through an exact readout can sharpen predictions mechanically even under H-angle. The intervention therefore establishes that the readout uses carrier length in the oracle's direction (beyond 32 random planes), on the eligible population only, not that length encodes certainty; encoding is §6.1.

## 7. Inference, margins, ladder

### 7.1 Simultaneous family (RC-4)
Units: histories. Confirmatory vector Θ, for each of the nine models: E1, E_prec, ΔE, G_R, G_{R|C}, G_{R|C,T2}, G_{⊥,R}, G_{⊥,π}, G_{c,π}, G_{k,S}, G_{k,N}, G_{k,⊥} (k = 2, 3), I_C, I_1…I_7, A_rad, A_rad − Ā_P, entropy agreement, mode retention, coverage — 28 statistics per model, 252 in all. Every statistic used by a §13 decision is in Θ; nothing outside Θ decides a primary outcome. Secondary family (k = 4–6, RFF, joint belief, secondary site, quartile arm, unadjusted increments) has its own label and its own max-statistic.

**Endpoint intervals.** B = 20,000 paired bootstrap draws of TEST histories, master 621105; the three models of a world share indices; worlds use independent streams. For draw b: T_j^b = (θ_j^b − θ̂_j)/se_j, se_j = bootstrap sd of θ_j. c_α = 0.95 quantile of max_j |T_j^b|. Interval θ̂_j ± (c_α·se_j + ε_j), ε_j = the NUM-CERT bound. A statistic with se_j < 1e-12 is excluded from the max and gets θ̂_j ± ε_j (flagged). A world stopped before END leaves Θ; c_α is computed on the remaining coordinates.

### 7.2 Margins (design constants)
M = 0.01 (normalised increments; owner Q2); adequacy E1 ≤ 0.10 and E_prec ≤ 0.10; A_rad > 0.10; A_rad − Ā_P > 0.01; entropy agreement > 0.50; mode retention > 0.90; power 0.80.

### 7.3 P1 ladder: critical value and power (RC-5)
On VAL (4,096 rows per world, all models, after all worlds' E1 arrays exist), with maps frozen on CAL: B_v = 2,000 paired bootstrap draws, master 621104, same sharing rule. Only centred quantities are formed: se_j^V (bootstrap sd) and the centred max-statistic quantile c_α^V = 0.95 quantile of max_j |θ_j^b − θ̂_j|/se_j^V. No θ̂_j leaves the sealed file.
- Projection [W scaling, registered]: se_j(N) = se_j^V·(4096/N)^{1/2}; c_α(N) = c_α^V.
- Projected half-width h_j(N) = c_α^V·se_j(N) + ε_j.
- Projected power for a lower-bound decision with margin m_j at true value m_j + δ_j: Π_j(N) = Φ((δ_j − ε_j)/se_j(N) − c_α^V) (one-sided normal approximation). If δ_j ≤ ε_j, precision fails. Apply the same allowance to upper-bound decisions (≤ m_j at true m_j − δ_j).
- δ_j: increments M (true 2M); E1, E_prec 0.05 (true 0.05 vs 0.10); ΔE M; A_rad 0.10; A_rad − Ā_P 0.01; entropy agreement 0.10; mode retention 0.05; coverage 0.10.
- **Rung rule.** For N ∈ {8,192, 16,384, 32,768}, family f passes at N if every j ∈ f has Π_j(N) ≥ 0.80 and h_j(N) ≤ M (increments, ΔE) or h_j(N) ≤ δ_j (others). For each family f, let N_f be its smallest passing rung. Families with no passing rung are UNDERPOWERED. If any qualified family remains, set N* = max_f N_f over qualified families and collect that many TEST histories per world; otherwise draw no TEST histories. Failed families remain report-only as registered (their statistics stay in Θ, reported, no licence). Families: representation {E1, E_prec, ΔE, G_R, G_{R|C}, G_{R|C,T2}}, confound {I_C, I_g}, non-triviality {G_⊥R, G_⊥π, G_cπ}, harmonic-k {G_{k,·}} (k = 2, 3 separately), intervention {A_rad, A_rad − Ā_P, entropy, mode, coverage}. A statistic with se_j^V < 1e-12 passes precision and is flagged. No extension after the endpoint.

## 8. Gates (frozen before any draw)
| # | Job | Gate | Pass | On failure |
|---|---|---|---|---|
| S0 | dispatch | BINDING: protocol/request sha256 = FREEZE; diff over protected paths shows only `tools/hwbm/*`, `tests/hwbm/*`, `docs/code_index/*`; reused files' sha256 = freeze table; defaults/globals audited | exact | INVALID |
| PF | J-B | suites unchanged + `tests/hwbm` (authors A, B); file sizes ≤ 400 lines; basetemps outside the root with a `test_hwbm-*` component | all | INVALID |
| NUM-CERT | J-B | error bounds ε_j for filtering moments, η Newton, ridge, projection, I-projection, LN closed form, probability differences, each Θ scalar; verified by both authors on high-precision synthetic references incl. near-zero denominators | certified | affected statistic not executable → its family INCONCLUSIVE/NUMERICAL |
| DRY | J-B | §10 | §10 | INVALID |
| O | O job | §9 | §9 | §9 table |
| KC | KC job | §11 synthetic cases; registry rehearsal; namespace search | all | FAIL_TECHNICAL/KNOWN_CASE; stop freeze |
| G0 | E1 | AUTHORITY: addenda 25, 26, 43, 44, 47 by sha256; FREEZE; seeds/scopes unused; no live `OPERATION_ACTIVE.json`/`RUN.lock` in any parent store (the `hwsg-store` lock of job 0264 archived or attested stale by the coordinator before release A) | exact | INCONCLUSIVE/AUTHORITY |
| H1 | E1 | IDENTITY: checkpoint meta (id, step 5000, `payload_sha256` = parent TRAIN_RECORD), `load_model64` round trip, process identity, `PRODUCTION_FROZEN.json` and chart sha256 | exact | FAIL_TECHNICAL/IDENTITY |
| REG1 | E1 | registry §12 | complete | INCONCLUSIVE/REGISTRY_INCOMPLETE |
| H2 | E1 | cal, val disjoint from REG1 and each other; sealed-D-2a predicate; rows·p_D2a ≤ 1/100 (`hwsc_data.py:236,242` [V]) | 0 | FAIL_TECHNICAL/LINEAGE |
| ORC | E1 | stochastic sums ≤ 1e-12; reference rows ≤ 2e-12 relative (`tp/tools/c2_readout/CONTRACT.json:157-183` [V]); maps bound to the O record | all | FAIL_TECHNICAL/ORACLE |
| LRN | E1 | learning criterion unchanged (`hwsb_eval.b1`, `tp/tools/hwsb/hwsb_eval.py:88` [V]) on VAL | per model | NOT_LEARNED |
| CF | E1 | fresh chart fidelity (C0-VAL constants, `k4b_charts.c0_val_gate`, `:176` [V]), one direct chart per model, no retry, per-world construction ledger; extension certificate ≤ 1e-4 | 3/3 | CHART_UNAVAILABLE |
| CR | E1 | carrier rank: cond ≤ 1e8, σ ratio ≥ 1e-6, identities ≤ 1e-10 | all | CARRIER_UNIDENTIFIABLE |
| CFID | E1 | circular agreement of arg c (gauge-mapped) with φ on VAL ≥ 0.80 | all | CARRIER_UNAVAILABLE |
| KC-R | E1 | real-activation known cases (§11 KR1–KR3) | all | FAIL_TECHNICAL/KNOWN_CASE |
| SUP | E1/E2 | §6.4 support, per arm, at `resid_post_3` | pass | intervention family INCONCLUSIVE/SUPPORT |
| P1 | E1 | §7.3 | rung chosen | family UNDERPOWERED |
| REL | release | coordinator ACCEPT; REG2 adds O, cal, val; release binds N*, REG2 sha, worker session | present | no TEST draw |
| H2F | E2 | test ∩ REG2 = ∅ | 0 | FAIL_TECHNICAL/LINEAGE |
| T-PRE | E2 | oracle on all TEST rows; determinism of 512 VAL rows bitwise; frozen maps bound | exact | FAIL_TECHNICAL/DETERMINISM |
| END | E2 | §7, §13; sealed file opened inside STAGE_COMPLETE | ranks checked | FAIL_TECHNICAL/NUMERICAL |

### 8.1 Failure scope (RC-7)
| Failure | Scope | What continues |
|---|---|---|
| S0, PF, DRY, KC, shared-code FAIL_TECHNICAL (NUM-CERT of a shared statistic, ORC code, T-PRE code path) | all worlds | nothing; fix, re-freeze |
| G0, REG1 | all worlds | nothing until resolved |
| H1, H2, H2F, ORC data error, T-PRE determinism (one model/world) | that world's cohort | other worlds |
| LRN NOT_LEARNED | that model (stays in the denominator; world claims impossible at 3/3) | other models' estimands; world annotations only |
| CF, CR, CFID | that world's cohort | other worlds |
| KC-R | all worlds (it tests shared code on real activations) | nothing |
| O-0, O-1, O-8 | all worlds (shared oracle code) or that world if world-specific identity | per cause |
| O-2 or O-3 | that world: representation κ family, confound family and intervention family → ORACLE_UNIDENTIFIABLE | E1, E_prec form report, non-triviality G_{⊥,π}, G_{c,π}, harmonics |
| O-4 | that world: form preference (ΔE decisions, PRECISION_PARAMETER_COMPATIBLE) disabled → PARAMETERIZATION_UNRESOLVED | everything else |
| O-5 (k) | that world: harmonic-k claims and FIRST_MOMENT_ONLY disabled → NOT_IDENTIFIABLE | everything else |
| O-6 | that world: intervention licence per §9 coverage tiers | everything else |
| SUP | that model's intervention family | everything else |
| P1 (family) | that family → UNDERPOWERED | other families |
| NUM-CERT (one statistic) | its family | other families |
| Runaway watchdog stop (§14) | that attempt void; rerun under suffixes before any endpoint is written | — |

A failed model stays in its world's denominator. No replacement without the owner.

## 9. Oracle feasibility first (stage O, own freeze `FREEZE_O.json`, no checkpoint)
Per world, maps fitted on oracle-fit (ridge as §4, same grid and folds), gates on oracle-feas; inference: 20,000 paired bootstrap draws of oracle-feas histories, master 621106, one simultaneous 95% max-statistic family over all O statistics of all worlds (same construction as §7.1). C* = Tier 1 groups 1–5 and 7 plus harmonics 1–3 of ψ̄ (the model-free part of C; groups 6 and 8 are model quantities and are replaced by the oracle phase). Denominator rule of §6 applies.
| # | Arm | Statistic (executable) | Pass | On failure |
|---|---|---|---|---|
| O-0 | identity | process rebuilt by `hwsg_oracle.build_process_g` / `hwsc_data.build_process_c` equal to parent hashes | exact | FAIL_TECHNICAL/IDENTITY |
| O-1 | known cases | Decimal (50 digits) reference on 4 rows (filter, μ1, μ2 ≤ 1e-10); point mass → μ_k = e^{ikθ}; uniform → 0; λ_k against T ≤ 1e-12; η Newton on 3 fixed μ1 | all | FAIL_TECHNICAL/ORACLE |
| O-2 | concentration beyond baseline | Ω_2 = [L_κ(f_{C*}) − L_κ(f_{C*,κ})]/V_κ: ridge on C* versus ridge on [C*, κ] (the increment an ideal radius equal to κ would achieve) | lower Ω_2 > 2M | ORACLE_UNIDENTIFIABLE (§8.1) |
| O-3 | angle–radius separation | Ω_3 = [L_κ(f_{ψ̄}) − L_κ(f_{ψ̄,κ})]/V_κ, f_{ψ̄} = ridge on harmonics 1–3 of ψ̄ | lower Ω_3 > 2M | as O-2 |
| O-4 | form separation | planted codes on oracle rows: c_K = (cos ψ̄, sin ψ̄), c_μ = μ1, c_η = η(μ1); each with its own no-intercept D fitted on oracle-fit. S_1 = E1(c_K) − E1(c_μ); S_2 = E_prec(c_μ) − E1(c_μ); S_3 = E1(c_η) − E_prec(c_η) (E1, E_prec as §6.1) | lower S_1, S_2, S_3 > 2M | PARAMETERIZATION_UNRESOLVED |
| O-5 | harmonic headroom, k = 2, 3 | H_k = L_{μk}(f_{B_k})/V_{μk}, B_k as §6.3 frozen on oracle-fit; projected half-width (§7.3 formula with oracle-feas se, N = 32,768) h_k | lower H_k > 2M and h_k ≤ M | that k NOT_IDENTIFIABLE; no FIRST_MOMENT_ONLY |
| O-6 | intervention | coverage κ_E = |E|/rows (§6.4 eligibility); displacement Δ = mean_E ‖d‖² | lower Δ > 1e-10 and: lower κ_E ≥ 0.80 → high-coverage conditional licence; 0.20 ≤ lower κ_E < 0.80 → low-coverage conditional licence; else | intervention family INCONCLUSIVE/ORACLE_INELIGIBLE |
| O-8 | registry | oracle rows disjoint from all sources | 0 | stop; no redraw |

**O-7 removed (RC-5):** the noisy-copy power proxy cannot be specified prospectively without a model noise level; precision is decided by P1 (§7.3) on VAL, and O-2/O-5 already require oracle headroom > 2M. Reported: distributions of |μ_k|, E κ, frozen maps. If every world fails O-2, stop and report the oracle finding. No model-phase constant changes after O.

## 10. Synthetic dry run (before each freeze)
Scope `hwbm-dry-v1` in `X:/Downloads/topo-scratch/hwbm-dry-<job>/` (created before REG1 and inventoried). Real oracle on a small cylinder process; planted models with the `activations3`/readout interface (including a real LayerNorm and unembed), a planted chart with `extend`, and one randomly initialised transformer fixture for hook/readout identities. The actual stage driver runs identity → registry → O → cal/val/sealing → P1 → release → test draw → intervention → endpoint → unsealing → export. **Scenarios:** (1) moment code with radial readout use → MOMENT_COMPATIBLE + RADIAL_CONCENTRATION_RESPONSE; (2) angle-only, adequate power → ANGLE_ONLY_WITHIN_MARGIN; (3) confound radius → CONFOUND_ASSOCIATED_RADIUS; (4) added μ2 → FEW_HARMONICS; (5) oracle-infeasible stop; (6) VAL precision failure → UNDERPOWERED; (7) unlisted scratch file → REGISTRY_INCOMPLETE, then rerun with GATES/STAGES suffixes restores and passes; (8) marker-race, output-cap and basetemp containment; (9) O-4 failure → PARAMETERIZATION_UNRESOLVED while other families continue (§8.1); (10) a dose arm outside N2 support → intervention INCONCLUSIVE/SUPPORT, representation continues; (11) watchdog stop of a planted runaway → attempt void, rerun with suffixes. **Pass:** each scenario reaches its registered outcome with computed (never planted) endpoint; no real root read or written; unique ledger labels; failed scenarios get no release token.

## 11. Known cases (KC, synthetic; deterministic fixtures)
| Case | Planted | Required |
|---|---|---|
| KS1 | c = u(ψ̄) | ANGLE_ONLY_WITHIN_MARGIN; H-moment fails when κ varies |
| KS2 | c = Aμ1, anisotropic | MOMENT_COMPATIBLE |
| KS3 | c = Aη (max-ent) | PRECISION_PARAMETER_COMPATIBLE, separated from KS2 |
| KS4 | KS2 + N carries μ2 (bimodal beliefs) | FEW_HARMONICS (nearby) |
| KS5 | r = g(z), z frequency confound, corr(z, κ) = 0.5 | CONFOUND_ASSOCIATED_RADIUS naming that group; no radial claim |
| KS6 | angle-only carrier + κ in complement | ANGLE_ONLY; CERTAINTY_ELSEWHERE |
| KS7 | cos 2μ̂ with μ2 varied independently | no μ2 licence |
| KS8 | near-zero moments (symmetric beliefs) | zero rule applied; no false angle claims |
| KS9 | KS2 at tiny N | UNDERPOWERED, never absence |
| KS10 | KS2 with radius driven by a Tier-2 functional only | SPECIFICITY_NOT_ESTABLISHED |
| KI1 | readout of the planted concentration family | RADIAL_CONCENTRATION_RESPONSE, mode kept |
| KI2a | constant-output head (W_U := 0) | A_rad = 0 within 1e-12 |
| KI2b | carrier-annihilating head W'_U = W_U(I − Π_B), Π_B = orthogonal projector onto span(diag(γ)·J·B1), complement nonzero, patch at `resid_post_3` | response equals the LayerNorm-mediated closed form z'_± = W'_Uβ + (σ(a)/σ(a_±))·W'_U(u − β) within 1e-9 relative; it need not vanish |
| KI2c | same head, patch applied directly at `ln_final_out` along diag(γ)·J·B1 c/σ(a) | A_rad = 0 within 1e-12 |
| KI2d | KI2b with ‖a⊥‖ large and σ(a_±)/σ(a) varying by ≥ 5% across rows | closed form still matched; A_rad equals its closed-form value, not 0 |
| KI3 | head reading a random complement plane | no radial specificity |
| KI4 | sign-flipped head | upper A_rad < 0 |
| KI5 | saturating LayerNorm (‖B1c‖ ≫ ‖a⊥‖) | attenuation equals the closed form |
| KI6 | s = 1 | natural logits bitwise; identities hold |
| KP1 | B1 with a planted near-collinear G_p | zero-projection fallback and rank check behave as §6.4 |

Near-margin noisy fixtures must return the uncertain or below-margin categories. Any failure stops the freeze.

**Real-activation known cases (KC-R, E1, on VAL):** KR1 carrier-annihilating head on each real model (`nd_decoy.head_edit("DNULL1", …)` pattern, `tp/tools/c2_nd/nd_decoy.py:63-76` [V], rebuilt with Π_B of KI2b): patched response equals the LayerNorm-mediated closed form within 1e-9 relative (exact zero is not required; RC-1); KR2 the same head patched at `ln_final_out` gives zero response within 1e-12; KR3 SHA-phase decoy carrier (B1 fitted on `k4b_scores.sha_phase`, `k4b_scores.py:49` [V]) must not give lower G_{R|C} > M on VAL (centred check, value sealed). Report-only: the oracle as a model (`hwsu_oracle.problem_o`, `hwsu_oracle.py:175` [V]); step-0 checkpoints.

## 12. Registry, blindness, hygiene
- Registry: `hwsg_registry.build` (`tp/tools/hwsg/hwsg_registry.py:318` [V]) plus HWBM adapters: everything HWSG covered; `hwsg-store` via its obligation (`source_obligation`, `:118`); `hwsu-store`, `hwsd-store` via obligations or frozen readers (unresolved → REGISTRY_INCOMPLETE); `X:/Downloads/topo-archive/`; every top-level folder of the root and `topo-scratch` by a frozen inventory table; HWSUS paths absent-expected (fail closed if present); own roles via an own-draw projection (`hwsg_config.py:177-195` pattern [V]). Checks: canonical-history digests and sequence IDs; collision stops; no rejection redraw. `sealed/`, `payload.npz`, `state.pt` never opened by the registry.
- Blindness: planners, implementers, test authors and reviewers see no payload, HIST array, sealed file or result; the coordinator sees VAL centred widths only until END; public-summary paths are never read or quoted to project agents.
- Hygiene: no new top-level scratch folder in a registry window; basetemps outside the root; one metered job at a time (publishing rewrites `request.json`); unique ledger labels; atomic markers; rerun archives with GATES/STAGES suffixes, HIST tables to `topo-archive`; dry-check gates before each real stage; edit files as bytes.

## 13. Outcomes and licences
**Precedence:** INVALID → FAIL_TECHNICAL/<IDENTITY|ORACLE|KNOWN_CASE|NUMERICAL|DETERMINISM|LINEAGE> → INCONCLUSIVE/<AUTHORITY|REGISTRY_INCOMPLETE|ORACLE_UNIDENTIFIABLE|ORACLE_INELIGIBLE|NOT_LEARNED|CHART_UNAVAILABLE|CARRIER_UNIDENTIFIABLE|CARRIER_UNAVAILABLE|SUPPORT|PLACEBO_DEGENERATE|UNDERPOWERED> → scientific vector, each applied at the scope of §8.1.

**Per-model vector** (all bounds are §7.1 simultaneous bounds of statistics in Θ):
- **Form preference** (only if O-4 passed): PRECISION_PREFERRED if upper ΔE < −M; MOMENT_PREFERRED if lower ΔE > M; else FORM_UNRESOLVED. O-4 failed → PARAMETERIZATION_UNRESOLVED.
- **MOMENT_COMPATIBLE:** upper E1 ≤ 0.10, CFID passed, lower G_R > M, lower G_{R|C} > M, not PRECISION_PREFERRED.
- **PRECISION_PARAMETER_COMPATIBLE:** upper E_prec ≤ 0.10 (precision adequacy), PRECISION_PREFERRED (upper (E_prec − E1) < −M), CFID passed, lower G_R > M, lower G_{R|C} > M.
- **RADIAL_BELIEF_INFORMATION:** lower G_{R|C} > M, neither E1 nor E_prec adequate (or unresolved).
- **ANGLE_ONLY_WITHIN_MARGIN:** CFID passed; upper G_R ≤ M and upper G_{R|C} ≤ M; O-2, O-3 passed; qualified "within the tested linear predictors of κ from r".
- **CONFOUND_ASSOCIATED_RADIUS:** lower I_g > 2M for some Tier-1 group g (groups named) and upper G_{R|C} ≤ M.
- **FEW_HARMONICS** (where: carrier / nearby / complement): lower G_{k,·} > M for k = 2 or 3 with O-5(k) passed.
- **FIRST_MOMENT_ONLY_WITHIN_TESTED_FAMILY:** MOMENT_COMPATIBLE or PRECISION_PARAMETER_COMPATIBLE, and upper G_{k,S} ≤ M and upper G_{k,N} ≤ M for both k = 2, 3, with O-5 passed for both.
- **Non-triviality qualifiers:** CERTAINTY_ELSEWHERE (lower G_{⊥,R} > M), CARRIER_UNIQUE (lower G_{c,π} > M), COMPLEMENT_ADDS (lower G_{⊥,π} > M), each with its value.
- **SPECIFIC:** lower G_{R|C,T2} > M; else SPECIFICITY_NOT_ESTABLISHED.
- **RADIAL_CONCENTRATION_RESPONSE:** lower A_rad > 0.10; lower(A_rad − Ā_P) > 0.01; lower A_rad > max_p A_p (point); lower entropy agreement > 0.50; lower mode retention > 0.90; SUP passed; O-6 passed at a conditional tier. Otherwise named: aligned-small, placebo-unspecific, entropy-inconsistent, mode-unstable, reversed (upper A_rad < 0), underpowered, unavailable. The licence names the tier: "high-coverage conditional causal licence" (lower coverage ≥ 0.80) or "low-coverage conditional causal licence" (0.20–0.80). **Every causal claim ends with:** "This estimate applies only to histories satisfying the registered oracle eligibility conditions; eligible coverage was … . No effect is established on excluded histories."
- **POSITIVE_BELOW_MARGIN** (addendum 25 rule 6), for every signed estimand in Θ with lower > 0 but not > its margin: "The registered estimand [name] is positive; [its upper bound is below the practical margin / its practical size remains unresolved]." Only for G_{R|C} (and G_{R|C,T2}) is the sentence extended: "the radius is positively associated with the oracle's certainty beyond the registered confounds; this does not say the length encodes certainty."
- **Summary class per model** (reporting only), precedence: FIRST_MOMENT_ONLY (requires FIRST_MOMENT_ONLY_WITHIN_TESTED_FAMILY) → MOMENT_COMPATIBLE / PRECISION_PARAMETER_COMPATIBLE with harmonic status (FEW_HARMONICS where / harmonics unresolved / NOT_IDENTIFIABLE) → FEW_HARMONICS → ANGLE_ONLY → CONFOUND_DRIVEN → UNRESOLVED.

**World and cross-world.** A world claim needs 3/3 models with the same entry; 2/3 → MAJORITY_IN_WORLD annotation; failed models stay in the denominator; contradictory precise outcomes are named. "In all three tested worlds" needs 3/3 worlds; "in w\* and one other world" is an annotation. A failed world contributes no claim; never "universal".

**Licence sentence (example).** "In world W, in all three models, the radius of a two-dimensional carrier fitted from the registered chart phase at the final residual stream, position 32, adds at least 1% of the oracle certainty's variance beyond phase, symbol identity, symbol frequencies and recencies, generic norms and seam recency (G = …); the carrier reproduces the first circular moment with one fixed map (E1 = …)." + qualifiers.

**Does not establish:** novelty of first-moment decodability per se; a complete or privileged belief representation; exact Bayesian filtering; conditional independence under arbitrary nonlinear predictors; absence of harmonics outside the tested spaces; natural support of patched states (radial support screen only); that radius is needed for ordinary prediction; upstream causal origin; that length *encodes* certainty from the intervention alone (§6.5); any intervention effect on histories outside the eligible population; results for the earlier six-dimensional code beyond its report; other positions, sites, worlds (hi, w0), architectures or training; a biological ring-attractor mechanism; the share of the use effect through the code; any absence at a size other than the P1 rung.

## 14. Jobs and budget (RC-9)
Jobs (one metered stage each): J-B1 (oracle-phase suites + NUM-CERT + dry) → O → J-B2 (model-phase suites + dry) → KC → ID+REG1 → E1 (G0, H1, cal/val sampling, H2, ORC, LRN, CF, CR, CFID, KC-R, SUP, P1, sealing; worlds serial) → REL (REG2) → E2 (test sampling, H2F, T-PRE, intervention, END) → export.

**Measured records [H]** (CPU-s, per attempt): HWSU J-OF 845–1,217 (3 attempts) + DRO 11–30; HWSU J-U 5 attempts, sum 6,306 + DRU 928; HWSG J-G1 8 attempts, 674–702 (sum 5,331) + DRY 8 × ≈ 81; HWSC J-C1 11 attempts (sum 6,604); HWSU OF 2,897 (job 0200) and 206 (0206); HWSG O 80 (0244); HWSG KC 2,250 / 2,569 / 2,620 (0239/0241/0243); HWSU KC 4 attempts 206–964; HWSG REG1 350 (0249); HWSG E1 per world 2,680 (lo), 1,461 and 2,973 (mid), 2,496 (hi) (0250/0251/0254/0255); HWSU E1 838; HWSG REG2 338/332; HWSU REG2 395; HWSG E2 per world 978–1,202 (4 attempts for 2 worlds); HWSG CROSS 9.

| Stage | Measured source (job) | Scaling assumption [W] | First pass | Expected attempts | Total (central) | Upper | Watchdog per attempt |
|---|---|---|---|---|---|---|---|
| J-B1 | HWSU J-OF 0199/0204/0205 + DRO | new oracle module ≈ HWSU oracle suite | 1,000 | 3 | 3,000 | 6 × 1,200 = 7,200 | 5,000 |
| O | HWSU OF 0200; HWSG O 0244 | 3 worlds × 16,384 rows, two I-projections per feas row, 20k bootstrap ≈ HWSU OF | 2,500 | 1.5 | 3,750 | 2 × 3,000 = 6,000 | 12,000 |
| J-B2 | HWSU J-U 0225–0232 + DRU; HWSG J-G1 | model-phase suite ≈ J-U attempt + dry | 1,500 | 5 | 7,500 | 8 × 1,800 = 14,400 | 7,500 |
| KC | HWSG KC 0239/0241/0243 | synthetic cases + registry rehearsal + tree search ≈ HWSG KC | 2,500 | 2.5 | 6,250 | 4 × 3,000 = 12,000 | 12,000 |
| ID+REG1 | HWSG REG1 0249 | +HWBM roles | 400 | 1.5 | 600 | 2 × 500 = 1,000 | 2,500 |
| E1 | HWSG E1 0250/0251/0254/0255 | per world 12,288 rows × 3 models, more probes, P1 bootstrap 2,000: ≈ largest HWSG E1 | 9,000 (3,000/world) | 1.33 | 12,000 | 2 × 3 × 3,500 = 21,000 | 15,000 per world |
| REL (REG2) | HWSG REG2 0256/0257; HWSU 0236 | ≈ measured | 400 | 1.5 | 600 | 2 × 500 = 1,000 | 2,500 |
| E2 at N* = 8,192 | HWSG E2 0259–0263 | per world 1,500 at 8,192, linear in N (activations, 69 closed-form arms, I-projections, 20k bootstrap) | 4,500 | 1.5 | 6,750 | rung 32,768: 2 × 3 × 6,000 = 36,000 | 7,500 × N*/8,192 per world |
| Export | HWSG CROSS 0264 | ≈ measured | 50 | 1 | 50 | 100 | 1,000 |
| **Total** | | | **≈ 21,350** | | **≈ 40,500 CPU-s ≈ 11.3 CPU-h** | **≈ 98,700 CPU-s ≈ 27.4 CPU-h** (every stage at its upper simultaneously, top rung) | |

At N* = 16,384 the central E2 is 13,500 (total ≈ 47,250, 13.1 CPU-h); at 32,768 it is 27,000 (total ≈ 60,750, 16.9 CPU-h). The central total is higher than the v1 aggregate (24,300) because repeats are now taken from the measured attempt counts per stage rather than a pooled allowance.

**Runaway watchdogs (safeguards only).** Per the coordinator's ruling, CPU pause lines are released (addenda 41–43): stages report actual CPU, and the cumulative 3×-forecast line of addendum 26 is a **reporting** line only (the coordinator reports to the owner when cumulative CPU passes 3 × the central total; nothing pauses). The watchdog column is a hard per-attempt stop for runaways: measured quantity = the job-0014 meter's cumulative CPU-s of the job's process tree, passed as `--max-cpu <bound>` (in place of `inf`); further stops (`tp/tools/k4b/k4b_meter_bind.py:30-57` [V]): memory 12 GiB, C: free < 2 GB, X: free < 30 GB, output cap 16 GiB. HWBM uses a versioned local meter adapter that preserves the registered finite per-attempt CPU bound after argument rewriting and explicitly sets `OUTPUT_CAP = 16 * 1024**3` after inherited binding. Independent tests verify the effective arguments, effective output cap, and process-tree watchdog termination through the actual launcher (the inherited `k4b_meter_bind.rewrite_argv` replaces `--max-cpu` by `inf`, `:77-92`, and `bind` sets a 4 GiB output cap, `:40-41` [V]). Stop action: the attempt is void, recorded with its CPU and reason; it is rerun with GATES/STAGES suffixes after diagnosis, on the same seeds (no redraw). An E2 stop after END has written its result cannot occur (the endpoint is the last computation); a stop before it leaves the sealed file unopened. Per-row arrays to `.npz`, summaries to stdout; one torch thread, OMP/MKL = 1; one world cohort at a time; 6-core machine, so wall ≈ CPU.

**Plain-language forecast [W].** This study trains nothing: it re-reads nine models we already have on new random histories and asks whether the circle inside them also stores how sure the model is, not only where it thinks it is. A first step uses only the exact answer key to check that the question can be answered in each world. The whole study should take about 11 CPU-hours at the smallest test size, about 13 or 17 if the larger sizes are needed, including the usual rounds of code fixes (based on how often earlier studies had to repeat each step); in a bad case where every step repeats as often as the worst earlier study, about 27. Steps run one at a time.

## 15. Reuse and footprint
New code only in `tools/hwbm/` (config, oracle (μ_k, max-ent η, I-projection, seam filter, confounds), carrier, probes, placebo frames, LN closed form, intervention, support adapter, estimands, inference, decide, known, registry adapter, jobs, dry; each ≤ 400 lines) and `tests/hwbm/` (author A: mathematics, estimands, inference, classifications; author B: patching, LayerNorm cases, lineage, sealing, registry, metering, end-to-end); neither is the implementer. No existing file edited; reuse by import through a versioned allowlist; every mutable argument passed explicitly. Code index regenerated in its own commit.
| Reused | What | Missing | Smallest change | Invariants | Regression check |
|---|---|---|---|---|---|
| `tools/hwsc` | identity, separation, sampling, p_D2a | HWBM roles | adapters | canonical histories, lineage | binding identity |
| `tools/hwsg` | worlds, registry, obligations | HWBM store, archive | inventory adapter | fail-closed coverage | unknown-store, own-draw tests |
| `tools/hwsu` | model identity, sealing, release, problem_o | radius intervention | reuse helpers | symbol order, provenance | seal lifecycle |
| `tools/hws` | sampler, beliefs, prediction | harmonics, I-projection | new pure functions | emit/transition convention | brute-force small HMM, Fourier |
| `tools/k4b` | charts, extension, sealing, ridge grid, sha_phase, meter | new roster | explicit-argument adapters | frozen kernels, no default seeds | chart equality |
| `tools/c2_*` | harmonics, FWL/GLS, N2 `n2_fit`/`dm`, readout basis, patch path, closed logits, `head_edit` pattern | rank-two carrier, dose, rank-two placebo frames (HWBM's own; `haar_frames` not used), LN-mediated closed form | carrier and placebo modules in `tools/hwbm` | no silent rank repair | projector identities, KI2a–d |
| `tools/c1prime` | `qr_pos`, `q99`, `frac_beyond` | none | none | unchanged | existing tests |
| `src` | HMM, hooks, patch API | none | none | no parameter change | existing API tests |

## 16. Relation to the paused share follow-up (HWSUS)
If the carrier's radius carries certainty and its scaling moves predictions in the oracle's direction, the share question splits into an angle share (interchange of phase at fixed radius) and a length share (radius at fixed phase), each against the oracle's response to a change of mean versus concentration, with their LayerNorm interaction; HWSU's descriptive radial/tangential split could become a registered estimand. If certainty sits in the complement (CERTAINTY_ELSEWHERE), a share of the six-dimensional code will miss the certainty-driven part, and HWSUS should name that direction as a second carrier. If ANGLE_ONLY, HWSUS stands as designed, with a clearer meaning of "circle code". Any change is a new versioned HWSUS design; HWBM uses none of its names, seeds, reservations or store.

## 17. Owner questions (science and risk only; status: answered, addendum 48)
Defaults are registered and apply unless the owner answers otherwise before design freeze; the coordinator fills the disposition column.
| # | Question | Registered default | Needed before design freeze? | Disposition |
|---|---|---|---|---|
| Q1 | Which object is "the circle code" for this study: a two-dimensional carrier fitted from the chart phase alone (primary), with the earlier six-dimensional code as a report? | Yes | Yes | default adopted (addendum 48) |
| Q2 | Practical margin: an increment matters if it explains at least 1% of the target's variance (alternative 2%) | 1% | Yes | default adopted (addendum 48) |
| Q3 | Primary site the final residual stream (before the final normalisation), the normalised output as a report | Yes | Yes | default adopted (addendum 48) |
| Q4 | A world-level claim needs all three models; 2 of 3 reported as a majority note | 3/3 | Yes | default adopted (addendum 48) |
| Q5 | Largest test size 32,768 histories per world (adds about 5.6 CPU-h central over the smallest size if needed) | Yes | Yes | default adopted (addendum 48) |
| Q6 | Scope: nine models in three worlds; exclude the high-noise world and the original-world models | Yes | No | default adopted (addendum 48) |
| Q7 | Nonlinear probes only as a report, never deciding an outcome | Yes | No | default adopted (addendum 48) |
| Q8 | The causal test covers only histories where the exact answer key itself sharpens without changing its top guess; a claim is made if at least 20% of histories qualify, labelled with the share | 20% floor, 80% for the high-coverage label | Yes | default adopted (addendum 48) |

## 18. Change log v1 → v2
| Item | Change | Sections |
|---|---|---|
| RC-1 | null-head zero replaced by LayerNorm-mediated closed-form equality; exact zero only for constant-output head and direct `ln_final_out` patch; KI2a–d and KR1–KR2 added | §8 KC-R, §11, §10 |
| RC-2 | N2 references refit on CAL `resid_post_3`; per-arm screens (doses, 64 placebo arms, phase arms); secondary-site analogue; `resid_post_2` report-only | §2, §6.4 Support, §8 SUP |
| RC-3 | explicit rank-two frames Q_p ⊂ ker(B1ᵀ), master 621103, δ_p and a_{p,±}, zero-projection rule, A_p on primary E; `haar_frames` not used | §6.4 Placebos, §11 KP1, §15 |
| RC-4 | Θ includes E_prec, G_{R|C,T2}, I_C, I_1–I_7, coverage; precision adequacy upper E_prec ≤ 0.10; precision beats moment iff upper ΔE < −M | §6.1, §7.1, §13 |
| RC-5 | executable O-2, O-3, O-4, O-5, O-6; O-7 removed; P1 critical value, projection and power formula, δ table, denominator and zero-se rules | §6, §7.3, §9 |
| RC-6 | "broad causal licence" → "high-coverage conditional causal licence"; mandatory eligibility sentence; entropy agreement and mode retention defined on E | §6.4, §9 O-6, §13 |
| RC-7 | "first non-PASS ends the cohort" replaced by the failure-scope table incl. O-2/O-3, O-4, O-5, O-6, SUP, P1 | §8.1 |
| RC-8 | FIRST_MOMENT_ONLY requires the within-tested-family outcome; generic below-margin sentence replaced; radius–certainty wording only for G_{R|C} | §13 |
| RC-9 | full stage budget from measured ledgers, per-stage watchdogs, 3× line as reporting only; owner questions inlined; merge-note dependencies removed | §14, §17 |
| v2confirm | RC-8 residual phrase removed; RC-10 meter adapter (finite CPU bound, 16 GiB cap) with tests; RC-11 per-family N_f, N* = max over qualified families; RC-12 power uses (δ_j − ε_j) | §13, §14, §7.3 |
| Other | zero-moment rule and η cap made executable; Q8 added for the coverage floor; reuse table corrected | §1.2, §17, §15 |

## 19. Provenance
Request `ah/planning/requests/coord-belief-moment-20261104.md` sha256 E57BFA396D14A3F50A50E59DFC9E151D6D08FBC30E9D5AE32124C159739074A2 (recomputed for v2); base topo-pilot main 39b44161a5219b85cdc9ba19194fc6f79920ccb5 (current HEAD 6b4fdc4 has no change under `tools`, `src`, `tests` since the base). Inputs: HWBM-MERGED-v1; review `coord-belief-moment-20261104-review.codex.md`; rulings `coord-20261104-rulings.md`; merge note §§1–5; the request. Checks for v2: `c2_code.py:176-290` (code_phase, zero threshold, N2 fit/dm/gate, haar_frames), `nd_decoy.py:1-100` (head_edit), `c2_model.py:80-146` (activations3, patched_logits, readout_basis, closed_logits — no unembed bias), `c2_config.py:98-170` (sites, N2 and zero constants), `CONTRACT.json:141-151`, `k4b_charts.py:156-176`, `k4b_scores.py:49`, `hwsc_data.py` function list, `hwsb_eval.py:88`, `hwsu_oracle.py:175`, `hwsg_registry.py:118,318`, `k4b_meter_bind.py:30-57`, `k4b_config.py:58`, the three CPU ledgers (grouped by stage, job and attempt). No Python, tests, sampling, oracle computation, store change or git write. Not read: public-summary paths, payloads, sealed objects, HIST arrays, checkpoints, the other planning round.
