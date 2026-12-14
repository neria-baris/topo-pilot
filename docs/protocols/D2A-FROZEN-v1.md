STATUS: FROZEN (D2A-FROZEN-v1, 2026-10-15; coordinator c351b245; Codex review coord-d2a-review-20261015 + v2 and v3 confirmations: CONFIRM_FOR_FREEZE)

# D2A-MERGED-v3: trained transformers on the D-1 cylinder/Möbius seam process, over objective horizon H and in-context decision position t

| Field | Value |
|---|---|
| Protocol id | D2A-MERGED-v3 |
| Role | v1: protocol writer for the merged pre-registration. v2: protocol editor applying the review below. v3: protocol editor applying the confirmation fixes and the coordinator rulings below. Planning only: no scientific data opened, no git write, no Python run by the editor. |
| Review applied | `planning/responses/coord-d2a-review-20261015.codex.md` (APPROVE_WITH_REQUIRED_CHANGES, required changes 1–8), applied to `D2A-MERGED-v1.md` (sha256 8B70EBB4875292F26390A95629D1AF07DA8C77ED809FBFD6245B8085634642A8, re-checked against `D2A-MERGED-v1.sha256`). The changes and flags are listed at the end of this document, under "Review changes applied (v1→v2)" |
| Confirmation applied | `planning/responses/coord-d2a-review-20261015.v2confirm.codex.md` (NOT_CONFIRMED, fixes 1–4), applied to `D2A-MERGED-v2.md` (sha256 D2AD48746131B32AA1E6104349AD8DD553D1DF3E84F315F930D1C1A64DA07A6C, re-checked against the value recorded in `D2A-MERGED-v2.changes.md`). The fixes and flags are listed at the end of this document, under "Confirmation fixes applied (v2→v3)" |
| Date | 2026-10-15 |
| Binding decisions | `planning/responses/coord-d2-trained-lengths-20261015.MERGE.md`, decisions 1–12 (cited **MERGE n**); `planning/responses/d2a-v2-rulings.md`, coordinator rulings D1–D6 on the v2 decisions, with D5 as corrected per the confirmation's fix 2 (cited **ruling Dn**; in the "Resolved coordinator decisions" statement, D1–D6 denote these rulings, not sections of the D-1 protocol, which are cited **D1 §n**) |
| Owner decisions | `archive/owner-decisions-20261015/OWNER_DECISIONS.md`: decision C, addendum 1 (lengths = in-context decision position + horizon H; D-2c not requested), addendum 2 (learner injection approved; local CPU; up to 3 parallel trainings, 6 threads total, 12 GiB per job) (cited **OD**, **OD-A1**, **OD-A2**) |
| Other inputs | Analyst `…MERGE_ANALYSIS.md` (cited **AN §n**); track X `…codex.md` (cited **X §n**); track L `…claude.md` (cited **L §n**); `D1-FROZEN-v1.md` and its two coordinator addenda (cited **D1 §n**) |
| Code read for every reuse claim | topo-pilot main @ `2babe9d`: `src/topo_pilot/learner/{model,trainer,config,stage,__init__}.py`; `src/topo_pilot/activations/_extractor.py`; `src/topo_pilot/dataset/{public,sampler}.py`; `src/topo_pilot/contracts/{layout.py,_schemas_data.py,_schemas_results.py,ids.py}`; `src/topo_pilot/oracle/{_common,_filter,_futures,__init__}.py`; `src/topo_pilot/prediction/ridge.py`; `src/topo_pilot/analysis/{x4f_scores,x5_context}.py`; `src/topo_pilot/experiment/{x4f_probe,x4f_gates,x5g1t_train,x5g1t_runtime,s3}.py`; `tools/d1_seam/{API.md,d1_seam.py,d1_seam_checks.py}`; `tools/x4_oracle_profile/{oracle_profile,meter,winjob}.py`; `tools/check_imports.py`; `docs/proposals/X4F_EXECUTION_PROTOCOL_V2.md`, `X4F_GATES_API.md`; `d1-seam-oracle-store/d1_meter_bind.py`; `configs/stages.yaml`. §11.1 lists each claim with its verified signature. v2: the editor re-checked the claims touched by the review (read-only) at main @ `73e7a8e`. `git diff 2babe9d 73e7a8e` touches only `state/`, `tools/x2a_stage0/` and `tests/x2a_stage0/`, so every path named in this protocol is identical at both commits. The reviewed reference remains `2babe9d`; the exact execution commit is pinned at dispatch and checked under §11.3. v3: no claim about code is changed. The editor checked read-only that every protected path named in §11.3 exists at `2babe9d` (`tools/d2a` and `tests/d2a` are new) and that `git diff 2babe9d d244e17` over those paths shows no change. |
| Arithmetic | Every number below was recomputed by hand by the writer (W). New values are marked **[W]**. Values taken from D-1, AN, X or L are cited and were re-checked where marked. Every number changed or added in v2 was recomputed by the editor and is marked **[E]**. v3 adds no computed number: the 0.20 headroom ratio is a coordinator ruling (D2). |
| Disclosure | To recompute the CPU forecast (§11.5) the writer listed the `wall_time_s` training records of the 17 E4 runs from `topo-pilot/artifacts/MetricRecords/*/extra.json` with one read-only Python one-liner (printing only), and queried the host CPU with PowerShell (`i7-10750H`, 6 physical cores, 12 logical, 31.9 GB RAM). No other code was run and no scientific data were opened. The brief's "no Python execution" rule was therefore not met to the letter for that one listing; the reviewer may re-derive the same values from those files. |

## Summary (≤ 300 words)

**Question (charter priority 3; OD C, OD-A1).** In its frozen 4×3 cylinder/Möbius construction, D-1 proved the hidden orientability bit irrelevant to next-symbol prediction at decision positions (w_t = σ3). At horizon 2 it is needed beyond the coordinate beliefs on registered witnesses (t = 16, 28). Do trained transformers carry the world posterior π at those positions, and how does that depend on (a) the training-objective horizon H ∈ {1, 2, 3} and (b) the in-context decision position t (16 vs 28)?

**Design.** D-1's world and the pilot transformer (≈0.80M parameters, 33-token layout), unchanged. H = 1 is the default next-symbol path; H ≥ 2 adds direct joint heads for the next 2 (and 3) symbols. 4 paired seeds × 3 H values + 2 C⊕C null models = 14 models, 10k updates each, at most 3 trainings in parallel (2 threads each).

**Measurement.**
- **Primary:** a linear `RidgeProbe` (λ chosen on calibration only) fitted to π from `resid_post_3` at natural decision positions, scored once on test.
- **Secondary:** the X4-F random-feature probe; targets T₂ and T₃ (the π-content of the 2- and 3-step laws); all layers.
- **Behavioural:** D-1's isolation pair and the equal-gap templates (pair TV 1/150) at t = 16 and t = 28.
- **Controls:** step-0 checkpoint, label shuffle, 8-symbol window, C⊕C-trained models, oracle ceilings.

**Gates.** Stage 0 (oracle only) with fixed stop rules. A 2-model learnability gate (H = 3) before the full grid. Two confirmatory contrasts (Bonferroni), conditional on the four registered model pairs: horizon R_π(H2) − R_π(H1) at t = 28, and length C₈(t = 28) − C₈(t = 16) at H = 2, two-sided.

**Licence.** Decodability and prediction behaviour in this construction, for these registered models only. Nothing mechanistic or causal.

**Cost:** training wall-time scaling scenarios are approximately 7–10.8 hours. End-to-end cost is unvalidated; the total operational ceiling is 57 CPU-hours.

---

## 0. Notation and conventions

| Symbol | Meaning |
|---|---|
| Z ∈ {C, M} | Hidden world bit, drawn once per episode with prior ½ (through the start law μ) |
| S_t = (X_t, Y_t) | Latent coordinate state, x ∈ {0,1,2,3} (glued), y ∈ {0,1,2} |
| 3x + y, 12z + 3x + y | Within-world and mixture state indices (D1 §0; `d1_seam.st`) |
| Tokens | σ0 = 0, σ2 = 1, σ3 = 2, A = 3, B = 4 (D1 §0; `d1_seam.S0, S2, S3, A, B`). V = 5. BOS = 5 |
| a, c | a = 1/5 (x-move), c = 3/5 (column hold) |
| h = w_{1:t} | History of length t. **Decision position:** t with w_t = σ3. **Band-edge position:** t with w_t ∈ {σ0, σ2} |
| b_f(h), ρ_f(h), δ_f(h) | World-f filtered belief (12-vector), its y-marginal, δ_f = ρ_f(0) − ρ_f(2) (D1 §0) |
| b_mix(h) | 24-state mixture filtered belief; **π(h) = Σ_{i ≥ 12} b_mix(h)_i = P(Z = M ∣ h)** |
| Q₁(h), J₂(h), J₃(h) | Mixture laws of the next 1, 2, 3 symbols (joint, earliest symbol outermost); world-conditional versions carry a subscript f |
| X^{½}(h) | The π-blind version ½(X_C(h) + X_M(h)) of any law X |
| T_k(h) | (π − ½)(J_{k,M} − J_{k,C}) = J_k − J_k^{½} (AN §1.4), the π-content of the k-step law |
| π_m(h) | Exact window-m posterior: P(Z = M ∣ w_{t−m_t+1:t}) with m_t = min(m, t), under the true prior of the window's first state (§3.5). For t ≤ m it equals π |
| r₈ | π − π₈, the beyond-window residual (X §9.3) |
| ι₁ | The A↔B swap of every read made at odd seam parity (AN §1.3) |
| Model position p | Input row [BOS, w₁..w₃₂]. Position p sees w_{1:p}. Its next-symbol target is w_{p+1} (`SequenceLayout`). **The activation for decision history w_{1:t} is position p = t.** |

TV(p, q) = ½Σ|p − q|. Logarithms are natural. "≥ 3 of 4 seeds" counts a missing or INVALID model as failing. A confirmatory contrast with a missing required model is instead UNRESOLVED (§10.4). An undefined required learnability statistic or interval makes learned(m) UNRESOLVED, never a defined FAIL (§6, §10.5).

---

## 1. Question, hypotheses, outcome table and licences

### 1.1 Question (charter priority 3; OD C items 5–6; OD-A1)

At decision positions of D-1's frozen process, how much of the exact world posterior π(h) is recoverable from a trained transformer's current activation, and how does this depend on:
- **(c) the objective horizon** H ∈ {1, 2, 3}, the largest joint future predicted directly from the current activation during training (OD-A1 (c));
- **(a) the decision position** t ∈ {16, 28} inside the same models' 33-token context (OD-A1 (a)), with descriptive bins 8–16, 17–24 and 25–31 (MERGE 4)?

Training-context length (D-2c, L = 64) is **not** requested (OD-A1) and is out of scope. The 12×12 staircase (D-2b) is a later, separate protocol (MERGE 12).

Three questions are kept separate (X §2):
1. Can a fixed, capacity-limited probe recover π?
2. Is that recovery learned, i.e. above initialisation, label shuffle, a short-window baseline and a world-bit-free null model?
3. Do the model's own predictions reproduce the oracle's two-step distinction?

### 1.2 What the theory says (D-1, re-used; AN §1.3)

- **Theorem A (D1 §3.1).** At every decision position, Q₁(h) = (1/5, 1/5, 3/5, 0, 0) in both worlds. π is irrelevant to the next symbol there.
- **Theorem F (D1 §3.6).** At a decision position, J_C and J_M differ only in the four entries (σ2, A/B) and (σ0, A/B):
  - J_M(σ2,A) − J_C(σ2,A) = a²(δ_M − δ_C)/4;
  - J_M(σ0,A) − J_C(σ0,A) = −a²(δ_C + δ_M)/4;
  - the B entries are the negatives.

  So T₂ is non-zero only on those four entries, and π enters J₂ only through T₂.
- **Band edges (D1 §3.5(iii)).** One step later π is needed for the next symbol. At a band-edge position, Q₁(h, f)(A) = a(½ + δ_f/4) (column 1 is one non-seam move away), so
  - Q₁(A) − Q₁^{½}(A) = (a/4)(π − ½)(δ_M − δ_C) **[W]**.
- **ι₁ (AN §1.3, re-checked by W).** P_M(h) = P_C(ι₁h) by D1 Theorem C(b). Reading with the reflected row e(2 − y) = 1 − e(y) is the same as reading the swapped symbol with the normal row. Hence:
  - P(ι₁h) = P(h) and π(ι₁h) = 1 − π(h);
  - ι₁ leaves band symbols, and hence w_t and the parity, unchanged.

  ι₁ preserves mixture history probability, preserves decision positions, and sends π to 1−π. Consequently, the natural distribution of π at each fixed t, including conditional on a decision position, is symmetric about ½.

  The two-step predictive law is not invariant under ι₁ in general. In particular, the registered posterior-isolation pairs at t=16 and t=28 have identical world-conditional coordinate beliefs and different π, and their J₂ laws differ. Thus discarding π while retaining only those coordinate beliefs is insufficient for two-step prediction in this construction.

  This is an existence and insufficiency statement. It does not say that every decision history requires posterior information, that π is identifiable from J₂ alone, or that an accurate model must encode π explicitly or linearly.

  The symmetry is a population statement: finite sampled pools need not be exactly balanced. The route 3→0→1 places its read at the other parity (AN §1.3); the operative reason is geometry, not the fixed start (MERGE, analyst's verdicts).
- **Architecture caveat (D1 §1.3).** A transformer can re-read the history at the next position. Nothing forces an H = 1 model to carry π at a decision position. Nothing forces any model to encode π explicitly or linearly. D-1 supplies a conditional incentive, not a representation theorem.

> **Correction to AN §1.4:** T₂ is not globally ι₁-odd. Writing q=par(h), its σ₂-read slice transforms by the factor (−1)^q, and its σ₀-read slice by −(−1)^q. One slice is invariant and the other odd. The posterior-isolation witnesses and the H=2 necessity conclusion remain valid.

Re-derivation of the correction **[E]**. Let R be the row reflection y ↦ 2 − y. It sends δ to −δ. At final parity q, b_C(ι₁h) = R^q b_M(h) and b_M(ι₁h) = R^q b_C(h) (review, re-derivation 2), so δ_C(ι₁h) = (−1)^q δ_M(h) and δ_M(ι₁h) = (−1)^q δ_C(h). With Theorem F and π(ι₁h) − ½ = −(π(h) − ½):
- T₂(ι₁h)(σ2,A) = −(π − ½)·(a²/4)(−1)^q(δ_C − δ_M) = (−1)^q T₂(h)(σ2,A);
- T₂(ι₁h)(σ0,A) = −(π − ½)·(−a²/4)(−1)^q(δ_M + δ_C) = −(−1)^q T₂(h)(σ0,A).

The "H=2 necessity conclusion" in the correction means the scoped existence and insufficiency statement above, nothing broader.

### 1.3 Hypotheses (pre-registered; X §2 and L §5, merged)

| Id | Statement | Role |
|---|---|---|
| **H-hor** (horizon account) | At t = 28, π is more linearly decodable under H = 2 than under H = 1 | Confirmatory contrast 1 (§10.4) |
| **H-len** (history-length account) | Within the same H = 2 models, the captured share of the beyond-window component r₈ differs between t = 28 and t = 16 (two-sided: longer history gives more accumulated evidence, but also more crossings to track) | Confirmatory contrast 2 (§10.4) |
| A1 Shared computation | H = 1 already carries π, because band-edge next-symbol prediction teaches reusable history processing | Outcome CARRIED_WITHOUT_HORIZON_EFFECT |
| A2 Predictive summary | H ≥ 2 learns the π-content of J₂ behaviourally without making π linearly decodable | Outcome PREDICTIVE_WITHOUT_LINEAR_POSTERIOR |
| A3 Shortcut | Apparent recovery comes from recent symbols, initialisation features or generic x/y/parity tracking | Fails the control-adjusted "carries" criterion (§10.2) |
| A4 Not learned | The π-incentive is too small or the parity bookkeeping too hard at this scale | NOT_LEARNED (stage 1) or MULTISTEP_ENABLES_LEARNING |
| S-H3 (secondary) | H = 3 increases T₃ decodability over H = 2 | Descriptive |
| S-T2 (secondary) | T₂ decodability rises from H = 1 to H = 2 | Descriptive |

### 1.4 Outcome table and licences

The ordered rules that select an outcome are in §10.5. The first rule that matches applies. **Fixed scope for every licence:** D-1's frozen 4×3 process (fixed start, shared literal emission array); the pilot `TransformerLM` (4 × 128, n_ctx 33); 10k AdamW updates; the registered models (four seeds per arm, paired by seed, and two null models); decision positions t ≤ 32 inside the context; probe family, hook and capacity as registered. **Every outcome is correlational and behavioural. None is mechanistic or causal.**

| # | Outcome | Licensed sentence |
|---|---|---|
| 1 | CONSTRUCTION_FAIL / FEASIBILITY_NO_GO / INVALID | No statement about models. CONSTRUCTION_FAIL means the D-2a oracle code or a re-used identity is wrong. FEASIBILITY_NO_GO means this design cannot discriminate in this world. Neither is a negative result about representations. |
| 2 | NOT_LEARNED | "Neither registered H3 validation model met the band-edge alignment and beyond-window-gain criterion. This recipe therefore failed the registered learnability gate." A scoped feasibility result. It is not a negative about representations in general. |
| 3 | PIPELINE_INVALID | No conclusion from the affected analysis until a documented implementation correction is made (no threshold change). |
| 4 | MULTISTEP_ENABLES_LEARNING | "At least three H2 seeds, and fewer than three H1 seeds, met the registered band-edge criterion. This is a difference in criterion attainment; the primary contrasts remain descriptive under the ordered rules." The decision-position horizon question remains open. |
| 4b | LEARNING_UNRESOLVED | "Learnability was unresolved because a required evaluation was undefined or, after stage 1 passed, neither H1 nor H2 met the registered criterion in at least three seeds. Descriptive reporting only." |
| 5 | HORIZON_DEPENDENT | "The registered H2 objective increased linear π recovery at t=28. In at least three matching seed pairs, H2 met the control-adjusted recovery criterion and H1’s point control-adjusted increment was below 0.05. This does not establish absence of π from H1 activations." |
| 6 | HORIZON_ENHANCED | "The registered H2 objective increased linear π recovery at t=28, and H2 met the control-adjusted recovery criterion. H1 recovery is reported separately." |
| 7 | CARRIED_WITHOUT_HORIZON_EFFECT | "Both arms met the control-adjusted recovery criterion, and the registered positive H2−H1 contrast was not detected. This does not establish equivalence." |
| 8 | PREDICTIVE_WITHOUT_LINEAR_POSTERIOR | "H2 direct predictions met the registered posterior-contrast alignment criterion, while H2’s point control-adjusted linear recovery increment was below 0.05 in at least three seeds. This does not establish absence of linearly recoverable posterior information." The secondary random-feature result is quoted, labelled secondary. |
| 9 | NOT_RECOVERED_WITH_REGISTERED_PROBES | "The primary linear probe’s point control-adjusted R² gain was below 0.05 in at least three seeds of each arm. Fewer than three H2 seeds passed the direct predictive-alignment criterion. Secondary probe and behavioural results are reported separately." It says nothing about information that the registered probes cannot read. |
| 10 | INCONCLUSIVE | Split seeds, precision failures, an UNRESOLVED confirmatory contrast that matches no later rule, or mixed patterns. Descriptive reporting only. |

**Global licence.** All inferential statements concern the four registered model pairs and the complete registered objective change, including loss weights and auxiliary supervision. Positive β statistics establish alignment with an oracle contrast, not causal use or accurate recovery of the entire predictive law. Window comparisons concern the registered empirical window probe unless an exact-window residual result is explicitly cited. Failure to meet a positive threshold establishes non-attainment of that criterion, not absence of information or behaviour.

**Qualifiers appended to outcomes 4–10** (§10.5). When LEARNING_UNRESOLVED is issued at stage 1 (rule 2), stage 3 does not run and no qualifier is computed.
- LENGTH_GAIN / LENGTH_LOSS / LENGTH_NOT_DETECTED / LENGTH_UNRESOLVED (§10.4). Licence for GAIN or LOSS: "Within the same H = 2 models, the captured share of the beyond-8-symbol-window component of π at decision positions was larger (smaller) at t = 28 than at t = 16." This is a within-context history-length effect, confounded with positional identity and attendable span. It is **not** a training-context-length effect (D-2c was not run). LENGTH_NOT_DETECTED does not establish equality; LENGTH_UNRESOLVED licenses no length statement.
- PRECISION_LIMITED.
- WORLD_CONDITIONAL_CEILING. When it applies, every positive wording becomes "carries π, or world-conditional belief content from which π is linearly recoverable".
- CAVEAT_REREAD (L §7.3): "H1's autoregressive two-step predictions met the registered posterior-contrast alignment criterion, while H1's point control-adjusted linear recovery increment at the decision position was below 0.05 in at least three seeds. The model may re-read the history at the next position. This does not establish absence of π from H1 activations."
- BEHAVIOUR(H, t).

**Never licensed:** anything about the square/cylinder pilot, β₁, B2/D-055, the 12×12 world, other architectures, longer training contexts, causal use (that needs a separate forcing protocol), or "the model computes the topology".

---

## 2. World, data layout, sampling, splits, seeds and freshness

### 2.1 The world: D-1's 4×3 construction, re-used unchanged (MERGE 1)

All scientific definitions come from `tools/d1_seam/d1_seam.py` at the reviewed reference `2babe9d` (a protected path, unchanged at the execution commit, §11.3), imported unchanged. The module is not edited.

| Object | Source (verified, §11.1) |
|---|---|
| Worlds C and M | `build_worlds()`: cylinder via `build_world`, Möbius via the local unregistered `_D1MobiusBuilder`, validated in D1 §2.6 order |
| Float kernels | `float_model()` returns `T_C`, `T_M` (12×12, `TransitionBuilder(...p_stay=0.2)`), `E` (12×5 literal array of D1 §2.4), `T` = blockdiag(T_C, T_M) (24×24), `E_mix` = vstack(E, E), `mu` (24; ½ at indices 3 and 15), `mu_C` = `mu_M` (12; 1 at index 3) |
| Exact model | `exact_model(variant)` (Fractions; `"N1"` = C⊕C), `exact_history(history, variant)` (P_C, P_M, π, b_C, b_M, b_mix, Q1, J, Q2dist, par, informed), `parity_profile(h)`, `tv` |
| Named histories | `H_STAR`, `H_A`, `H_B`, `H_EDGE`, `H_MAX` |
| C⊕C null (float) | T̃_N = blockdiag(T_C, T_C), the same `E_mix` and `mu`. This is the float twin of `exact_model("N1")` |

Facts carried over from D-1, not re-proved here: a = 1/5 per x-move (Lemma 1); the fixed start (1,0) in both worlds, which never enters `TransitionSpec` (D1 §2.5); common support (Lemma B), so every C/M history also lies in the C⊕C support; the start-law artefact D_t (D1 §4), disclosed in §12.

**Forbidden:** editing `tools/d1_seam/*`; calling `validate_process` with μ or any non-stationary prior (D1 C2); calling `point_distances` or `is_x_periodic`; mutating `WORLD_REGISTRY`.

### 2.2 Data layout inside the 33-token contracts

Unchanged pilot layout (`contracts/layout.py::SequenceLayout`, n_obs = 33, context = 32):

| Item | Value |
|---|---|
| Episode | 33 observed symbols w₁..w₃₃, `tokens uint8 [R, 33]` from `HMMSampler`. Emit, then transition. w₁ is always A or B (start column 1) |
| Model input | `SequenceLayout().model_inputs(tokens, V=5)` = [BOS = 5, w₁..w₃₂], int64 [R, 33] |
| Next-symbol target | `SequenceLayout().targets(tokens)` = [w₁..w₃₃]. Position p predicts w_{p+1} |
| k-step joint target at p | (w_{p+1}, …, w_{p+k}), defined for p = 0..33 − k, i.e. 34 − k positions: 33, 32 and 31 positions for k = 1, 2, 3 |
| Model config | `ModelConfig(vocab_in=6, vocab_out=5)` with all other fields at their defaults: n_ctx 33, 4 layers, d_model 128, 4 heads, d_mlp 512, GELU, dropout 0, untied |
| Decision rows | Decision history w_{1:t} with w_t = σ3 at t ∈ {16, 28} (primary) or in the bins (descriptive). Activation at position p = t |
| In-context check | Every gate and every evaluated position has t ≤ 32. Direct H = 3 predictions at t = 28 use targets w₂₉..w₃₁ (p = 28 ≤ 30). AR two-step scoring at t = 28 uses position 29 |
| Constructed histories | A history of length t < 33 is padded to 33 tokens with σ0 after w_t, to satisfy the layout. Causality makes positions ≤ t independent of the padding (verified by the existing `check_causal` and by test T-PAD, §11.4) |

Model-based predictive scoring respects both context and target support: next-symbol scoring uses t≤32; direct two-step and AR two-step scoring use t≤31; direct three-step and AR three-step scoring use t≤30. The primary positions 16 and 28 satisfy every bound. Oracle-target activation probes may additionally use the registered descriptive positions through 31, but a T₃ probe at position 31 is not described as evaluation at a position trained with a three-step target.

No contract, dataset, oracle or activations production change is needed (AN §3.1: L = 64 would need one; it is not requested).

### 2.3 Sampling

- **C/M episodes:** `HMMSampler(T, E_mix, mu, SequenceLayout()).sample(n, rng)` with `float_model()` arrays. The world bit is Z = 1{states[:, 0] ≥ 12}. Latent states and Z are written only to private sidecar arrays in the store and never reach the learner.
- **C⊕C episodes:** `HMMSampler(T̃_N, E_mix, mu, SequenceLayout())`. Its block tag Z_N = 1{states[:, 0] ≥ 12} is arbitrary and unobservable. It is used only by the pipeline null of §10.1.
- No emission permutation, no transition change, no stationary-start substitution, no informative resampling and no selection on Z, π or model output. **Decision rows are selected by the public event w_t = σ3 only.**

### 2.4 Splits and pools

Expected decision-row counts per pool use P(X_t = 3) = ¼[1 − 2(3/5)^{t−1} + (1/5)^{t−1}] (D1 §3.8). This gives 0.24976491 at t = 16 and 0.24999949 at t = 28 **[W]**.

| Pool | Process | Episodes | Expected decision rows at t = 16 / t = 28 [W] | Use |
|---|---|---|---|---|
| train(s), s = 1..4 | C/M | 2¹⁸ = 262,144 per seed | — | Training of H1/H2/H3 seed s. Shared across H within the seed |
| dev(s) | C/M | 2¹² = 4,096 | — | `Trainer.dev_ce` monitoring only. Never used for selection |
| trainN(s), s = 1, 2 | C⊕C | 2¹⁸ | — | Training of the null models N-s1 and N-s2 |
| devN(s) | C⊕C | 2¹² | — | dev CE of the null models |
| stage0 | C/M | 2¹⁶ = 65,536 | 16,368.6 / 16,384.0 | Stage 0 gates (§5) only |
| stage0N | C⊕C | 2¹⁴ = 16,384 | — | Stage 0 oracle null |
| **cal** | C/M | 2¹⁶ | 16,368.6 / 16,384.0 | Probe fitting and λ selection (6 panels, panel(i) = 1 + (i mod 6)) |
| **val** | C/M | 2¹⁴ | 4,092.1 / 4,096.0 | Stage 1 learnability gate; development and pipeline checks; never used for selection of anything registered here |
| **test** | C/M | 2¹⁶ | 16,368.6 / 16,384.0 | Final scoring, opened once in stage 3. Before stage 3 only its generation, integrity hashes and aggregate coverage counts are permitted (§5.1, S9) |
| valN / testN | C⊕C | 2¹⁴ each | — | Pipeline null (block tag) on C⊕C models |

- Training draws: 10,000 × 128 = 1,280,000 sequence draws with replacement, i.e. 4.88 passes over 262,144 **[W]**.
- `ObservationSet(split, V=5, sequence_id, tokens)` uses split ∈ {train, dev, test}. cal and val are stored with split "dev" and test with split "test". Sequence-id offsets are disjoint per (pool, process, seed) and fixed in `tools/d2a/API.md` before any code.
- **Bins (descriptive, MERGE 4):** 8–16, 17–24 and 25–31. For each pool episode and bin, one decision position in that bin is chosen uniformly by a registered stream (§2.5), if any exists. The expected number of decision positions per episode is ≈ 2.22, 2.00 and 1.75 for the three bins **[W]**. Bins with fewer than 300 test rows are NOT_AVAILABLE.

### 2.5 Seed map

Two new SeedTree masters: **DATA = 2026101531** and **MODEL = 2026101532**. All randomness goes through `SeedTree(master).seed(name, *scope)` / `.generator(name, *scope)` (`contracts/ids.py`).

| Purpose | Call |
|---|---|
| Training data, C/M | `SeedTree(DATA).generator("d2a", "train", "CM", s)` |
| Training data, C⊕C | `…generator("d2a", "train", "CC", s)`, s ∈ {1, 2} |
| dev | `…generator("d2a", "dev", proc, s)` |
| Pools | `…generator("d2a", pool, proc)`, pool ∈ {stage0, cal, val, test}, proc ∈ {CM, CC} |
| Bin position choice | `…generator("d2a", "bin", pool, bin_id)` |
| Templates at t = 28 | `…generator("d2a", "templates", 28)` |
| Trunk init and batch order | `Trainer(..., seeds=SeedTree(MODEL), run_key=("d2a", s))`. Trainer itself calls `seed("init", "d2a", s)` and `generator("batch_order", "d2a", s)`. **The same run_key for H1, H2, H3 and N of seed s** gives an identical trunk initialisation and an identical index sequence of batches |
| Joint-head init | `aux_seed = SeedTree(MODEL).seed("init_joint", "d2a", s)`, consumed by a local `torch.Generator` (§4.4). The k = 2 head is drawn first, so H2-s and H3-s share it |
| Probe streams | `SeedTree(DATA).generator("d2a", "rbf_bandwidth" \| "rbf" \| "shuffle", model_id, t_or_bin, target, hook)` |
| Bootstrap | `…generator("d2a", "boot", statistic_id)` |

Checkpoint identity: run_id = `d2a-s{s}-H{H}` or `d2a-s{s}-N`. The store `config` records {run_key, step, model_config, train_config, horizon, process, threads}, so content-addressed IDs differ across H even though the run_key is shared.

### 2.6 Freshness rule: these are not D-1 enumerations

1. D-1 sampled nothing. Its outputs (`d1-seam-oracle-store/report.json`, `model.npz`, exhaustive enumerations up to t = 8) are **reference values only**. They are never used as training, probe-fit or evaluation data.
2. Every D-2a sample comes from the two new masters through the streams of §2.5. **S0 freshness check:** neither master value may appear in any `seed_map` or config recorded in the repository artifact store, the D-1 store or the X2a/C1′ stores. A hit fails S0.
3. Pools are drawn once. They are never extended, redrawn or filtered after any result is seen. Insufficient coverage is a stage-0 stop, not permission to resample differently.
4. Constructed histories (h_A/h_B and the equal-gap templates, §9) are never inserted into training data. Their natural occurrences as prefixes of training episodes are counted and reported.
5. Exact duplicate decision prefixes across train and test are counted and reported, not deleted. Duplicates inside one probe pool stay in their panel; rows are never split across panels.

---

## 3. Targets and their exact oracle computation (MERGE 2)

All targets are oracle functions of the public history w_{1:t}. **Z is never a probe target for C/M models.**

### 3.1 Filters (existing kernels, unchanged)

For a pool (tokens [R, 33]) and a position t, run on `tokens[:, :t]` (P = t ≤ 33, within `check_tokens`):
- mixture: `BayesFilter(T, E_mix, mu).run(tok)` gives b_mix = `.b[:, t−1]` and Q₁ = `.q[:, t]`;
- worlds: `BayesFilter(T_C, E, mu_C).run(tok)` and `BayesFilter(T_M, E, mu_M).run(tok)` give b_C and b_M. Lemma B guarantees no IMPOSSIBLE_HISTORY.

One filter pass over the full 33-token rows supplies every position at once (`.b[:, p−1]`). Computation is chunked at 4,096 rows.

### 3.2 π (primary)

π = b_mix[:, 12:].sum(1). Required identities (G0-NUM, §5.2):
- b_mix = ((1 − π)·b_C, π·b_M) within 1e-12;
- π = expit(logev_M − logev_C) within 1e-10, from the per-world `log_evidence`.

### 3.3 Q₁ (descriptive)

- Q₁ = `FutureOperator(T, E_mix).F1(b_mix)`, cross-checked against the filter's `.q[:, t]` within 1e-12.
- Q₁,f = `FutureOperator(T_f, E).F1(b_f)`.
- At decision positions: Q₁ = (1/5, 1/5, 3/5, 0, 0) within 1e-12 (Theorem A).
- At band edges: Q₁(A) − Q₁^{½}(A) = (a/4)(π − ½)(δ_M − δ_C) within 1e-12 (§1.2).

Uses:
- the learnability statistic (§6);
- descriptive next-symbol regret KL(Q₁ ‖ q̂₁) per position class (decision, band edge, column 1), computed with `analysis.kl_rows`.

### 3.4 T₂ and T₃ (secondary)

At decision positions only:
- J₂,f = `FutureOperator(T_f, E).F2(b_f).reshape(R, 25)`, with index i·5 + j (first symbol outer).
- J₃,f = b_f @ O₃[30:155].T, where O₃ = `FutureOperator(T_f, E).observability_matrices(3)[2]`. O₃ stacks G₁ᵀ (rows 0–4), G₂ᵀ (rows 5–29) and G₃ᵀ (rows 30–154). The index of string (s₁,s₂,s₃) is 25s₁ + 5s₂ + s₃, earliest symbol outer.
- T_k = (π − ½)·(J_{k,M} − J_{k,C}). The identity T_k = J_k − ½(J_{k,C} + J_{k,M}) must hold within 1e-12, with J_k from the mixture belief.

**Probe-target supports [W].**
- **S₂** = {(σ0,A), (σ0,B), (σ2,A), (σ2,B)} = indices {3, 4, 8, 9}. This is a 4-vector of rank 2, since the B entries are minus the A entries (Theorem F).
- **S₃** = the 24 read-containing strings admissible from column 3:
  - (σ2,σ2,A/B) = {33, 34};
  - (σ2,A/B,σ0/σ2/A/B) = {40, 41, 43, 44, 45, 46, 48, 49};
  - (σ0,σ0,A/B) = {3, 4};
  - (σ0,A/B,σ0/σ2/A/B) = {15, 16, 18, 19, 20, 21, 23, 24};
  - (σ3,σ2,A/B) = {58, 59};
  - (σ3,σ0,A/B) = {53, 54}.

  Strings without a read have a world-free probability (Lemma 1; band emissions depend on x only). Unlisted read strings are unreachable in 3 steps from column 3. So **T₂ and T₃ vanish outside S₂ and S₃ within 1e-12** (G0-NUM).

The probe targets are T₂[S₂] (4 columns) and T₃[S₃] (24 columns). The R² is pooled over columns (§7.3), so its scale is irrelevant.

Auxiliary quantities:
- **G₂(h)** = TV(J₂, J₂^{½}) = ½‖T₂‖₁, X's predictive sensitivity, used in stage 0.
- **V_k (training incentive, reported)** = E[KL(law_k ‖ law_k^{½})], with `kl_rows`:
  - V₁ is summed over positions p = 1..32 per sequence;
  - V₂ and V₃ are summed over decision positions p ≤ 31 and p ≤ 30 per sequence.

### 3.5 Exact window posteriors (short-window baseline)

For a requested window m∈{1,4,8} and any t∈{1,…,32}, define m_t=min(m,t). Call

`suffix_posterior(T, E_mix, mu @ matrix_power(T, t-m_t), tokens[:, :t], m_t)`.

Its block-M mass is π_m(h), and its next-symbol prediction is `post @ T @ E_mix`. Thus the window-8 baseline equals the full-history oracle when t≤8. Every use of π₈ or Q₁⁽⁸⁾, including the pooled band-edge learnability statistics, uses this convention.

Here `suffix_posterior` is `tools/x4_oracle_profile/oracle_profile.suffix_posterior`, and **prior_{t,m} = μ T^{t−m_t}** is the true marginal of the state at the window's first emission (X §8). The kernel's `_checked_k` rejects K outside 1..t, so the m_t convention is also what makes the call valid at t < m (verified at @73e7a8e) **[E]**.

The kernel runs the forward recursion from whatever prior it is given. Its `_model_arrays` checks only shape, finiteness and non-negativity, not stationarity. With this prior its output is exactly P(z_t ∣ w_{t−m_t+1:t}). **`validate_process` is never called with this prior.** The prior is computed once per (t, m) in float64 as `mu @ matrix_power(T, t − m_t)`.

Using a stationary prior or resetting to μ would change the baseline and is forbidden.

### 3.6 Oracle ceilings (reported; one gating, §5)

| Ceiling | Definition | Role |
|---|---|---|
| Full-belief positive control | Linear probe (the §7.2 pipeline) from b_mix (24 columns) to π | Pipeline gate: R² ≥ 0.99 |
| Window-8 ceiling | R²(π₈ as a predictor of π) = 1 − V₈/Var(π), with V₈ = E[r₈²] | Stage-0 headroom gate |
| J₂→π recoverability (X §7.2) | Linear and random-feature probes from exact J₂ (25 columns) to π | Reported. Low values are not an oracle failure (Theorem F: J₂ identifies π only together with the beliefs) |
| World-conditional ceiling | Linear probe from (b_C, b_M) (24 columns, no π) to π | Wording rule: ≥ 0.30 at t = 28 adds WORLD_CONDITIONAL_CEILING |
| Window-8 learnability baseline β₁⁽⁸⁾ | §6, with Q₁^{(8)} in place of the model | Stage-0 gate and stage-1 ceiling adjustment |

`1−V₈/Var(π)` is the population R² identity for the exact conditional-expectation window predictor. Finite-pool scores use the registered calibration-mean denominator and need not equal this population expression exactly.

---

## 4. Training (MERGE 3, 5; OD-A2)

### 4.1 Factor, grid and seeds

| Arm | Process | H | Seeds | Models |
|---|---|---|---|---|
| H1 | C/M | 1 (next-symbol only, unchanged default Trainer path) | s1–s4 | 4 |
| H2 | C/M | 2 | s1–s4 | 4 |
| H3 | C/M | 3 | s1–s4 | 4 |
| N | C⊕C | 3 | s1, s2 | 2 |
| **Total** | | | | **14** |

Pairing within seed s (§2.5): the same training episodes, the same trunk initialisation and the same batch-index sequence. Arms differ only in joint heads and loss terms. N-s1 and N-s2 share their seed's trunk initialisation and batch order but train on C⊕C data.

### 4.2 Fixed configuration

| Item | Value |
|---|---|
| Model | `ModelConfig(vocab_in=6, vocab_out=5)`: 798,976 trunk + unembedding parameters **[W]** (blocks 4 × 198,272; tok_emb 768; pos_emb 4,224; ln_final 256; unembed 640). Joint heads: 3,200 (k = 2) and 16,000 (k = 3) |
| Training | `TrainConfig(steps=10000, checkpoint_steps=(0, 1000, 2500, 5000, 7500, 10000), device="cpu")`. Other fields at their defaults: batch 128, lr 1e-3, warmup 200, cosine to 0 at step 10,000, weight decay 0.1 on matrices only (embeddings, biases and LayerNorm excluded, `Trainer._optimizer`), global-norm clipping 1.0, AdamW |
| Primary checkpoint | Step 10,000. Earlier checkpoints are descriptive (emergence curves on a 2¹² test subset) and never replace a failed final checkpoint |
| dev CE | `Trainer.dev_ce` is next-symbol CE in every arm (unchanged code), so it is comparable across H |

### 4.3 Direct joint heads (X §6.2 construction; AN §4)

- For H ≥ 2 the model carries heads k = 2..H: `Linear(128, 5^k, bias=False)`, giving 25 and 125 logits.
- Each head reads `ln_final_out` at position p, the same normalised activation that the next-symbol unembedding reads.
- Head k predicts the joint (w_{p+1}, …, w_{p+k}) directly from the current position, with tuple index Σ_{j=1}^{k} w_{p+j}·5^{k−j} (earliest symbol outer).
- There is **no teacher-forcing route**: the head at p never sees w_{p+1}.
- H = 1 models have no joint heads, so no dormant head exists or is interpreted.

### 4.4 Exact loss

With y = targets [B, 33] (y[:, p] = w_{p+1}), n_k = 34 − k valid positions, and

  u_k[:, p] = Σ_{j=0}^{k−1} y[:, p+j]·5^{k−1−j},  p = 0..33−k,

the training loss of an H-arm is X's normalised average (AN §4 merge choice):

  **𝓛_H = (1/H) · Σ_{k=1}^{H} (1/k) · CE_k**, where
  - CE₁ = `lm_loss(logits, y)`, the unchanged mean over B × 33;
  - CE_k = `lm_loss(joint_logits[k][:, :n_k], u_k)`, the mean over B × n_k, for k ≥ 2.

Consequences:
- For H = 1 this is exactly the default `lm_loss`.
- The 1/k factor puts each term on a per-symbol scale. The 1/H factor keeps the total gradient scale near H = 1's.
- The CE₁ weight is 1, ½ and ⅓ for H = 1, 2, 3. This weighting is part of the registered intervention and is not tuned.
- Training never uses π, Z, oracle beliefs, oracle soft targets or pair labels.

### 4.5 Learner injection (OD-A2; L §8.2), specification

**`src/topo_pilot/learner/trainer.py`: about 8 changed lines.**

```python
def __init__(self, model_cfg, train_cfg, seeds, run_key, *, model_factory=None, loss_fn=None):
    ...                                   # existing assignments unchanged
    self.model_factory, self.loss_fn = model_factory, loss_fn
# in _fit, inside the existing fork_rng block, after torch.manual_seed(self.seeds.seed("init", *self.run_key)):
    model = self.model_factory(self.model_cfg) if self.model_factory else TransformerLM(self.model_cfg)
# in the update loop:
    out = model(x_tr[idx])
    loss = self.loss_fn(out, y_tr[idx]) if self.loss_fn else lm_loss(out.logits, y_tr[idx])
```

- The arguments are keyword-only, so every existing positional call (`LearnerStage`, `x5g1t_train`, tests) is unchanged.
- `dev_ce`, `_optimizer`, `_check_config`, the checkpoint callback contract and `TrainSummary` are unchanged.

**New `src/topo_pilot/learner/multihorizon.py` (≤ 150 lines).** It imports only torch, `topo_pilot.contracts` and learner modules, which satisfies `LEARNER_BANNED` in `tools/check_imports.py`. `learner/__init__.py` is unchanged; consumers import `topo_pilot.learner.multihorizon`.

```python
@dataclass(frozen=True)
class MultiHorizonOutput(ModelOutput):
    joint_logits: dict[int, torch.Tensor] = field(default_factory=dict)   # k -> [B, n_ctx, 5**k]

class MultiHorizonLM(TransformerLM):
    def __init__(self, cfg: ModelConfig, horizon: int, aux_seed: int):
        super().__init__(cfg)        # trunk: same parameter creation, _init_weights and check_causal as TransformerLM
        # horizon must be 2 or 3, else StageFailure(INVALID_CONFIG)
        self.horizon = horizon
        self.joint = nn.ModuleDict({str(k): nn.Linear(cfg.d_model, cfg.vocab_out ** k, bias=False)
                                    for k in range(2, horizon + 1)})
        g = torch.Generator().manual_seed(aux_seed)            # local; k = 2 drawn before k = 3
        with torch.no_grad():
            for k in range(2, horizon + 1):
                w = self.joint[str(k)].weight
                w.copy_(0.02 * torch.randn(w.shape, generator=g))
        check_causal_joint(self)     # local generator; CAUSAL_MASK_FAILED if a joint logit at p < j moves

    def forward(self, inputs, *, return_hooks=()):
        joint = getattr(self, "joint", None)                   # None while the parent's check_causal runs
        hooks = tuple(return_hooks)
        need = hooks if joint is None or "ln_final_out" in hooks else hooks + ("ln_final_out",)
        out = super().forward(inputs, return_hooks=need)
        if joint is None:
            return out
        z = out.hooks["ln_final_out"]
        return MultiHorizonOutput(logits=out.logits, hooks={h: out.hooks[h] for h in hooks},
                                  joint_logits={int(k): head(z) for k, head in joint.items()})

def joint_index(y, k, V=5): ...                  # u_k of §4.4, shape [B, 34 - k]
def multi_horizon_loss(out, y, horizon): ...     # 𝓛_H of §4.4
def load_multi_horizon(checkpoint, horizon): ... # specified below
```

`load_multi_horizon(checkpoint, horizon)` accepts horizon 2 or 3 obtained from the verified artifact config. It reconstructs `MultiHorizonLM` from `checkpoint.model_config` on CPU inside a forked RNG context, using a fixed disposable auxiliary seed, loads the saved model state strictly, and returns CPU eval mode. A mismatched horizon, missing or unexpected head, incompatible shape or malformed state raises `StageFailure(INVALID_CONFIG)`. Horizon-1 checkpoints continue to use `load_model`. Loading never drops auxiliary parameters or infers a different horizon to make loading succeed.

(Verified at @73e7a8e: `Checkpoint.model_config` exists; `load_model` raises `StageFailure(ErrorCode.INVALID_CONFIG, …)` on a config or weight mismatch and does not fork the RNG. Test T-LOAD, §11.4.)

Why these code facts matter (verified in `learner/model.py` and `trainer.py`):
- `TransformerLM.__init__` calls `check_causal(self)`, which calls `self(x)`. That dispatches to the subclass `forward` before `self.joint` exists, so `forward` must tolerate the missing attribute (the `getattr` line).
- The trunk is created first under the Trainer's seeded `fork_rng`. Head creation afterwards cannot change it.
- Parameter names stay unprefixed. A wrapper module would rename `tok_emb` and `pos_emb` and silently put them under weight decay through `_NO_DECAY_PARENTS`. The heads `joint.k.weight` are matrices, so they decay like `unembed`.
- `load_model` loads strictly into `TransformerLM`, so H ≥ 2 checkpoints need `load_multi_horizon`.

Usage:
- H = 1: `Trainer(cfg, tcfg, SeedTree(MODEL), ("d2a", s))`, exactly the default path.
- H ∈ {2, 3} and N: `model_factory=partial(MultiHorizonLM, horizon=H, aux_seed=…)` and `loss_fn=partial(multi_horizon_loss, horizon=H)`.

### 4.6 Regression evidence for byte-identical default-path behaviour

1. **Commit A (before any learner edit).** It adds `tests/learner/test_trainer_golden.py` and `tests/learner/golden_default_trainer.json`. The golden file records, separately at one and at two intra-op threads (`torch.set_num_threads(1)` and `(2)`, with `torch.set_num_interop_threads(1)`), for two configurations:
   - tiny: `ModelConfig(vocab_in=6, vocab_out=5, n_layers=1, d_model=16, n_heads=2, d_mlp=32)`, `TrainConfig(steps=4, warmup=2, batch_size=8, checkpoint_steps=(0, 2, 4), device="cpu")`;
   - pilot-size: the §4.2 `ModelConfig` with `TrainConfig(steps=3, warmup=2, checkpoint_steps=(0, 1, 3), device="cpu")`.

   Both use 64 training and 16 dev sequences drawn by a fixed `SeedTree(7)` stream from `float_model()`. Recorded: the sha256 of `serialise_state(model, info)` at every checkpoint (the final one includes the optimizer and scheduler state), `repr` of every `dev_ce`, and `final_train_loss`.

   The golden values are generated at commit A by running the unchanged Trainer. Commit A must leave `src/` byte-identical to the reviewed reference `2babe9d`.

   Generate and verify separate goldens at one and two intra-op threads, with one inter-op thread, for both registered configurations. Record the source commit, fixture-generation configuration, Python/PyTorch/NumPy versions, relevant numerical-library versions, platform and thread environment. Commit A has no learner-source changes. The same golden test and values must pass unchanged after injection.

   This establishes byte identity for the registered fixtures in the bound environment. It is not a universal proof across environments, configurations or thread settings. Operation-order preservation of the default branch is additionally checked by source review.
2. **Commit B.** It applies §4.5. `test_trainer_golden.py` must pass unchanged at commit B and at the pinned execution commit (§11.3).
3. The existing `tests/learner` suite must pass unchanged, in particular L05 (step 0 equals the initial weights; runs repeat), L05b (global RNG untouched), L06b (byte determinism and optimizer flags) and `test_weight_decay_groups`. So must `tests/experiment` (x5g1t uses `Trainer`) and `tests/activations`.

### 4.7 Parallelism and resources (OD-A2)

- One scientific job. It runs at most **3 trainings in parallel**, each in its own process with `torch.set_num_threads(2)`, `torch.set_num_interop_threads(1)` and the BLAS thread variables set to 2. That makes **6 threads in total**.
- The parent orchestrator does no numerical work.
- `torch.get_num_threads()` is asserted and recorded in each checkpoint config.
- The meter forces thread variables to 1 for its child (`meter._launch`). The orchestrator therefore sets them explicitly for each training subprocess.

**Fixed wave order.** The meter runs once per wave.
- W1 (stage 1): H3-s1, H3-s2.
- W2: H1-s1, H2-s1, H1-s2.
- W3: H2-s2, H1-s3, H2-s3.
- W4: H3-s3, H1-s4, H2-s4.
- W5: H3-s4, N-s1, N-s2.

**Memory.**
- Per training: ≈ 0.14 GB of training tensors (2¹⁸ × 33 × 2 × 8 B = 138.4 MB **[W]**), plus a transient Python list from `_materialise`, the model and optimizer (≈ 13 MB) and activations. Forecast < 1 GB per process.
- Per-process cap 3 GiB, enforced by the D2A tools supervisor, not by the meter (§11.3). Job cap 12 GiB (aggregate Job Object limit through the `winjob.MEMORY_CAP` rebinding, §11.3).
- The 3.5 CPU-h per-model limit is likewise enforced by the supervisor; the meter's `--max-cpu` limits a whole wave (§11.3, §11.5).

**Determinism.**
- Fixed thread count per training.
- Trunk initialisation and batch order are thread-independent (seeded torch init; numpy batch generator).
- Pairing relies only on those.
- An infrastructure rerun uses the same thread count.

---

## 5. Stage 0: oracle only, before any training (MERGE 10)

### 5.1 Inputs

Pools stage0 and stage0N (§2.4) and the exact D-1 module. Nothing in stage 0 reads cal, val or test targets. The test pool is generated in stage 0. Before stage 3 only these test quantities are authorized: its generation, its integrity hashes and its aggregate coverage counts (decision rows at t = 16, 28 and per bin). Template token hashes are frozen (§9.2).

### 5.2 Gates, in order. The numerical gates take precedence.

**G0-FIX (fixture, against D-1 exact values).**
- At H_STAR, H_A, H_B, H_EDGE and H_MAX, the D-2a float pipeline (§3.1–3.4) must match `d1_seam.exact_history`:
  - b_C, b_M, Q₁, J₂ entries within 1e-12;
  - π within 1e-11.
- It must reproduce:
  - TV 1/50 at h* (world-conditional, joint and distant marginal);
  - 1/100 for the pair h_A/h_B;
  - 1/10 at h_edge;
  - 3/200 and 1/100 at h_max.

**G0-NUM (numerical identities on stage0, every decision and band-edge position with t ≤ 32).**
- Theorem A: max |Q₁ − (1/5, 1/5, 3/5, 0, 0)| ≤ 1e-12 at decision positions.
- Band-edge identity of §3.3 within 1e-12.
- Mixture consistency: b_mix = ((1 − π)b_C, π b_M) within 1e-12; π against expit(logev_M − logev_C) within 1e-10.
- J₂ and J₃ rows sum to 1 within 1e-12. The J₃ first-two-symbol marginal equals J₂ within 1e-12. The `F2` internal marginal check passes.
- T_k identity (§3.4) within 1e-12. T₂ and T₃ vanish off S₂ and S₃ within 1e-12.
- Window priors: prior_{t,m} = μT^{t−m_t} (§3.5) sums to 1 within 1e-12. Cross-check: π_m with m = t (whole history, prior μ) equals π within 1e-11, at t = 16 on stage0.
- C⊕C oracle null on stage0N: π = ½ within 1e-11 at every position, and every world-conditional TV is ≤ 1e-12.
- Uninformed histories (no odd-parity read, `parity_profile`) have π = ½ within 1e-11 (Theorem C(a)).

**G0-TPL (constructed witnesses, exact in Fractions through `exact_history`).** For the canonical pair and for every registered template (48 at t = 16 and 256 at t = 28, §9.2):
- the members are reachable;
- π = 1/4 (A member) and 3/4 (B member);
- b_C = b_M for both members, supported on column 3:
  - y-law (2/3, 1/3, 0) for templates;
  - δ_{(3,0)} for the canonical pair;
- equal Q₁ = (1/5, 1/5, 3/5, 0, 0);
- pair TV of J₂ exactly 1/150 for templates and 1/100 for the canonical pair, with the distant-marginal TV equal to the same value;
- The members of every t=16 and t=28 template pair have identical final eight-symbol windows. This requirement does not apply to the canonical t=11 pair, whose differing symbol at position 5 lies inside its final eight-symbol window.

**G0-POS (pipeline positive control).** The linear pipeline (§7.2), fitted on stage0 rows split 3:1 by episode, recovers π from b_mix with R² ≥ 0.99 at t = 16 and t = 28.

**G0-FEAS (feasibility; each at both t = 16 and t = 28 on stage0 decision rows).**

| Gate | Criterion | Source |
|---|---|---|
| Coverage | ≥ 8,192 decision rows (expected ≈ 16,369 / 16,384 [W]) | X §7.3 |
| Variation | Var(π) ≥ 1e-4 | X §7.3 |
| Two-sided spread | ≥ 256 rows with π − ½ ≥ 0.05 and ≥ 256 with ½ − π ≥ 0.05 | X §7.3 |
| Window headroom | V₈ = E[(π − π₈)²] ≥ 1e-4 **and** V₈/Var(π) ≥ 0.20 | X §7.3; ratio [W], value set by ruling D2 |
| Predictive sensitivity | ≥ 256 rows with G₂ ≥ 1e-4 | X §7.3 |
| Band-edge learnability headroom | β₁⁽⁸⁾ ≤ 0.80 on all stage0 band-edge positions (§6), i.e. ≥ 0.20 of the Bayes-relative headroom is left beyond the window | [W], makes §6 decidable |

**Reported, not gated:**
- the π distribution (histogram; mass near ½; fractions with |π − ½| ≥ 0.05 and ≥ 0.15; E[max(π, 1 − π)]; the empirical mean of π − ½, whose population value is 0 by ι₁, although a finite pool need not be exactly balanced);
- Var(π), V_m and π_m R² for m ∈ {1, 4, 8};
- J₂→π, world-conditional and window ceilings (§3.6);
- V₁, V₂, V₃ (the incentive, §3.4) per t and per bin;
- the informed fraction per t;
- the stage0N block-tag base rate;
- the bin coverage;
- the 4×3 values against which D-2b's later comparison can be read.

### 5.3 Stage-0 stop rules (fixed in advance)

- G0-FIX, G0-NUM, G0-TPL or G0-POS fails → **CONSTRUCTION_FAIL** (stop rule S2). Preserve the discrepancy and escalate. No theorem, value, tolerance or code is edited after seeing the result.
- Any G0-FEAS gate fails at either t → **FEASIBILITY_NO_GO** (S3). Stop D-2a. A required G0-FEAS statistic that is undefined (e.g. a non-positive or non-finite denominator, §6) counts as a failed gate.
  - Do not train a subset.
  - Do not move the length contrast to other positions.
  - Do not enlarge pools.
  - Do not switch to 12×12.
  - A revised design needs a new protocol.
- Stage 0 passes → GO is mechanical. No new decision is needed to continue.

---

## 6. The learnability gate on 2 models (MERGE 8; L §9)

**Statistic.** At band-edge positions p ∈ 1..32 with w_p ∈ {σ0, σ2}, all of them (uninformed rows have d = 0 and contribute nothing):

- d_i = [Q₁(A) − Q₁(B)] − [Q₁^{½}(A) − Q₁^{½}(B)], the oracle, which equals 2·(a/4)(π − ½)(δ_M − δ_C) **[W]**;
- r_i = [q̂(A) − q̂(B)] − [Q₁^{½}(A) − Q₁^{½}(B)], the model's next-symbol softmax;
- **β₁ = Σ r_i d_i / Σ d_i²**, a slope through the origin.

β₁ = 0 for a π-blind predictor and β₁ = 1 for Bayes. Using the A − B difference cancels the model's error in the total probability of a read. **β₁⁽⁸⁾** is the same statistic with q̂ replaced by the exact window-8 predictive Q₁^{(8)} (§3.5) on the same rows. The ceiling-adjusted capture is

  **κ₁ = (β₁ − β₁⁽⁸⁾)/(1 − β₁⁽⁸⁾)**,

the alignment gain over the window-8 oracle, normalised by the headroom between the window-8 oracle and Bayes. Q₁^{(8)} follows the early-position convention of §3.5, so band-edge rows with p ≤ 8 have equal oracle and window-8 predictions. Intervals use the episode-cluster bootstrap, B = 2,000 (§10.3).

**learned(m)** holds iff all of the following hold:
1. β₁ ≥ 0.30;
2. its 95% lower bound ≥ 0.15;
3. κ₁ ≥ 0.20;
4. the paired 95% lower bound of β₁ − β₁⁽⁸⁾ > 0.

**Result values.** For each model, learned(m) has one of three values. It is a **defined PASS** when every required statistic and interval is defined and all four conditions hold. It is a **defined FAIL** when every required statistic and interval is defined and at least one condition fails. It is **UNRESOLVED** otherwise. A missing or INVALID model is a defined FAIL, under the registered failing convention (§0, S5).

**Stage 1.** Train W1 = **H3-s1 and H3-s2** in parallel. Evaluate them on the **val** pool only, at step 10,000. GO iff at least one model has a defined PASS. STOP: NOT_LEARNED iff both models have defined FAIL results. If neither passes and any required evaluation is unresolved, stop with LEARNING_UNRESOLVED and do not train the remaining models. An undefined required statistic or interval is not converted into a defined FAIL. Both stops are stop rule S4 and §10.5 rule 2; after either stop, the remaining 12 models are not trained.

Reported descriptively at stage 1 (val): R_π at t = 16 and 28 (probes fitted on cal), dev CE and the T₂ head use. Nothing at stage 1 changes a threshold, a hook, a probe or the grid.

Both stage-1 models belong to the final grid. learned(m) is recomputed for all 12 C/M models on **test** in stage 3 and enters rule 4 of §10.5.

β₁, β₁⁽⁸⁾ and κ₁ use exactly the same band-edge rows and weights. Their denominators must be positive and finite. An undefined required statistic causes FEASIBILITY_NO_GO in stage 0 or an unresolved affected analysis later (for learned(m): UNRESOLVED, never a defined FAIL); it is never silently dropped or counted as a pass. Bootstrap draws with undefined required statistics invalidate the affected interval rather than being redrawn selectively.

κ₁ is a normalized alignment gain. Neither β₁ nor κ₁ is generally bounded between zero and one, and neither alone is a proper-score measure of predictive accuracy.

---

## 7. Probes (MERGE 9)

### 7.1 Hook, positions and extraction

- **Primary hook:** `resid_post_3` at position p = t.
- **Descriptive layer sweep:** `embed`, `resid_post_0..3` and `ln_final_out`, applied identically to every model and control. The layer sweep cannot rescue a failed primary.
- Extraction uses a new tools helper `position_activations(model, tokens, rows, positions, hooks)` (≈ 30 lines; L §8.3):
  - build inputs with `SequenceLayout().model_inputs`;
  - call the public `forward(return_hooks=…)` in eval mode under no_grad, batch 512;
  - gather [row, position];
  - on the first batch, require hooked logits to equal a plain forward within 1e-5 (mirrors `ActivationExtractor._verify_plain`).
- `ActivationExtractor` itself is not used. It is fixed to position 32 and a `HistoryIndex`.
- Activations are transient. What is persisted from probe fits follows the output-budget rule of §11.3: row-level predictions for the primary contrasts, their controls and the registered behavioural analyses; scores, interval summaries, selected λ, seeds, fold errors and prediction hashes for secondary and descriptive fits.

### 7.2 Probe families, with capacity fixed in advance

**Primary: linear.** `topo_pilot.experiment.x4f_probe.nested_ridge(X_cal, Y_cal, panel_cal, X_out, Y_out)`, unchanged. It is the affine ridge with `RidgeProbe` semantics on calibration-standardised features (`analysis.standardizer`).
- λ ∈ `GRID` = {1e-3, 1e-2, 1e-1, 1, 10}.
- λ is selected by leave-one-panel-out over the 6 calibration panels; ties go to the larger λ.
- The probe is refit on all of calibration.
- It scores `r2_pooled(pred, Y_out, mean(Y_cal))`.
- It reads `X_out`/`Y_out` only after λ is fixed (X4F_GATES_API §3, isolation test).

**Secondary: nonlinear (the X4-F random-feature family).** The pattern of `experiment/x4f_gates.py::rbf_probe`:
- standardise on calibration;
- bandwidth ℓ = `rbf_bandwidth` (the median pairwise distance among 1,024 calibration rows, stream `rbf_bandwidth`);
- `rbf_map(d, 2048, ℓ, stream rbf)`, i.e. **F = 2,048 features**;
- `nested_ridge` on `rbf_features`, with the same GRID and panels.
- ℓ ≤ 1e-12 gives RBF_DEGENERATE (no value).

**Fixed everywhere:** no width, depth or feature-count search, no ensembles, no layer selection and no test-based tuning. The same families are used for every model, control, t and target.

### 7.3 Splits and scores

| Split | Role |
|---|---|
| cal (6 panels) | Standardisation, bandwidth, λ, coefficients |
| val | Stage-1 gate; development runs of the full pipeline (positive control, shuffle sanity, precision forecast). **Selects nothing registered** |
| test | Opened once in stage 3. `nested_ridge`'s outer arguments receive the test rows |

Probes are fit separately for each (model or control, t ∈ {16, 28} or bin, target, hook, family).

**Scores** (pooled over target columns, SST around the calibration mean):
- R_π = R²(π);
- **C₈** = R²(r₈) (X §9.3);
- R²(T₂[S₂]) and R²(T₃[S₃]).

π is not clipped, so all targets are treated the same way. Descriptive: MAE of π̂, and a reliability table of π̂ in deciles of π. An undefined R² (`R2_UNDEFINED_ZERO_VARIANCE`) counts as missing. A missing required statistic makes the affected analysis unresolved; it is never dropped or counted as a pass (§6, §10.4).

### 7.4 Control fits (§10.1 lists their roles)

All are fit and scored on exactly the same cal, panels and test rows as the model probe.
- **init(s):** the step-0 checkpoint of seed s. The trunk is identical across H1/H2/H3/N, so there is one extraction per seed; test T-TRUNK verifies the equality bitwise.
- **shuffle(m):** one registered permutation of the calibration target rows (stream `shuffle`, per model, t, target, hook and family). Panels are unchanged. The full pipeline runs; scoring is against the true test targets.
- **window8:** the same family on one-hot(w_{t−7..t}), 40 columns, with no model.
- **null(N-s1, N-s2):** C⊕C-trained models, run on the same C/M rows with the same C/M targets (L §6.5).

---

## 8. The length contrast and descriptive bins (MERGE 4; OD-A1 (a))

- **Confirmatory:** Δ_L(s) = C₈(H2-s, t = 28) − C₈(H2-s, t = 16), within the same models. The test is two-sided (§10.4).
- **Why C₈:** it is the share of the beyond-window component captured. That component is exactly what longer histories add or what parity bookkeeping over more crossings may lose, and it is normalised separately at each t.
- **Pairing:** episodes with decision positions at both t = 16 and t = 28 contribute to both, and the bootstrap resamples episodes jointly.
- **Descriptive (with 95% intervals, no multiplicity claim):**
  - R_π(28) − R_π(16) for every H;
  - C₈ and R_π per bin (8–16, 17–24, 25–31), using the §2.4 bin rows;
  - curves over all decision positions t ≤ 31, from the bins plus t = 16 and t = 28.
- **Confounds stated in every length claim:** position identity (learned positional embedding), number of attendable tokens, and the time-dependent prior and start-law artefact. The latter is absorbed into π₈ through prior_{t,8}.

---

## 9. Behavioural tests (MERGE 6)

### 9.1 Routes

- **Direct:** `joint_logits[2]` (H ≥ 2) and `joint_logits[3]` (H = 3), softmaxed over 25 or 125.
- **Autoregressive (AR), every H:** q^{AR}₂(i, j ∣ h) = q₁(i ∣ h)·q₁(j ∣ h·i), from the next-symbol head on the padded row with w_{t+1} := i.
  - No renormalisation; no oracle substitution.
  - AR success under H = 1 does **not** show that the decision activation carries π: the model may re-read the history at t + 1 (D1 §1.3).
- **Native route per arm:** direct for H ≥ 2, AR for H = 1.

### 9.2 Posterior-isolation pair and equal-gap templates

**Canonical pair.** h_A/h_B at t = 11 (`d1_seam.H_A`, `H_B`): oracle pair TV Δ = 1/100 (D1 §3.5(ii)).

**Equal-gap templates (X §11.2; AN §3.2, re-derived by W).** Each template is a pair built as follows:
1. Start from the canonical base, the first 11 symbols with the t = 5 read set to A (A member) or B (B member).
2. The shared first and last reads (t = 1 and t = 9) are each A or B, giving 4 choices.
3. After t = 11, **n = (t − 12)/2 excursions**, each either (σ2, σ3) or (σ0, σ3), and **exactly one σ3 dwell** inserted at one of the n + 1 return-to-column-3 boundaries. All of these lie after the last base read, as the analyst required (AN §6 item 9).

Why the identities hold **[W]**:
- Excursions preserve y in both worlds: 3→2→3 never crosses; 3→0→3 maps y → 2 − y → y in M.
- Each excursion has probability a² in both worlds.
- The dwell maps δ_{(3,0)} to the y-law (2/3, 1/3, 0) by K/c (D1 Lemma 1′), the same in both worlds and for both members.
- The likelihood ratio, and hence π = 1/4 vs 3/4, is unchanged.
- By Theorem F, TV(J_C, J_M) = (a²/2)(2/3) = 1/75, and by F3 the pair TV is ½ · 1/75 = **1/150**. The distant-marginal pair TV is also 1/150 (F2, δ_C = δ_M = 2/3).
- For templates (t ∈ {16, 28}) the final 8-symbol windows are identical, because the differing read is at position 5 ≤ t − 8. The canonical t = 11 pair is different: its final window w₄..w₁₁ contains position 5, so its members' windows differ (G0-TPL).

Template counts:
- t = 16: n = 2, 4 × 2² × 3 = **48** templates, all evaluated.
- t = 28: n = 8, 4 × 2⁸ × 9 = **9,216** templates; **256** are sampled without replacement by the `templates` stream. Their token hashes are frozen in the stage-0 report.

All are gated exactly in G0-TPL. Templates are deterministic challenges, not seed replicates. Their natural probability is negligible, so they never stand in for natural coverage.

### 9.3 Pair scores and criteria (X §11.3)

For a pair (a, b):
- d = J₂(a) − J₂(b) and d̂ = q₂(a) − q₂(b);
- Δ = ½‖d‖₁;
- E_contrast = ½‖d̂ − d‖₁ / Δ.

A pair is **reproduced** iff E_contrast ≤ 0.5 and the predicted pair TV ½‖d̂‖₁ ∈ [0.5Δ, 1.5Δ]. **Absolute resolution** (reported separately) requires both individual TV(q₂, J₂) < Δ/2.

**BEHAVIOUR(H, t) for a model** holds iff the canonical pair is reproduced and ≥ 90% of that t's templates are reproduced, on the native route. A cell has BEHAVIOUR(H, t) iff ≥ 3 of 4 seeds do.

### 9.4 Natural-distribution behaviour (primary behavioural measure)

On test decision rows at t = 16 and t = 28:
- **β₂** = Σ r·d / Σ d². Here d = T₂ on {(σ2,A) − (σ2,B), (σ0,A) − (σ0,B)} (oracle), and r = the model's two-step law on the same contrasts minus J₂^{½} on the same contrasts.
- It is computed on the direct route (H ≥ 2) and the AR route (all H; written β₂^{AR}).

Descriptive:
- TV(q₂, J₂), the distant-marginal TV, and oracle excess losses KL(Q₁ ‖ q₁) and KL(J₂ ‖ q₂);
- joint-head first-symbol marginal against the next-symbol head;
- horizon-3 counterparts for H = 3;
- natural "history-matched predictive pairs": up to 128 disjoint test pairs with equal 8-symbol suffixes, |Δπ| ≥ 0.1 and J₂ TV ≥ 0.001, chosen in fixed hash order (X §11.4). These are not called posterior-isolation pairs unless their beliefs are equal.

The descriptive history-matched pairs are selected using test-set oracle quantities under the frozen rule. They are not an independent confirmatory sample and cannot select or rescue a model, probe, threshold or primary outcome.

---

## 10. Controls, decision rules, precision, gate table and stop rules

### 10.1 Controls (MERGE 7; L §6.5; X §9.4)

| Control | Implementation | Role |
|---|---|---|
| Step-0 checkpoint | init(s), §7.4 | ctrl term |
| Label shuffle | shuffle(m), §7.4 | ctrl term, plus a validity check: R² ≤ 0.05 (point) for every model at the primary hook, t ∈ {16, 28} and target π |
| 8-symbol window | window8, §7.4 (empirical) and π₈ / Q₁^{(8)} (exact, §3.5) | ctrl term; C₈ residual; β₁⁽⁸⁾ |
| C⊕C-trained model on C/M histories | null(N-s1, N-s2), §7.4 | ctrl term (mean of the 2 null seeds) |
| Oracle ceilings | §3.6 | Positive control (validity) and wording rule |
| C⊕C pipeline null | (i) oracle π ≡ ½ on stage0N (G0-NUM); (ii) the linear probe on N-model `resid_post_3` at decision positions t ∈ {16, 28} of valN/testN, fitted to the arbitrary block tag Z_N on valN (6 panels) and scored on testN: the 95% upper bound of R² must be ≤ 0.02. The 95% upper-bound criterion applies separately to each combination of null model N-s1/N-s2 and position t=16/28. All four checks must pass; pooling or averaging cannot substitute for an individual check. | Validity |
| Leakage checks | Learner receives only `PublicTokenDataset`; target-perturbation and causality tests (§11.4); no probe fit on test (`RidgeProbe` refuses "test"; `nested_ridge` isolation) | Validity (S9) |

**ctrl_X(m, t)** = max{R_X(init(s)), R_X(shuffle(m)), R_X(window8), ½[R_X(N-s1) + R_X(N-s2)]}, for target X ∈ {π, r₈, T₂, T₃}, same family, same hook, same t and same test rows. Within each bootstrap draw, every term uses the same resampled rows.

**Validity.** If a positive control, the shuffle validity check, the pipeline null or a leakage check fails for the primary analysis, the outcome is PIPELINE_INVALID (rule 3). A failure confined to a secondary family, target or hook invalidates only that secondary result.

### 10.2 Per-model flags (test pool, step 10,000, `resid_post_3`, linear family)

| Flag | Rule |
|---|---|
| carries_π(m, t) | R_π − ctrl_π ≥ 0.15 **and** the 95% lower bound of (R_π − ctrl_π) > 0.05 |
| low_increment_π(m, t) | R_π − ctrl_π < 0.05 (point estimate) |
| learned(m) | §6, recomputed on test |
| β₂ pass(m, t, route) | β₂ ≥ 0.30 and its 95% lower bound ≥ 0.15 |
| precision_ok(m) | 95% half-width ≤ 0.03 for R_π and ≤ 0.05 for C₈, at t = 16 and t = 28 |

`low_increment_π` means only that the point estimate of the registered control-adjusted R² increment is below 0.05. It is not evidence that π is absent, not linearly decodable, or unused. High absolute recovery shared with a control can satisfy this flag.

Neither carries nor low_increment → "intermediate". X's descriptive class POSTERIOR_RECOVERED (R_π ≥ 0.50 with lower bound > 0.25) is reported per cell and gates nothing.

### 10.3 Precision method

- **Per model:** episode-cluster percentile bootstrap over test episodes, **B = 2,000** (stream `boot`). Probes are fit once; predictions are resampled. Intervals come from `analysis.percentile_interval` (2.5%, 97.5%).
- **Paired differences** (model against control, t = 28 against t = 16) use the same resampled episode indices.
- **Confirmatory inference:** condition on the four registered training datasets, fitted model pairs, calibration data and fitted probes. The estimands are the equal-weight mean contrasts across these four model pairs on fresh C/M episodes. Use B=20,000 episode-cluster bootstrap draws. In each draw, resample common episode IDs once, retain all four seed pairs, apply each position’s registered decision mask, recompute each seed’s scores, and average the four contrasts. Preserve H and position pairing.

  Resampling the four seed blocks may be reported descriptively, together with individual seed results. It supplies no confirmatory p-value or population-of-training-seeds confidence claim.
- **Reported separately:** evaluation-sampling uncertainty, the spread across the 4 seeds, and a split-half (panels 1–3 vs 4–6) probe-refit difference for probe-fit variability.
- **No samples or seeds are added after results.** A precision miss gives the PRECISION_LIMITED qualifier.

### 10.4 Two confirmatory contrasts conditional on the four registered model pairs: Bonferroni family, nominal asymptotic family-wise α=0.05.

**C-HOR (horizon, one-sided at α = 0.025).** Δ_H(s) = R_π(H2-s, 28) − R_π(H1-s, 28). **Supported** iff all of:
- mean over s ≥ 0.10;
- the episode-cluster 2.5th percentile > 0;
- Δ_H(s) > 0 in ≥ 3 of 4 seeds.

**C-LEN (length, two-sided at α = 0.025).** Δ_L(s) = C₈(H2-s, 28) − C₈(H2-s, 16).
- **LENGTH_GAIN** iff mean ≥ 0.10, the episode-cluster 1.25th percentile > 0, and Δ_L(s) > 0 in ≥ 3 of 4 seeds.
- **LENGTH_LOSS** iff mean ≤ −0.10, the episode-cluster 98.75th percentile < 0, and Δ_L(s) < 0 in ≥ 3 of 4 seeds.
- Otherwise **LENGTH_NOT_DETECTED**.

The multiplicity claim covers these two contrasts only. It does not cover every per-model flag, outcome category, layer, target or probe family. Generalization across training seeds is descriptive.

A missing required H1/H2 model, control prediction or defined score makes the affected confirmatory contrast UNRESOLVED. Do not average fewer than four seeds or omit unavailable control terms.

C-LEN receives LENGTH_UNRESOLVED if any required H2 model lacks the registered C₈ precision at either position, independently of which main outcome fires.

(Ruling D1: LENGTH_UNRESOLVED takes precedence over LENGTH_GAIN, LENGTH_LOSS and LENGTH_NOT_DETECTED, even when the GAIN or LOSS criteria are met. An UNRESOLVED C-HOR is neither "supported" nor "not supported" in §10.5.)

**Secondary (descriptive, 95% intervals, no multiplicity claim):**
- R_π(H3) − R_π(H2) and R_π(H3) − R_π(H1) at t = 28;
- R²(T₂): H2 − H1 at t = 28;
- R²(T₃): H3 − H2 at t = 28;
- all of the above for the random-feature family and the layer sweep;
- the t = 16 versions of C-HOR;
- the per-bin curves.

### 10.5 Ordered decision rules (the first match applies; outcomes as in §1.4)

1. S0 or S1 failure → INVALID. S2 → CONSTRUCTION_FAIL. S3 → FEASIBILITY_NO_GO.
2. S4 (neither H3-s1 nor H3-s2 has a defined PASS on val, §6): both models have defined FAIL results → **NOT_LEARNED**; otherwise (at least one required evaluation unresolved) → **LEARNING_UNRESOLVED**. The remaining models are not trained.
3. A primary-analysis validity failure (§10.1) → **PIPELINE_INVALID**.

For each arm, L is TRUE when at least three models have defined PASS results, FALSE when PASS plus UNRESOLVED totals fewer than three, and otherwise UNRESOLVED. Missing or INVALID models retain the registered failing convention. If an unresolved L1/L2 prevents determining the applicable rule-4 branch, report LEARNING_UNRESOLVED.

4. Let L1, L2 and L3 be the value of L for the H1, H2 and H3 arms, from learned(m) recomputed on test (§6).
   - L1 FALSE and L2 TRUE → **MULTISTEP_ENABLES_LEARNING**.
   - L1 FALSE and L2 FALSE → **LEARNING_UNRESOLVED**. This is also the outcome when only L3 is TRUE, since every primary contrast involves H1 and H2.
   - L1 TRUE → continue.
   - L1 UNRESOLVED, or L1 FALSE with L2 UNRESOLVED: the branch cannot be determined → **LEARNING_UNRESOLVED** (paragraph above).
5. C-HOR supported, and at least three identical seed indices satisfy all three conditions: Δ_H(s)>0, carries_π(H2-s,28), and low_increment_π(H1-s,28) → **HORIZON_DEPENDENT**.
6. C-HOR supported and carries_π(H2, 28) in ≥ 3 of 4 seeds → **HORIZON_ENHANCED**.
7. C-HOR resolved and not supported, carries_π(H1, 28) in ≥ 3 of 4 seeds, and carries_π(H2, 28) in ≥ 3 of 4 seeds → **CARRIED_WITHOUT_HORIZON_EFFECT**.
8. low_increment_π(H2, 28) in ≥ 3 of 4 seeds, and β₂ pass(H2, 28, direct) in ≥ 3 of 4 seeds → **PREDICTIVE_WITHOUT_LINEAR_POSTERIOR**.
9. low_increment_π(H1, 28) and low_increment_π(H2, 28) each in ≥ 3 of 4 seeds, rule 8 not met, precision_ok for every H1 and H2 model, and all controls valid → **NOT_RECOVERED_WITH_REGISTERED_PROBES**.
10. Otherwise → **INCONCLUSIVE**. This includes C-HOR supported without carries in ≥ 3 of 4 seeds, an UNRESOLVED C-HOR that matches no later rule, and split seeds.

**Qualifiers (outcomes 4–10).**
- LENGTH: the C-LEN result (LENGTH_GAIN, LENGTH_LOSS, LENGTH_NOT_DETECTED or LENGTH_UNRESOLVED, §10.4).
- PRECISION_LIMITED: precision_ok fails for any model entering the rule that fired. It turns outcome 9 into INCONCLUSIVE.
- WORLD_CONDITIONAL_CEILING: the world-conditional ceiling at t = 28 is ≥ 0.30.
- CAVEAT_REREAD: low_increment_π(H1, 28) in ≥ 3 of 4 seeds and β₂^{AR}(H1, 28) pass in ≥ 3 of 4 seeds.
- BEHAVIOUR(H, t) for t ∈ {11 (canonical only), 16, 28}.

Every threshold above is fixed before any data. Comparisons are strict exactly as written: ≥ for effect thresholds, > 0 or < 0 for interval bounds. A missing or INVALID model counts as failing every per-seed condition; a confirmatory contrast that requires it is UNRESOLVED (§10.4). An undefined learnability statistic or interval of a present model makes its learned(m) UNRESOLVED, not a defined FAIL (§6). Secondary results never change the primary outcome.

### 10.6 Gate table, in execution order

| # | Gate | Data | Pass condition | On failure |
|---|---|---|---|---|
| 1 | S0 bindings | — | Protocol hash equals the freeze record; request bound; execution commit pinned and recorded; protected-path diff from `2babe9d` contains only §11.3-authorized changes (§11.3); dispatch identities verified (§11.3, ruling D6); master freshness (§2.6) | INVALID, do not run |
| 2 | Preflight | — | Golden-hash test (§4.6); unchanged suites `tests/{learner,activations,experiment,dataset,oracle,oracle_profile,d1_seam,world,process}`; new tests (§11.4); `tools/check_file_sizes.py`; `tools/check_imports.py` | INVALID (S1) |
| 3 | G0-FIX | D-1 exact | §5.2 | CONSTRUCTION_FAIL (S2) |
| 4 | G0-NUM | stage0, stage0N | §5.2 | CONSTRUCTION_FAIL (S2) |
| 5 | G0-TPL | exact | §5.2 | CONSTRUCTION_FAIL (S2) |
| 6 | G0-POS | stage0 | R² ≥ 0.99 | CONSTRUCTION_FAIL (S2) |
| 7 | G0-FEAS | stage0 | All six gates at t = 16 and t = 28 | FEASIBILITY_NO_GO (S3) |
| 8 | Stage 1 learnability | val, W1 | Defined PASS of learned for ≥ 1 of H3-s1, H3-s2 (§6) | NOT_LEARNED if both are defined FAIL; otherwise LEARNING_UNRESOLVED (S4) |
| 9 | Stage 2 training | — | 12 models finished, finite | Per-model INVALID (S5); cost stop (S6) |
| 10 | Stage 3 validity | val, then test | §10.1 controls valid | PIPELINE_INVALID (rule 3) |
| 11 | Precision | test | §10.2 | Qualifier |
| 12 | Decision rules | test | §10.5 | — |

### 10.7 Stop rules

| Rule | Trigger | Action |
|---|---|---|
| S0 | Not frozen; a protocol or request hash mismatch; an execution commit not pinned and recorded; a protected-path change from `2babe9d` not authorized by §11.3; a dispatch-identity mismatch (§11.3); a seed-master collision | Do not run |
| S1 | Preflight failure | INVALID; nothing scientific runs |
| S2 | G0-FIX, G0-NUM, G0-TPL or G0-POS fails | CONSTRUCTION_FAIL; preserve the discrepancy; escalate; no edits |
| S3 | A G0-FEAS gate fails at either t | FEASIBILITY_NO_GO; no subset training, no world switch, no pool growth |
| S4 | Stage 1 has no defined PASS (§6) | NOT_LEARNED if both stage-1 models have defined FAIL results; otherwise LEARNING_UNRESOLVED. The remaining 12 models are not trained; no retuning inside D-2a |
| S5 | NONFINITE_LOSS; an infrastructure interruption | NONFINITE: that model is INVALID with no retry, and it counts as failing. Interruption: one logged deterministic rerun from scratch under the same seed and thread count (the Trainer has no resume state) |
| S6 | Per-model CPU > 3.5 CPU-h; stage ceilings (preflight 1, stage 0 1, stage 1 7, stage 2 42, stage 3 6 CPU-h); total 57 CPU-h; job memory > 12 GiB or a training process > 3 GiB. Enforcement (§11.3): job memory by the Job Object; per-model CPU, per-process memory and the stage and total budgets by the D2A tools supervisor, which labels polling-based limits and records their polling interval | Stop; INCOMPLETE; report partial status |
| S7 | A production change beyond §4.5 is needed; a tools file > 400 lines with no remaining pre-authorised file (§11.3) | Stop and escalate before writing |
| S8 | Owner STOP; usage limits; disk below C: 2 GB or X: 30 GB | Stop; resume only under the same frozen specification |
| S9 | Access to test tokens, targets, activations, predictions or scientific summaries before stage 3, except the explicitly authorized generation, integrity hashes and aggregate coverage counts of §5.1; fitting or tuning a probe on test; using Z as a target for a C/M model; or providing a non-public artifact to the learner | INVALID (leakage) |

No scientific early stopping, best-seed selection, grid expansion, objective change, template change, hook change or probe change is allowed after any result.

---

## 11. Reuse, footprint, independence and CPU scenarios

### 11.1 Reuse claims, verified against the code at @2babe9d

| Claim | Verified signature or behaviour |
|---|---|
| D-1 world and kernels | `tools/d1_seam/d1_seam.py`: `build_worlds()`, `float_model(worlds=None)` → keys `T_C, T_M, E, T, E_mix, mu, mu_C, mu_M, pi_C, pi_M`; `exact_model(variant)` with `"N1"`; `exact_history(history, variant="frozen", model=None)`; `parity_profile(h)` → (par, odd); `tv`; constants `H_STAR, H_A, H_B, H_EDGE, H_MAX`, `S0..B` |
| Sampler | `dataset/sampler.py::HMMSampler(T, E, pi, layout).sample(n, rng)` → (tokens uint8 [n,33], states int16 [n,33]). The start law is a plain argument with no stationarity check |
| Layout | `contracts/layout.py::SequenceLayout` (n_obs 33, context 32): `model_inputs(tokens, V)`, `targets(tokens)` |
| Loader | `dataset/public.py::PublicTokenDataset(obs, layout)`; `assert_public` |
| Filter | `oracle/_filter.py::BayesFilter(T, E, pi).run(tokens)` → `FilterResult(b [R,P,N], q [R,P+1,V], log_evidence, ce)`; `check_tokens(max_len=33)` |
| Futures | `oracle/_futures.py::FutureOperator(T, E)`: `F1(b)`; `F2(b)` [R,V,V] joint with a 1e-12 marginal check; `observability_matrices(k_max)` (stacked Gⱼᵀ, earliest symbol outer) |
| Window posterior | `tools/x4_oracle_profile/oracle_profile.py::suffix_posterior(T, E, pi, tokens, K)`: forward recursion from the given `pi`, last K columns, no stationarity check in `_model_arrays` |
| Learner | `learner/model.py::TransformerLM(cfg)`, `forward(inputs, *, return_hooks=())` → `ModelOutput(logits, hooks)`; `check_causal`; `learner/trainer.py::Trainer(model_cfg, train_cfg, seeds, run_key)`, `fit(train, dev, on_checkpoint)`, `lm_loss`; `learner/stage.py::serialise_state`, `load_model` (strict) |
| Seeds | `contracts/ids.py::SeedTree(master).seed(name, *scope)`, `.generator(name, *scope)` |
| Checkpoint pattern | `experiment/x5g1t_train.py::checkpoint_callback` (copied into tools with run_id and horizon added; the original is not modified); `contracts/_schemas_results.py::Checkpoint` |
| Probes | `experiment/x4f_probe.py::nested_ridge(X_cal, Y_cal, panel_cal, X_val, Y_val, grid=GRID)`, `GRID = (1e-3, 1e-2, 1e-1, 1.0, 10.0)`; `analysis.{standardizer, r2_pooled, rbf_bandwidth, rbf_map, rbf_features, kl_rows, percentile_interval}`; `prediction.RidgeProbe` (refuses "test"); the X4-F random-feature pattern `experiment/x4f_gates.py::rbf_probe` with `N_RBF = 2048` |
| Meter | `tools/x4_oracle_profile/meter.py` (Job Object; `--max-cpu`, `--max-wall`; forces thread variables to 1 for its child; `OUTPUT_CAP` over `OUT`); `winjob.MEMORY_CAP`; the store-local rebinding pattern of `d1-seam-oracle-store/d1_meter_bind.py`. Re-checked at @73e7a8e for v2: `--max-cpu` is compared, every 0.25 s poll, with the CPU of the whole Job Object (all descendants), so it is an aggregate per-meter-run limit; `make_job` sets only `JobMemoryLimit = MEMORY_CAP` (aggregate), with no per-process limit; the job-0014 identities `controls.JOB_ID`, `controls.TASK_SHA256` and `meter.WORKER_SESSION` are module names, and `lock_refusal` checks the RUN.lock session against `WORKER_SESSION`; HOLD never kills, and the runtime's safe-boundary check waits |
| Not used, and why | `ActivationExtractor` (position 32 and `HistoryIndex` only); `LearnerStage` (no injection; this design trains through `Trainer` directly, as x5g1t does); `validate_process` (rejects μ) |

### 11.2 Six-field reuse assessment

| Field | Assessment |
|---|---|
| **1. Existing functions and artifacts, used unchanged** | Everything in §11.1: the D-1 world module; `HMMSampler`, `SequenceLayout`, `PublicTokenDataset`, `ObservationSet`; `BayesFilter`, `FutureOperator`; `suffix_posterior`; `TransformerLM`, `Trainer` (default path), `serialise_state`, `load_model`; `SeedTree`, `ArtifactStore`, `Checkpoint`; `nested_ridge`, the X4-F random-feature helpers, `r2_pooled`, `kl_rows`, `percentile_interval`; the job-0014 meter through a store-local binding |
| **2. Genuinely missing capability** | (a) The Trainer injection point and direct joint heads with their loss (approved, OD-A2). (b) Activations at arbitrary positions. (c) D-2a targets: T₂, T₃, supports, window priors, ceilings, incentives, the band-edge β₁, the equal-gap templates. (d) Pool and seed orchestration with parallel waves. (e) Behavioural scoring, bootstrap, flags and the outcome table |
| **3. Smallest change** | **Production:** ≈ 8 lines in `learner/trainer.py` plus a new `learner/multihorizon.py` (≤ 150 lines). Nothing else in `src/`: contracts, dataset, oracle, activations, world and process are unchanged (§2.2). **Tools:** `tools/d2a/` with `API.md` written first and at most 5 modules of ≤ 400 lines each: `d2a_world.py` (process assembly, pools, seed map, templates), `d2a_targets.py` (oracle targets, ceilings, stage-0 gates), `d2a_train.py` (waves, the callback, threads, meter binding glue, the resource supervisor of §11.3), `d2a_eval.py` (`position_activations`, probes, behaviour), `d2a_decide.py` (bootstrap, flags, rules, report) |
| **4. Stable interfaces and invariants** | The default Trainer path is byte-identical for the registered fixtures in the bound environment (§4.6), with operation order checked by source review. `SequenceLayout` stays 33/32 with BOS = V. Hook names and semantics are unchanged. Parameter names are unprefixed, so the weight-decay groups are unchanged. Trunk initialisation is identical across H for a seed. Checkpoint config includes the horizon. Row-vector convention; emit-then-transition; μ never enters `TransitionSpec`; ids 12z + 3x + y; `E_mix` = vstack(E, E). `tools/d1_seam` is not edited. Probes never fit on test |
| **5. Relevant regression checks** | Existing: `tests/learner` (L01–L10, L05b, L06b, weight-decay groups), `tests/activations`, `tests/experiment`, `tests/dataset`, `tests/oracle`, `tests/oracle_profile`, `tests/d1_seam`, `tests/world`, `tests/process`; `check_imports.py`; `check_file_sizes.py`. New: §4.6 and §11.4 |
| **6. Next plausible extension (not built now)** | D-2b (12×12, A₂/A₃ staircase; MERGE 12) reuses `multihorizon.py` with V = 16 marginal or joint heads, after an independent re-derivation of L's [L-new] values. D-2c (training context 64) would need versioned contract, dataset, oracle and activations changes under its own protocol (AN §3.1); it is not requested. No generic world or emission framework |

### 11.3 Code footprint and bindings

- **Commit binding (ruling D5).** The reviewed reference is R=`2babe9d`. At dispatch, pin and record the exact execution commit H. Across the protocol’s protected source, configuration, documentation, helper and test paths, the R→H diff must contain only the changes authorized by §11.3. The existing Trainer may change only as specified in §4.5; other reused existing files and existing tests remain unchanged. New files are restricted to the §11.3 allowlist. Unrelated main changes outside the protected paths do not invalidate this binding. S0 verifies the complete protected-path diff against this allowlist; it does not require a blanket empty diff.

  In this binding R and H name commits. Here H is not the objective horizon, and R is not a row count.
  - **Protected paths:** `src`; `configs/stages.yaml`; `docs/proposals/X4F_EXECUTION_PROTOCOL_V2.md` and `docs/proposals/X4F_GATES_API.md`; `tools/d1_seam`, `tools/x4_oracle_profile`, `tools/check_imports.py`, `tools/check_file_sizes.py` and `tools/d2a`; `tests/learner`, `tests/activations`, `tests/experiment`, `tests/dataset`, `tests/oracle`, `tests/oracle_profile`, `tests/d1_seam`, `tests/world`, `tests/process` and `tests/d2a`.
  - **Allowlist (the changes authorized by §11.3):**
    - `src/topo_pilot/learner/trainer.py`, modified only as specified in §4.5;
    - new `src/topo_pilot/learner/multihorizon.py`;
    - new `tools/d2a/*`;
    - new `tests/learner/test_multihorizon.py`, `tests/learner/test_trainer_golden.py`, `tests/learner/golden_default_trainer.json`;
    - new `tests/d2a/*`.
  - **S0 check:** `git diff --no-renames --name-status R H -- <protected paths>` may list only allowlisted entries: `M` for `trainer.py` and `A` for the new files. The `trainer.py` change is checked against §4.5 by source review. Any other entry fails S0.
- **File limits.** Every file ≤ 400 lines (`check_file_sizes.py`). trainer.py goes from 200 to ≈ 208 lines. More than 5 tools modules, or a 6th needed, triggers S7.
- **Store:** `X:/Downloads/projects/topo-pilot/d2a-store/`, outside the repository: `ArtifactStore` with `LocalFSBackend`, the meter ledger, logs and reports.
- **Meter binding** `d2a-store/d2a_meter_bind.py` rebinds module names only, following D-1's pattern:
  - `meter.OUT` = the store, plus the ledger, lock, emergency, active and log paths;
  - `meter.CAP_S = meter.STOP_NEW_S = inf` (CPU measured; the meter enforces only its aggregate per-run `--max-cpu`; individual-model, stage and total budgets are enforced by the D2A tools supervisor, below);
  - `meter.OUTPUT_CAP = 4 GiB`;
  - `winjob.MEMORY_CAP = 12 GiB`.

  The store-local binding also sets `controls.JOB_ID` and `controls.TASK_SHA256` to the dispatched D2A job and exact task digest, and `meter.WORKER_SESSION` to the authorized executing worker. The lock identity must match. These identities are filled in at dispatch (ruling D6). These bindings are verified before launch; the inherited job-0014 identities are never used.

  Rebinding `winjob.MEMORY_CAP` enforces aggregate Job Object memory only. The unchanged meter does not enforce the 3 GiB training-process limit or 3.5 CPU-hour individual-model limit. The D2A tools supervisor must enforce those limits separately, using per-process CPU accounting and a process-memory limit or explicit monitoring. Any polling-based limit is labelled as such and its polling interval is recorded. Every descendant remains inside the enclosing metered Job Object.

  All stages, including preflight, sampling, extraction and probes, are charged. Before each launch and during execution, enforce the remaining stage and total budgets; a wave’s aggregate limit does not replace individual-model limits. Check the owner’s disk floors and propagate STOP and malformed-control failures. Preserve the existing safe-boundary HOLD/resume behaviour through the checkpoint callbacks and analysis boundaries.

  Training children set their thread environment before numerical work, then assert two intra-op threads and one inter-op thread. The parent performs supervision only. At most three training children run concurrently.
- **Output budget [W]:**
  - checkpoints ≈ 3.2 MB each (798,976 × 4 B), ≈ 9.6 MB at the final step with Adam state, so ≈ 25.6 MB per model and ≈ 0.36 GB for 14 models;
  - training token sets ≈ 52 MB (6 × 2¹⁸ × 33 B = 51.9 MB **[E]**); all token pools together are ≈ 61 MB (1,859,584 episodes × 33 B **[E]**), before private state sidecars;
  - these estimates do not bound the full output (see below).

  Persist row-level predictions needed for primary contrasts, their controls and registered behavioural analyses. For secondary and descriptive fits, compute intervals transiently and persist scores, interval summaries, selected λ, seeds, fold errors and prediction hashes. The static output manifest must include private sidecars, reports and logs as well as checkpoints. The approximately 0.36 GB checkpoint estimate does not establish that the full analysis fits below 4 GiB.

### 11.4 Test-author independence and required new tests

- `tools/d2a/API.md` is committed first. It names functions, shapes, streams, id offsets and report keys and changes no scientific choice; the protocol wins on any conflict. It includes a static fit manifest counting every registered fit, reusable computation, prediction array and bootstrap (§11.5), and the static output manifest (§11.3).
- `tests/d2a/` and `tests/learner/test_multihorizon.py` are written **from this frozen protocol and API.md only, before the module code**, by an author other than the implementer. Independence is recorded in `tests/d2a/AUTHORSHIP.md` (D-1 practice).
- The test file's reference computations do not import the module's own target code.

Required tests:

| Id | Test |
|---|---|
| T-GOLD | §4.6, byte-identical default path for the registered fixtures, with separate goldens at one and two intra-op threads (one inter-op thread) and the recorded environment |
| T-TRUNK | `MultiHorizonLM(cfg, H, seed)` under a torch seed has trunk parameters and logits bitwise equal to `TransformerLM(cfg)` under the same seed, for H = 2 and 3. Step-0 checkpoints of H1-s, H2-s and H3-s have bitwise-equal trunks (Trainer path) |
| T-HEAD | The k = 2 head init is equal between H = 2 and H = 3 with the same `aux_seed` |
| T-CAUS | Perturbing input position j leaves next-symbol and joint logits at positions < j unchanged (≤ 1e-6) |
| T-TARGET | Perturbing tokens after p changes neither `resid_post_3` nor any logit at p |
| T-LOSS | On a hand-built batch, `joint_index` and `multi_horizon_loss` match hand values. Positions p > 33 − k are excluded. H = 1 reduces exactly to `lm_loss` |
| T-GRAD | CE₂ alone gives a non-zero gradient on trunk parameters through position p |
| T-RNG | Global torch RNG untouched by `Trainer.fit` with the factory (L05b analogue) |
| T-LOAD | `load_multi_horizon` round-trip reproduces logits and joint logits, returns CPU eval mode and leaves the global RNG untouched. A mismatched horizon, a missing or unexpected head, an incompatible shape or a malformed state raises `StageFailure(INVALID_CONFIG)`; horizon-1 checkpoints load through `load_model` |
| T-DECAY | The weight-decay groups of MultiHorizonLM equal TransformerLM's, plus the joint matrices |
| T-PAD | Padding after t changes no activation or logit at positions ≤ t |
| T-FIX | The D-2a float targets reproduce `exact_history` at the D-1 named histories (G0-FIX tolerances) |
| T-SUPP | T₂ and T₃ vanish off S₂ and S₃; the S₃ list equals an independent path enumeration |
| T-TPL | Template construction counts (48; 9,216 before sampling) and the exact identities at a hand-checked template per t, including identical final 8-symbol windows for t = 16 and t = 28 template pairs. The canonical t = 11 pair is not required to have identical final windows (its members differ at position 5) |
| T-PRIOR | prior_{t,m} = μT^{t−m_t} with m_t = min(m, t); π_t with m = t equals the full filter; for every t ≤ 8 the window-8 posterior and Q₁^{(8)} equal the full-history oracle |
| T-BETA | β₁ and β₂ on synthetic inputs: 1 for the oracle, 0 for π-blind |
| T-RULES | The §10.5 rule order on synthetic flag tables, including the missing-seed-fails convention, the UNRESOLVED confirmatory contrasts and LENGTH_UNRESOLVED (§10.4), and the matched-seed condition of rule 5. Also: learned(m) as defined PASS, defined FAIL or UNRESOLVED, where an undefined statistic or interval never yields a defined FAIL (§6); the stage-1 branches (GO on at least one defined PASS; NOT_LEARNED on two defined FAILs; LEARNING_UNRESOLVED when neither passes and a required evaluation is unresolved); the arm value L as TRUE, FALSE or UNRESOLVED, with missing or INVALID models failing; every rule-4 combination, including LEARNING_UNRESOLVED when an unresolved L1/L2 leaves the branch undetermined; LENGTH_UNRESOLVED taking precedence over LENGTH_GAIN and LENGTH_LOSS (ruling D1); and a pipeline-null failure when any one of the four N-model × position checks fails (§10.1, ruling D3) |
| T-SEED | The seed map is deterministic; the masters are fresh; streams are disjoint |
| T-RESOURCE | verify dispatch-identity binding; rejection of an incorrect identity; individual CPU and process-memory enforcement; aggregate memory enforcement; stage/total budget accounting; disk-floor handling; and STOP/HOLD propagation. These checks do not modify real mailbox records. |

### 11.5 CPU and wall-time scenarios (from E4; unvalidated for D-2a)

**Basis (measured).**
- E4 training ran at `torch_threads: physical_cores` (`configs/stages.yaml`), which is 6 on this host (i7-10750H). The coordinator's basis is **≈ 14 min wall per 5k-update run**.
- The 17 E4 `wall_time_s` records span 788–1,290 s (13.1–21.5 min), with median 921 s (15.4 min) **[W]**. They are wall-time records, not measured D-2a CPU consumption.
- Cross-check anchor: job 0013 realised 2,318–2,822 CPU-s per 5k updates single-threaded (X §16), i.e. 0.46–0.56 CPU-s per update.
- D-2a differences: V = 5, and joint heads add ≈ 2.4% FLOPs per position [W] (2 × 19,200 against 2 × ≈ 0.79M). Both are negligible.

**Per model (10k updates).**

| Quantity | Value |
|---|---|
| Wall time at E4's 6-thread rate (14-minute anchor) | 2 × 14 = **28 min** [W] |
| CPU at the 14-minute anchor, six continuously busy threads (28 min × 6) | **2.8 CPU-h** [W] |
| CPU at the E4 median and maximum, six continuously busy threads (2 × 921 s × 6; 2 × 1,290 s × 6) | **≈ 3.07 and ≈ 4.30 CPU-h** [E] |
| CPU, lower anchor (job 0013 single thread: 2 × 2,318–2,822 s) | **1.29–1.57 CPU-h** [W] |

At the assumed 14-minute anchor, doubling updates and assuming six continuously busy threads gives 2.8 CPU-hours per model. The corresponding values at the historical median and maximum are approximately 3.07 and 4.30 CPU-hours. Thus 3.5 CPU-hours is an operational cutoff, not a ceiling guaranteed to accommodate the historical timing range.

**Wall time with 3 × 2 threads.** Under the assumed linear allocation model, a two-thread training takes three times its six-thread reference duration. W1 still assigns only two threads to each of its two models, so it leaves two cores unused; it does not finish in two-thirds of a three-model wave’s time. At the 14-minute-per-5k anchor, every wave takes approximately 84 minutes, giving 5×84=420 minutes, or 7.0 hours. Using the recorded E4 median gives approximately 7.7 hours; using its maximum gives approximately 10.8 hours. These are scaling scenarios, not measured D2A bounds.

(Editor's check **[E]**: 3 × 28 = 84 min; 5 × 84 = 420 min = 7.0 h. Median: 3 × 2 × 921 s = 5,526 s per wave, × 5 = 27,630 s ≈ 7.68 h. Maximum: 3 × 2 × 1,290 s = 7,740 s per wave, × 5 = 38,700 s = 10.75 h. The longest wave, 7,740 s ≈ 2.15 h, is inside the 3 h `--max-wall`.)

**Totals.**

| Stage | Work | Scenario CPU-h (unvalidated) | Ceiling CPU-h |
|---|---|---|---|
| Preflight | All suites, golden tests, new tests | 0.3–0.6 | 1 |
| 0 | Filters and futures on 65,536 + 16,384 episodes; window priors; exact Fraction checks on 2 + 48 + 256 template pairs and the D-1 fixture | 0.1–0.3 | 1 |
| 1 | 2 models | 2.6–5.6 between the two anchors; ≈ 6.1 at the E4 median and ≈ 8.6 at the E4 maximum [E] | 7 |
| 2 | 12 models | 15.5–33.6 between the two anchors; ≈ 36.8 at the E4 median and ≈ 51.6 at the E4 maximum [E] (a counterfactual: under the E4-maximum scenario stage 2 would not start; see below) | 42 |
| 3 | 18 extractions (14 final + 4 step-0) over cal + val + test (147,456 episodes each), plus emergence subsets; the registered probe grid (below); behaviour; bootstrap (2,000 per model; 20,000 episode-cluster draws for the confirmatory contrasts) | Unvalidated | 6 |
| **Total** | | **Withdrawn as a completion forecast** | **57** |

Under the E4-maximum scenario, a W1 training would reach the 3.5 CPU-hour cutoff before 10k updates. Stage 1 would stop INCOMPLETE under S6, and stage 2 would not start. The stage-2 maximum-cost figure is a counterfactual extrapolation for its twelve models.

The registered final-model grid alone contains 14 models × 5 position strata × 4 targets × 6 hooks = 1,680 fits per family, before initialization, shuffle, window, oracle-ceiling and emergence analyses. The previous estimates of approximately 300 random-feature and 600 linear fits are withdrawn. The API includes a static fit manifest counting every registered fit, reusable computation, prediction array and bootstrap.

Stage-3 CPU cost is unvalidated. Its 6 CPU-hour ceiling remains operational and may produce INCOMPLETE. The all-in 20–44 CPU-hour range, 32 CPU-hour central estimate and 8–11 hour elapsed estimate are withdrawn as completion forecasts. The total operational ceiling remains 57 CPU-hours.

- Per-model cutoff: 3.5 CPU-h (1.25 × the 2.8 CPU-h anchor value). It exceeds the E4-median scenario (≈ 3.07) and is below the E4-maximum scenario (≈ 4.30). It is enforced by the D2A tools supervisor (§11.3).
- Meter per wave: `--max-cpu` = 3 × 3.5 × 3,600 = 37,800 s (25,200 s for W1), an aggregate limit; `--max-wall` = 3 h.
- These are scenarios, not stopping thresholds for science. Ceilings stop operations only (S6).

---

## 12. Risks, sources and resolved decisions

### 12.1 Risks

| # | Risk | Handling |
|---|---|---|
| R1 | Weak π variation in 4×3 (LR ≤ 3 per read; dwell shrinks δ by 2/3; L's "\|π − ½\| ≲ 0.1" is an unverified forecast) | Stage-0 variation, spread, headroom and sensitivity gates at both t; NO_GO is a scoped stop |
| R2 | Parity of several crossings is hard for a small transformer | Stage-1 learnability stop; MULTISTEP_ENABLES_LEARNING / LEARNING_UNRESOLVED outcomes |
| R3 | Tiny incentive (V₁, V₂) | Reported in stage 0; empirical gate in stage 1; 10k updates (AN: lower NOT_LEARNED risk) |
| R4 | Multi-step loss enriches representations generically (more gradient, more clipping) | Nested objectives; T₂/T₃ secondary contrasts. **4×3 cannot separate the two rungs (AN §5.1); that is D-2b's job.** Stated in every licence |
| R5 | Teacher-forcing or target leakage | Direct heads read position p only; T-CAUS, T-TARGET, T-PAD; targets are oracle functions of the past; Z never a C/M target |
| R6 | The probe computes π from raw tokens | Linear primary; window-8 empirical control; init, shuffle and null controls; C₈ residual |
| R7 | Start-law artefact D_t (D1 §4) | Disclosed. Per-time outside frequencies are world-dependent through hidden windings. Window baselines use the true time prior μT^{t−m_t} (§3.5). All probes are at fixed t |
| R8 | Positional confound in the length contrast | Stated in the LENGTH licence; within-model pairing; two-sided test |
| R9 | Thread or parallel nondeterminism | Fixed 2 threads per training, recorded; pairing relies only on init and batch order; reruns use the same thread count |
| R10 | Cost overrun (E4 spread up to 21.5 min per 5k; end-to-end cost unvalidated, §11.5) | Per-model, stage and total operational cutoffs enforced by the D2A supervisor (§11.3), which the E4-maximum scenario would reach (INCOMPLETE); the meter; measured ledger; static fit manifest |
| R11 | Seed variability with 4 seeds | ≥ 3-of-4 rules; confirmatory inference conditional on the four registered model pairs (episode-cluster bootstrap, §10.3); seed-block resampling and generalization across training seeds descriptive only; all seeds published |
| R12 | Injection silently changes the pilot learner | T-GOLD on two configurations at one and two intra-op threads (fixture-level evidence in the bound environment, §4.6); source review of operation order; existing suites; keyword-only arguments |
| R13 | The fixed loss weighting drives the result | Registered (§4.4); scoped in licences; no tuning |
| R14 | The C⊕C null is at H = 3 only, not a matched objective | Unmatched diagnostic: the null uses the richest objective, but this does not make it a proven conservative bound on every world-bit-free representation. Enters ctrl as the mean of 2 seeds |
| R15 | Linear probe misses a nonlinear code | Random-feature secondary family; "with registered probes" wording; outcome 8 |
| R16 | Constructed templates mistaken for coverage | Kept separate; natural evaluation is primary (MERGE 6) |
| R17 | Overclaiming (mechanism, causation, pilot, β₁) | §1.4 licences and never-licensed list |
| R18 | Test opened early | S9; the test pool is generated in stage 0, and before stage 3 only its integrity hashes and aggregate coverage counts are read (§5.1) |

### 12.2 Changelog of sources

| Section | Source |
|---|---|
| Header, notation | W; D1 §0 notation; AN §1.4 (T_k) |
| §1.1 Question | MERGE (header, 4, 12); OD C; OD-A1; X §2 (three questions) |
| §1.2 Theory | D1 §3.1, §3.5, §3.6, §1.3; AN §1.3 (ι₁, corrected attribution); band-edge identity W |
| §1.3 Hypotheses | X §2; L §5.1–5.2; H-len made two-sided (W) |
| §1.4 Outcomes and licences | X §12.4 and L §7.3–7.4 merged (MERGE 11); scope wording from D1 §1.3 |
| §2.1 World | MERGE 1; D1 §2; `tools/d1_seam` |
| §2.2 Layout | `contracts/layout.py`; AN §3.1 (33-token contracts kept) |
| §2.3–2.5 Sampling, pools, seeds | X §5 (bank sizes, panels pattern), L §4.2 (2¹⁸ training, pairing); AN §4 table; W |
| §2.6 Freshness | Brief; D1 §7.3 item 1 ("fresh histories"); W |
| §3 Targets | MERGE 2; AN §1.4; X §8 (window prior μT^{L−m}); L §6.1 (incentives); supports and identities W |
| §4.1–4.4 Training | MERGE 3, 5; X §6.2 (joint heads, normalised loss); AN §4 (merge choice); L §4.2 (10k, checkpoints) |
| §4.5–4.6 Injection | OD-A2; L §8.2 (`model_factory`/`loss_fn`); verified and corrected against `learner/model.py` (check_causal dispatch, unprefixed names) by W; golden-hash procedure W |
| §4.7 Parallelism | OD-A2; MERGE 5; meter facts from `meter.py` |
| §5 Stage 0 | MERGE 10; X §7 (gates); L §9 G3, G5 (fixture); AN §3.2 (template check); headroom ratio and β₁⁽⁸⁾ gate W; ratio value 0.20 by ruling D2 |
| §6 Learnability | MERGE 8; L §6.3 and §9 (β₁ at N1), translated to 4×3 by W; ceiling adjustment W |
| §7 Probes | MERGE 9; X4F_EXECUTION_PROTOCOL_V2 §4; `x4f_probe.nested_ridge`; `x4f_gates.rbf_probe`; X §9.3 (R_π, C₈) |
| §8 Length | MERGE 4; AN §3.2, §5.1 |
| §9 Behaviour | MERGE 6; X §10–11; AN §3.2 (1/150 check); L §6.3 (β₂, CAVEAT); template identities re-derived by W |
| §10 Controls and rules | MERGE 7, 11; L §6.5, §7; X §9.4, §12; precision X §12.1 and L §7.1; Bonferroni structure AN §5.1 |
| §11 Reuse and cost | L §8.1; X §13; code at @2babe9d; E4 MetricRecords; X §16 (job 0013); forecast W; v2 scenarios, meter binding and output rules from the review (changes 6, 7) |
| §12 Risks | X §17; L §10; AN §2 |
| v2 changes, all sections | Review `coord-d2a-review-20261015.codex.md`, required changes 1–8; editor consistency edits (listed at the end) |
| v3 changes, all sections | Confirmation `coord-d2a-review-20261015.v2confirm.codex.md`, fixes 1–4; coordinator rulings `d2a-v2-rulings.md` D1–D6; editor consistency edits (listed at the end) |

**Departures from the tracks, with their authority.**
- X: L = 64, 5 seeds, 5k updates, `ln_final_out`, MLP probe, nonlinear-primary, serial at ≤ 4 threads, contract extensions and "no open choice" are all dropped or replaced, by MERGE 4, 5, 9, OD-A1, OD-A2 and AN §3.1.
- L: 12×12, A₂/A₃, marginal heads, summed loss, 1,024 random features with a validation-chosen λ, and one thread are replaced by MERGE 1, 2, 9, AN §4 and OD-A2. L's §3.2 attribution sentence is corrected per the analyst's verdicts and MERGE 12 (geometry, not the fixed start). That correction lands in D-2b.

### 12.3 Points for the result-blind review (choices made by W within the MERGE decisions)

1. **Stage-1 models.** H3-s1 and H3-s2, with GO iff at least one has a defined PASS (§6). This reads MERGE 8's "if H = 3 does not learn" literally. The alternative pair (H1-s1, H3-s1) would gate on a single H = 3 model.
2. **C-LEN is two-sided** (α = 0.025 split into 0.0125 per tail). X registered a direction; MERGE 4 states none.
3. **Learnability thresholds:** 0.30 / 0.15 (from L), κ₁ ≥ 0.20 and the stage-0 β₁⁽⁸⁾ ≤ 0.80 headroom gate (both new). Also the headroom ratio V₈/Var(π) ≥ 0.20 (new; ruling D2).
4. **Effect thresholds:** carries 0.15/0.05 (L); contrasts 0.10 (X); pipeline null R² upper bound 0.02 (replacing X's AUC band to reuse `r2_pooled`).
5. **Loss weighting** 1/(H·k) (X; AN merge choice).
6. **Pool sizes:** cal and test 2¹⁶, val 2¹⁴, stage0 2¹⁶; 6 calibration panels (X4-F).
7. **Forecast accounting.** The E4 six-thread anchor value (not an upper bound; v2, §11.5) against the job-0013 single-thread anchor.
8. **Disclosure:** the one Python listing used for the E4 wall times (header). The disclosure is preserved unchanged in v2 and v3.

**Resolved coordinator decisions:** D1 adopts LENGTH_UNRESOLVED precedence; D2 sets the window-headroom ratio to 0.20 before data; D3 requires four separate pipeline-null checks; D4 retains the existing descriptive KL reporting; D5 uses the binding rule in §11.3; D6 supplies and verifies dispatch identities before launch. These decisions are operative and supersede the earlier editor defaults.

---

## Review changes applied (v1→v2)

Review: `coord-d2a-review-20261015.codex.md`, verdict APPROVE_WITH_REQUIRED_CHANGES. All 8 required changes are applied, with the reviewer's text verbatim where given (straight outer quotes; Unicode instead of LaTeX). Code checks are read-only at main @73e7a8e (the review read main @2babe9d; their difference touches no path named here). No Python was run. Every changed or added number was recomputed (awk).

| # | Change | Sections touched | Flags |
|---|---|---|---|
| 1 | Necessity scoped; T₂ parity correction | §1.2 (final ι₁ conclusion replaced; correction to AN §1.4 appended; editor re-derivation); Summary (question); §5.2 reported π-mean wording | **E1.** The correction checks: σ2 slice ×(−1)^q, σ0 slice ×−(−1)^q. The editor added the derivation, the population-symmetry sentence (from review re-derivation 2), kept v1's geometry sentence, and stated that "H=2 necessity conclusion" means the scoped existence and insufficiency statement |
| 2 | Canonical-pair window gate | §5.2 G0-TPL last bullet; §11.4 T-TPL; §9.2 window bullet | **E2.** Verified: `H_B = H_A[:4] + (B,) + H_A[5:]`, so the members differ at position 5, inside w₄..w₁₁. v1's G0-TPL would have failed deterministically |
| 3 | Early-position window baseline; scoring support; β/κ definedness; §3.6 clarification | §3.5 (opening replaced); §2.2 (support paragraph); §6 (two paragraphs appended; κ₁ "share" wording); §3.6 (note); §0 π_m row; §5.2 G0-NUM window priors; §5.3 (undefined statistic = failed gate); §7.3 (missing required statistic); §11.4 T-PRIOR; R7 | **E3.** Verified: `_checked_k` rejects K outside 1..t, so v1's call raised at t < m. The m_t convention fixes a real v1 defect |
| 4 | Ensemble-conditional inference in place of four-seed bootstrap significance | §10.3 (bullet replaced); §10.4 (heading; "hierarchical" → "episode-cluster"; three paragraphs appended; v1 PRECISION_LIMITED→LENGTH_UNRESOLVED sentence replaced); §10.7 S9; §9.4 (paragraph); §5.1 and §2.4 (authorized test quantities); §10.5 rules 7 and 10 and the closing paragraph; §0; Summary; R11; R18; §11.5 bootstrap wording | **E4.** Rule 7 now needs C-HOR "resolved and not supported". Otherwise an UNRESOLVED C-HOR could fire CARRIED_WITHOUT_HORIZON_EFFECT, whose licence says "not detected". **D1:** as written, LENGTH_UNRESOLVED overrides GAIN/LOSS. v2 put this to the coordinator; ruling D1 adopts it (v3; §10.4 and the resolved coordinator decisions in §12.3) |
| 5 | Licences, `low_increment_π`, outcome 5 | §10.2 (rename and definition); §10.5 rules 5, 8, 9 and CAVEAT_REREAD; §1.4 (7 licensed sentences replaced, global licence appended, fixed scope, row 10, LENGTH qualifiers); R14 | **E5.** Non-quoted reporting notes kept in rows 2, 4, 8 and 9. "This bounds recovery…" (row 9) and the v1 CAVEAT_REREAD wording ("did not carry it linearly") are removed or rewritten, because they conflict with the global licence. The CAVEAT_REREAD sentence is editor-written |
| 6 | Meter binding and limit enforcement | §11.3 (four paragraphs appended; CAP_S note); §11.4 T-RESOURCE; §11.1 meter row; §4.7 (enforcement; reference §11.5→§11.3 fixed); S6; §11.2 field 3 | **E6.** Verified: `--max-cpu` compares the whole Job Object's CPU on each 0.25 s poll; `make_job` sets only `JobMemoryLimit`; `controls.JOB_ID`, `controls.TASK_SHA256` and `meter.WORKER_SESSION` exist; `lock_refusal` checks the session. The supervisor is placed in `d2a_train.py` (editor choice, within the 5-module limit) |
| 7 | Wall time, fit counts and output forecast | §11.5 (wall-time paragraph, CPU wording and stage-3 description replaced; totals withdrawn); Summary cost sentence; §11.3 output budget (appended); §7.1 persistence; §11.4 API manifest; R10; §12.3 item 7 | **E7.** Reproduced: 420 min = 7.0 h; 7.68 h; 10.75 h; 2.8, 3.07 and 4.30 CPU-h; 1,680 fits. Editor additions: stage-1 and stage-2 scenarios (6.14 and 8.6; 36.84 and 51.6 CPU-h); the INCOMPLETE note (corrected in v3 by confirmation fix 4: stage 1 stops and stage 2 does not start); the max-wall check (longest wave ≈ 2.15 h < 3 h); v1's 52 MB covers training token sets only (6 × 2¹⁸ × 33 B), and all pools come to ≈ 61.4 MB |
| 8 | Loading and default-path regression evidence | §4.5 (`load_multi_horizon` spec); §4.6 (title; one- and two-thread goldens; scope paragraphs); §7.4 T-INIT→T-TRUNK; §11.4 T-GOLD and T-LOAD; §11.2 field 4; R12 | **E8.** Verified: `Checkpoint.model_config` exists; `load_model` raises `StageFailure(INVALID_CONFIG)` and does not fork the RNG |

**Reviewer instructions found wrong:** none, against either the code at @73e7a8e or the mathematics.

**Optional suggestions:** none applied in v2. In v3, ruling D2 raises the headroom ratio to 0.20 (§5.2), and ruling D4 keeps β out of the excess-loss reporting. The Python-listing disclosure is preserved unchanged, as the third suggestion asks; no edit was needed.

**Resolved coordinator decisions:** D1 adopts LENGTH_UNRESOLVED precedence; D2 sets the window-headroom ratio to 0.20 before data; D3 requires four separate pipeline-null checks; D4 retains the existing descriptive KL reporting; D5 uses the binding rule in §11.3; D6 supplies and verifies dispatch identities before launch. These decisions are operative and supersede the earlier editor defaults.

---

## Confirmation fixes applied (v2→v3)

Confirmation: `coord-d2a-review-20261015.v2confirm.codex.md`, verdict NOT_CONFIRMED, fixes 1–4. Rulings: `d2a-v2-rulings.md`, D1–D6 (D5 already corrected to the fix-2 text). All four fixes are applied with the reviewer's text verbatim at every location the fixes name. Two notation conventions from v2 are kept: straight outer quotes, and Unicode instead of LaTeX. Read-only check: every protected path exists at `2babe9d`, and `git diff 2babe9d d244e17` over the protected paths shows no change. No Python was run, no data were opened and nothing was written to git.

| # | Fix | Locations | Flags |
|---|---|---|---|
| 1 | Rulings D2 and D3 made operative; rulings file bound; open points resolved | §5.2 G0-FEAS window-headroom row (`≥ 0.10` → `≥ 0.20`; source cell notes ruling D2); §12.3 item 3 (same replacement; "ruling D2" added); §10.1 C⊕C pipeline-null row (sentence pair appended verbatim); header "Binding decisions" row (`d2a-v2-rulings.md` added); §12.3 "Open points added in v2" subsection, items 9–13 (replaced by the "Resolved coordinator decisions" statement, verbatim); closing statements of the v1→v2 section ("Optional suggestions" line updated; "Open for the coordinator" line replaced by the same statement, verbatim). Consistency: §12 heading ("open points" → "resolved decisions"); §10.4 editor's-reading note → ruling D1 statement; v1→v2 table row 4 (D1 adopted); §12.2 rows (§5 source; new v3 row); §11.3 identity paragraph and §10.6 gate 1 (ruling D6); header "Arithmetic" row | **F1.** Citation clash: "D1 §n" already cites the D-1 protocol. The rulings are cited as "ruling Dn", and the header states that D1–D6 in the resolved statement mean the rulings. **F2.** Freeze artifacts: this editor may write only the two v3 files, so no `.sha256` record is written. The v3 sha256 is recorded in `D2A-MERGED-v3.changes.md`, and the freeze record must be generated from the final file |
| 2 | D5 commit binding (reference R, pinned execution commit H, protected-path allowlist) | §11.3 first bullet (binding text verbatim, replacing "Allowed diff … HEAD" and the `git diff 2babe9d HEAD … must show nothing else` sentence); header "Code read" row (the "bound commit stays" sentence replaced verbatim). Consistency: §2.1 and §4.6 ("bound commit" and "execution HEAD" → reviewed reference and pinned execution commit); §10.6 gate 1 and §10.7 S0 ("non-empty forbidden diff" → protected-path change not authorized by §11.3) | **F3.** The binding text refers to "protected source, configuration, documentation, helper and test paths", which v2 never listed. v2's diff command covered only `src`, `tools/d1_seam`, `tools/x4_oracle_profile`, `tests/oracle_profile` and `tests/d1_seam`, and so could not check "existing tests remain unchanged". The editor lists the protected paths as the paths this protocol reads or runs: the header code-read list, §10.6 gate 2 suites, the §11.3 new-file locations. The editor also adds a mechanical S0 check (`--name-status`, `M` for `trainer.py`, `A` for new files). `tools/x2a_stage0/`, `tests/x2a_stage0/` and `state/` are outside the protected paths. **F4.** Symbol clash: in the binding text, H (commit) collides with the objective horizon H, and R (reference) collides with the row count R. A one-line disambiguation follows the verbatim text. Outside §11.3 the editor's own wording does not use R or H for commits |
| 3 | Undefined learnability statistics propagate to unresolved outcomes | §6 stage-1 decision sentences (replaced verbatim); §10.5 paragraph inserted before rule 4 (verbatim); §10.7 S4; §10.5 rule 2; §1.4 row 4b LEARNING_UNRESOLVED licence (replaced verbatim); §11.4 T-RULES (extended). Consistency: §10.5 rule 4 restated in TRUE/FALSE/UNRESOLVED terms, with the undetermined combinations named; §10.6 gate 8; §6 definedness paragraph; §0 conventions; §10.5 closing paragraph; §12.3 item 1 ("defined PASS") | **F5.** The fix uses "defined PASS", "defined FAIL" and "unresolved" without defining them. §6 now defines them. PASS means that all required statistics and intervals are defined and all four conditions hold. FAIL means that all are defined and at least one condition fails. Anything else is UNRESOLVED. A missing or INVALID model is a defined FAIL (§0, S5), matching the fix's "registered failing convention". **F6.** §1.4 attaches qualifiers to outcomes 4–10, but a stage-1 LEARNING_UNRESOLVED has no stage-3 data. A sentence states that no qualifier is computed then. **F7.** T-RULES also covers ruling D1 precedence and the four separate pipeline-null checks of ruling D3 (editor addition). The licence's curly outer quotes are rendered as straight quotes, following the v2 convention |
| 4 | Maximum-cost scenario: stage 1 stops, stage 2 does not start | §11.5 sentence after the totals table (replaced verbatim). Consistency: §11.5 totals table stage-2 row (51.6 marked counterfactual); v1→v2 table row 7 (INCOMPLETE note marked corrected) | None. R10 ("which the E4-maximum scenario would reach") remains true and is unchanged |

**Superseded v2 statements.** In v3 the window-headroom ratio is 0.20 wherever it is stated, and S0 checks the protected-path diff against the §11.3 allowlist. All six coordinator decisions are resolved. `D2A-MERGED-v3.changes.md` lists every v2 statement that v3 supersedes.


## Freeze record (coordinator)
- **Source:** D2A-MERGED-v3.md (sha256 53B5D8AF…FD93). Codex's v3 confirmation: **CONFIRM_FOR_FREEZE** (`coord-d2a-review-20261015.v3confirm.codex.md`). F1–F7 were verified, including F3's protected-path allowlist and F5's PASS/FAIL/UNRESOLVED definitions.
- **Review trajectory:** 8 required changes, then 4 confirmation fixes, then confirm.
- **Rulings:** d2a-v2-rulings.md (D1–D6, with D5 corrected to the allowlisted-diff rule). Merge decisions: coord-d2-trained-lengths-20261015.MERGE.md.
- **Owner decisions:** archive/owner-decisions-20261015/OWNER_DECISIONS.md and its addenda 1–2:
  - "lengths" means the in-context decision position plus the horizon;
  - the learner injection is approved;
  - training runs on the CPU, with up to 3 parallel trainings and 6 threads.
- **Execution:** worker jobs, queued after the C1′ implementation. Stage 0 is oracle only. Stage 1 is the 2-model learnability gate, then the remaining training, then the test analysis. The meter is measure-only, with `--max-cpu inf`.
