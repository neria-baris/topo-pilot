# topo-pilot: topology of a latent world in transformer representations

> **Research update, 14 December 2026** · [Paper in English, version 4.1](research/order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf) · [Read on GitHub](research/order-study/paper/Topo-Pilot-Article-v4.1-EN.md) · [Reviews and follow-up design](research/order-study/paper/Topo-Pilot-Review-and-Design-EN.pdf)
>
> [Data, weights and offline replay](research/order-study/) · [Proposed experiment](research/order-study/NEXT_EXPERIMENT.md)
>
> The order test and retrospective controls separate recoverable spatial structure, uncertainty and predictive value. The historical E4 decisions below stand. From the repository root, run `python -B research/order-study/verify.py` with NumPy to check the release offline.

> ## 📄 READ ME FIRST: [Summary of the Research So Far (PDF)](00_READ_ME_FIRST_Research_Summary_So_Far/READ_ME_FIRST_Research_Summary_So_Far.pdf)
> A detailed, paper-style account of every experiment, the methodology, the results so far and the related literature, written for readers and agents new to this repository. See the research update above for the subsequent order study. LaTeX sources: [`docs/research_summary/`](docs/research_summary/).

> **Status: exit level E4 reached** (2026-10-13), **with a documented failed gate (G-H, see below)**. 17 models trained on CPU: 3 replicates × cylinder/square under the smooth emission O and under the axis-permuted control P, 3 N controls and 2 U controls. F1, H3 and H4 were decided by rules fixed in [`PREREGISTRATION.md`](PREREGISTRATION.md) and D-034 before the relevant runs; H3′ and the secondary analyses X4 were pre-registered blind in [`PREREGISTRATION_X4.md`](PREREGISTRATION_X4.md); every S7/S8 operational detail was fixed before any S7 result (D-047, D-048). No primary verdict changed at E4. Later follow-up studies are summarised in [Current follow-up status](#current-follow-up-status-1-november-2026) and in [After E4](#after-e4).

## Current finding (E4)

**The added controls and analyses leave every primary verdict unchanged: the F1 rule stays supported under O and rejected under P in each of the three one-factor variants that change the activation clouds (chord metric, PCA-32 fitted on dev, 256-history panels), and H3′ stays supported in all four variants. Under O, the circular coordinate of the trained cylinder models' most persistent H₁ class tracks the latent periodic coordinate (agreement 0.88–0.89, versus 0.06–0.12 at initialisation, 0.10 against the non-periodic axis, 0.21–0.30 on the square, and 0.92 for the exact belief); this is a representational correspondence, not evidence of causal use, and it does not separate history integration from last-symbol structure. Linear probes decode the 32-symbol belief from the activations (test R² 0.82–0.84 under O) no better than from the exact next-symbol distribution (0.83–0.84). A fresh-clone rerun reproduced the retrained run and all shared data bitwise, but the predeclared rerun gate failed on one record missing from the original store.**

How to read it (approved with the sentence at H4, D-050):

1. **O and P differ, and the difference is the point.** Under O the trained models show a reliable cylinder–square H₁ contrast (F1 supported), and the leading H₁ class is the world's periodic circle. Under P they show no reliable contrast (the F1 rule is rejected; the preregistration declared this outcome uninformative, because under P the exact belief does not separate the worlds either). Yet under P the activation geometry still aligns with the 32-symbol Bayesian belief geometry (H3′ supported in every variant). **Learned representations can align with Bayesian belief geometry even when the registered H₁ contrast is not supported.**
2. **No causal claim.** The project has not shown that topology, or the circle, is causally necessary for prediction. Every result is representational: persistent homology of activation clouds, rank correlations, linear probes, circular coordinates. No intervention was run.
3. **H4 was rejected, and the R1 limitation remains.** The raw H₁ score rises at step 50 in both worlds, before history use, so the early rise is not cylinder-specific. Under O the last-symbol embedding (R1) carries 0.47–0.89 of the F1 contrast, the activations decode the last-symbol posterior with R² ≈ 0.97, and the circular statistic has no last-symbol baseline. The U control shows that a circle aligned with x can arise from symbol-level transition statistics alone. History integration versus learned symbol-level statistics remains undecided.
4. **Reproducibility, stated exactly. Gate G-H is FAIL, and that verdict stands (D-049).** In a fresh clone of the repository with an empty artifact store, all 307 artifacts shared with the original store were reproduced **bitwise**, including the 12 checkpoints and 12 activation sets of the retrained run. All six gate verdicts matched. The single failure is one historical timing record (`run_timing` of cylinder-O-1729): the recording step that writes it was added after the original S3 run, so the original store never contained it. The rerun used the same machine and the same environment, and only **one of the 17 training runs** was independently repeated. Store integrity (785/785 checksums), report reproduction (byte-identical) and all test suites passed.
5. **Probes add no evidence beyond next-token needs.** The activations decode b³² as well as, but no better than, the exact next-symbol distribution F₁ does, so linear decodability alone does not show belief content beyond what the next-token objective requires. The probes are linear; non-linear content is not excluded.

| variant (one factor) | F1 rule under O | F1 rule under P | H3′ under P |
|---|---|---|---|
| primary (raw Euclidean, Hellinger, M = 512) | SUPPORTED | REJECTED (uninformative) | SUPPORTED |
| chord metric | SUPPORTED | REJECTED | SUPPORTED |
| PCA-32 fitted on dev | SUPPORTED | REJECTED | SUPPORTED |
| 256 histories per panel | SUPPORTED | REJECTED | SUPPORTED |
| √JSD for beliefs | unchanged by construction | unchanged by construction | SUPPORTED |

Controls: the 3 N models sit at H(W) = ln 36 within 2e-5 (H0 holds; no leakage); the U models learn the visible-state dynamics (captured_U 0.9985). Gate G-G (all S7 runs and analyses documented) passed. Full tables and figures: [`reports/E4/summary.md`](reports/E4/summary.md); interpretation, limitations and post hoc notes, kept separate: [`reports/E4/interpretation.md`](reports/E4/interpretation.md).

### Earlier exit (E3)

**Under the axis-permuted emission P, the trained models show no reliable cylinder–square H₁ contrast (F1 rule rejected under P: median D 0.021–0.034 below u_r 0.066–0.089, all learning gates passed). The preregistration declared this outcome uninformative, because under P the exact belief itself does not separate the worlds. Their activation geometry still tracks the 32-symbol belief well beyond initialisation and the mixing baselines (H3′ supported: ρ_s rises from 0.09 to 0.70, beating R2/R3 in 48/48 run-panels). Under O, the raw persistent-H₁ score rises at step 50 in both cylinder and square runs, before regret crosses the G_C threshold at step 100. Thus, the preregistered H4 timing rule is rejected. However, the cylinder–square contrast grows mainly between steps 100 and 200, after history use begins; this latter observation is exploratory and does not alter the H4 verdict.**

How to read it (approved with the sentence at H4, D-046):

1. **H3 under P is uninformative, not negative.** Under P the exact belief geometry b³² itself does not separate the worlds reliably (5/8 panels; E1), so a model that tracked its belief perfectly would also fail the F1 rule. The rejection says nothing about whether the model learned the world's topology.
2. **H3′ is alignment, not causal use.** H3′ shows that the activations align with the 32-symbol Bayesian belief geometry under P, even though there is no reliable H₁ contrast. It does not show that topological structure is causally necessary for prediction.
3. **The R1 limitation stands.** Under O the last-symbol embedding (R1) carries 0.47–0.89 of the model's contrast. Under P it collapses, and so does the model's contrast. P keeps the emission field as the same point cloud, so R1's O contrast is not static emission geometry. But the collapse does not decide whether the relevant structure comes from history integration or from learned symbol-level transition statistics: under O the contrast is already present at the embedding layer.
4. **The absolute H₁ score and the cylinder–square contrast differ in timing.** The raw score S rises at step 50 in all O runs of both worlds (cylinder 0.24–0.25, square 0.17–0.23, from 0.05–0.07). Regret first falls below G_C at step 100. The preregistered H4 rule uses the raw score of the cylinder runs and is rejected. The contrast S_cyl − S_sq on panel 1 is +0.02 to +0.07 at step 50 and +0.18 to +0.23 at step 200. This timing is exploratory and not tested by any registered rule.
5. **V3/V4 are representational, not causal.** Under O the F1 rule passes on both the readout-visible part (V3) and the readout-null part (V4) of the normalised stream; under P it passes on neither. No intervention has shown that preserving the detected topology improves prediction.

| replicate | O: panels D > 0, median D (u_r) | P: panels D > 0, median D (u_r) | R1 median D, O → P | P: ρ_s(d_A, d_B32), init → final (max of R2, R3) |
|---|---|---|---|---|
| 1729 | 8/8, 0.158 (0.097) | 6/8, 0.021 (0.066) | 0.140 → −0.035 | 0.09 → 0.70 (0.39) |
| 2718 | 8/8, 0.176 (0.084) | 7/8, 0.034 (0.089) | 0.083 → 0.008 | 0.06 → 0.70 (0.39) |
| 3141 | 8/8, 0.173 (0.084) | 5/8, 0.034 (0.072) | 0.094 → 0.007 | 0.11 → 0.70 (0.39) |

Median over the 8 panels of each replicate (both worlds for ρ_s; A = V0, raw `resid_post_3`). H4 (D-034), cylinder runs under O: t_history = 100 and t_rise = 50 in 3/3 runs, so the rule is rejected; P and square runs are descriptive. Secondary X4 under P: the F1 rule fails under every view V0–V5 (X4-a: V0 and V1 agree); X4-d is supported (same-last-symbol ρ_s 0.82); the predictive cloud V5 reverses (D < 0), as the oracle's next-symbol future does under P (descriptive). Full tables and figures: [`reports/E3/summary.md`](reports/E3/summary.md), with the S5 tables and X4 under P in [`reports/E3/condition_P.md`](reports/E3/condition_P.md). Post hoc readings are kept separate in [`reports/E3/exploratory.md`](reports/E3/exploratory.md).

### Earlier exit (E2)

**Under the smooth emission O, next-token training increases a persistent H₁ signal in the final residual stream that distinguishes the cylinder from the square (F1 supported: D > 0 in 8/8 panels in each of 3 replicates, median D 0.158–0.176 above the noise envelope u_r 0.084–0.097, all learning gates passed), and the activation geometry follows the 32-symbol belief more than the last-symbol posterior, including among histories that share the last symbol (H2: Δgeom > 0 in 48/48 panels).**

**Caveat (R1).** The trained embedding of the last symbol alone (baseline R1) already reproduces a substantial fraction of the cylinder–square contrast: its median D is 0.89, 0.47 and 0.54 of the model's in the three replicates (the mixing baselines R2 and R3 stay at ≤ 0.20). F1 alone therefore does not establish that history integration causes the topological signal; under O, the emission geometry learned into the symbol embeddings may carry much of it. The axis-permuted control P (stage S5, H3/H3′) remains essential. H2 points to history use beyond the last symbol: within pairs that share it, where R1 is constant, the activation distances track the 32-symbol belief (ρ_s 0.935–0.979 per run) and beat R2 and R3 in every panel.

**Readout split (secondary, X4).** The F1 rule also passes on the readout-null part V4 of the LayerNorm-normalised activations (the directions the unembedding cannot see), as well as on the readout-visible part V3, the normalised stream, and the model's predictive distributions. This shows that the structure is present in those subspaces; it does not show that it is functionally necessary for prediction, which would need interventions.

| replicate | S cyl init | S cyl final | S sq init | S sq final | panels D > 0 | median D | u_r |
|---|---|---|---|---|---|---|---|
| 1729 | 0.058 | 0.307 | 0.062 | 0.129 | 8/8 | 0.158 | 0.097 |
| 2718 | 0.057 | 0.321 | 0.058 | 0.137 | 8/8 | 0.176 | 0.084 |
| 3141 | 0.058 | 0.304 | 0.059 | 0.126 | 8/8 | 0.173 | 0.084 |

Median S over 8 panels of 512 test histories each, primary hook `resid_post_3`, raw Euclidean distances, VR over GF(2); init = checkpoint 0, final = step 5000. Full tables (prediction vs oracle, baselines R1–R3, Δgeom, Gaussian floor, H0, G-F, and X4 with its interpretation caveats): [`reports/E2/summary.md`](reports/E2/summary.md). Observations made after unblinding are kept separate in [`reports/E2/exploratory.md`](reports/E2/exploratory.md).

### Earlier exit (E1, no model)

**With no model involved, the exact Bayesian belief and prediction spaces already separate the cylinder from the square under the smooth emission O (S_cyl > S_sq in 8/8 panels in every space; belief b³² median S 0.671 vs 0.321, Gaussian floor ≤ 0.10), while under the axis-permuted control P the belief space no longer separates them (5/8 panels).**

Median S over 8 panels of 512 histories each (Hellinger distances, VR over GF(2)); replicate 1729, σ = 1.25:

| space | O: cylinder vs square (panels cyl > sq) | P: cylinder vs square (panels cyl > sq) |
|---|---|---|
| belief b³² (exact filter) | 0.671 vs 0.321 (8/8) | 0.323 vs 0.310 (5/8) |
| last-symbol posterior b¹ | 0.324 vs 0.165 (8/8) | 0.324 vs 0.165 (8/8) |
| next-symbol future F₁ | 0.556 vs 0.189 (8/8) | 0.194 vs 0.241 (1/8) |
| two-symbol future F₂ | 0.614 vs 0.216 (8/8) | 0.202 vs 0.242 (2/8) |
| emission field (144 states) | 0.568 vs 0.108 | 0.568 vs 0.108 |

The rows for b¹ and the emission field are identical under O and P. P permutes the states, which leaves both point clouds unchanged up to relabelling. Consequence, pre-registered: H3 (structure under P) can only be decided in one direction. A failure under P is expected even for the ideal predictor.

### Earlier exit (E0, no model)

The PH pipeline recovers the known topology. Vietoris–Rips on the intrinsic metric gives one long H₁ bar for the cylinder (S = 0.299) and none for the square (S = 0.037), even though their transition graphs have 133 and 121 independent cycles. Graph cycles are not surface holes. Gate G-A passed with thresholds fixed in advance (D-016). Details: [`reports/E0/summary.md`](reports/E0/summary.md).

**At the E4 exit, not yet run:** interventions (X4-causal), X5, X6 and the extensions X1–X3. Later follow-ups are recorded below. Integration tests I03 (mini S1→S4 pipeline) and I05 (bundle round trip) were never built; cross-machine and GPU reproducibility are untested. No claim is made about causal use of the structure or about natural-language LLMs. Since then X6 (stages 0 and 1, plus its placebo check) has been run and X5 G1 is closed with H5 rejected; see [Current follow-up status](#current-follow-up-status-1-november-2026).

## Current follow-up status (1 November 2026)

Every study below is closed with its registered outcome; nothing is running. Outcomes are as the reviews state them, with their caveats (internal codes in parentheses).

- **Does the learned circle carry information beyond the last four symbols? (K4b):** no covariance of that size was found. In all three original models the covariance of the circle's phase with the beyond-four signal is below the registered margin of 0.01 (outcome EXCLUSION). The margin sits above what the ideal phase-only predictor itself reaches (0.0085), so this does not show that the learned circle lacks beyond-four information ([review](../agent-handoff/jobs/0057/review.md)).
- **Does the model use the order of events? (X6, stages 0 and 1):** the exact calculation says order matters in principle (stage 0, GO). The trained models show only a weak sensitivity to order, about 6 % of the ideal predictor, far below the registered 25 %. Outcome INCONCLUSIVE; no claim of order use ([stage 0](../agent-handoff/jobs/0066/review.md), [stage 1](../agent-handoff/jobs/0099/review.md)).
- **Placebo check for the order test (X6ZC):** a control model that should be insensitive to order still responded, and the response matched neither the ideal predictor nor a simple counting error. Outcome UNEXPLAINED; the stage-1 verdict is unchanged ([review](../agent-handoff/jobs/0155/review.md)).
- **Does the prediction read the circle? (C2, readout attribution):** in all three models the registered linear circle code carries most of the effect on the prediction (outcome USED). This concerns that linear code only ([review](../agent-handoff/jobs/0115/review.md)).
- **Is the circle code necessary, and does the test fool itself? (C2ND):** the code is the main carrier (other directions carry about 15 % of the effect, CODE_DOMINANT, 3 of 3 models), and on decoys that contain the code but never read it the test correctly said "not used" ([review](../agent-handoff/jobs/0167/review.md)).
- **Which toy world to train in? (world sweep, stage A):** an oracle-only calculation (no model) selected one world, w*, where the beyond-four information is large enough to test. It makes no claim that any model learns that world ([review](../agent-handoff/jobs/0136/review.md)).
- **Training pilot in that world (stage B):** two pilot models passed all their registered checks (HWSB_PASS). They are not part of the final test ([review](../agent-handoff/jobs/0175/review.md)).
- **Full test in that world (stage C):** the registered outcome is SUPPORT in all three new models. After the certified margin, the lower bound of the beyond-four covariance (about 0.040) is above 0.01, and about 0.9 of the oracle comparator is reached. On the rows tested, the circle coordinate is not a function of the last four observations, and it depends on earlier observations in a direction aligned with the oracle. For two models the untrained-network control was unavailable (annotated). This does not establish that the prediction uses the information, and K4b's EXCLUSION in the original models stands ([review](../agent-handoff/jobs/0196/review.md)).
- **Earlier closed studies (unchanged):** D-2a NOT_LEARNED ([review](../agent-handoff/jobs/0033/review.md)); C1' INCONCLUSIVE/FAMILY_UNMATCHED ([review](../agent-handoff/jobs/0044/review.md)). Process-monitoring and map-validation repairs are described in the [repair record](docs/REMEDIATION_PLAN_HE.md); closed verdicts stand.
- **Planned next (planning only, nothing run yet):** (1) whether the stage-C models' predictions actually use the beyond-four information carried by the circle; (2) when that information appears during training, using the saved stage-C checkpoints, with no new training. Each run needs an explicit owner approval after its execution freeze. Repeating the full test in more worlds is the next candidate.

## After E4

These are the follow-up studies run after E4, reported as they stand, negatives included. Each is labelled **pre-registered** (its protocol or rules were frozen before its result) or **exploratory**. Nothing here changes an E0–E4 verdict.

Decision ids refer to [`state/DECISIONS.md`](state/DECISIONS.md). Paths starting with `agent-handoff/` or naming a `*-store` directory are execution records kept outside this repository. The rows from D-2a onward are explained in plain language in [Current follow-up status](#current-follow-up-status-1-november-2026); their full records are the job reviews linked there (execution records outside this repository).

| Study | Label | Outcome |
|---|---|---|
| X4 Phase B: future-horizon separation (D-051–052) | pre-registered | **INCONCLUSIVE** |
| X4 Phase B2: coverage (D-053–055) | pre-registered | **scoped NO-GO** (D-055); exact Q1-sufficiency UNRESOLVED |
| Circular-baseline audit (D-056–057) | pre-registered, descriptive | BEYOND_SYMBOL_AND_MIXING, descriptive only |
| X4-F: coordinate causal use (D-058–063) | pre-registered | **INCONCLUSIVE / FAMILY_UNMATCHED**; causal endpoint not run |
| Circular-history oracle profile, job 0014 (D-074) | exploratory | accepted, with a qualified interpretation |
| K8 history-origin cohort (x4-history-feas-v1) | pre-registered | **oracle-headroom FAIL** |
| X5 G1: kernel-pair learning time (D-072–073, D-081) | pre-registered | **H5 REJECTED** on dev; closed with no fresh test |
| K4 circular-history feasibility, jobs 0016–0018 (D-075–078) | pre-registered | **INCONCLUSIVE** at chart_calibration |
| D-1: cylinder vs Möbius seam, oracle-only, jobs 0019–0020 (D-079–080) | pre-registered | **PASS** |
| D-2a: learnability of the H3 recipe, job 0033 | pre-registered | **NOT_LEARNED**; both validation models failed the learnability gate, no stage 3 |
| C1': causal use of the circle coordinate, M2-cal (owner addendum 10) | pre-registered | **INCONCLUSIVE / FAMILY_UNMATCHED**; charts passed, intervention changed protected readouts, no causal endpoint |
| K4b: covariance of the circle phase with the beyond-four signal, jobs 0045-0057 | pre-registered | **EXCLUSION** in all three E4 models (covariance within (-0.01, 0.01)); the oracle phase-only comparator (0.0085) is below the 0.01 margin, so this does not show the learned circle lacks beyond-four information |
| X6 stage 0: does order matter, oracle-only, job 0066 | pre-registered | **GO_X6_NATURAL**; permits design of a trained stage, not training |
| X6 stage 1: order use in trained models, job 0099 | pre-registered | **INCONCLUSIVE** (rule 9); weak natural order sensitivity (mean 0.061 vs registered 0.25), designed contrast unresolved in seed 1 |
| X6ZC: designed-placebo check, job 0155 | pre-registered | **UNEXPLAINED / NOT_NA_INVARIANT** (ZC-s1); X6 stage 1 verdict unchanged |
| C2: readout attribution of the circle code, job 0115 | pre-registered | **USED** (UPSTREAM_USED, X_PHASE_USED) in 3/3 models; the frozen linear code only |
| C2ND: necessity and decoy test, job 0167 | pre-registered | **CODE_DOMINANT** (complement about 15 %) and **DECOY_NOT_USED** in 3/3 models |
| World sweep, stage A: oracle-only, job 0136 | pre-registered | **HWS_SELECTED/T0**; world w* selected; no claim that any model learns it |
| World sweep, stage B: training pilot, job 0175 | pre-registered | **HWSB_PASS** (two pilot models; they do not enter stage C) |
| World sweep, stage C: full test in w*, job 0196 | pre-registered | **SUPPORT** in 3/3 new models; does not establish that the prediction uses the information; K4b's EXCLUSION stands |

- **X4 Phase B.**
  - Ambient result ALLOWS_STABLE: tangent ranks Q1 = 35 and Q2 = 137.
  - The four old pools were undercovered (49–66 eligible anchors against 128 required), so the screen is INCONCLUSIVE.
  - Record: [`docs/proposals/X4_FEASIBILITY_REPORT.md`](docs/proposals/X4_FEASIBILITY_REPORT.md).
- **X4 Phase B2.**
  - Four fresh pools gave 159/141/159/156 eligible anchors and **zero** witnesses.
  - This rules against the registered practical horizon-gap premise at those thresholds and that sampling resolution. It does not prove universal Q1-sufficiency.
  - No model, activation or decoder was examined. Phase C / H4C-I was **not run**.
  - Record: [`docs/proposals/X4B2_COVERAGE_REPORT.md`](docs/proposals/X4B2_COVERAGE_REPORT.md).
- **Circular-baseline audit.**
  - This was run on the already-unblinded E4 panels. In 24/24 panels the model's circular agreement (medians 0.884–0.892) exceeds an optimistic last-symbol bound (0.817) and the best available baseline (0.805).
  - This resolves the missing last-symbol comparison descriptively. It is not independent confirmation and not evidence of long-history origin.
  - Record: [`docs/proposals/CIRCULAR_BASELINE_AUDIT_REPORT.md`](docs/proposals/CIRCULAR_BASELINE_AUDIT_REPORT.md).
- **X4-F.**
  - The m32-targeted eraser removed linear recoverability, but a fixed RBF recovery stayed at 0.998 (LINEAR_COMPONENT_ONLY).
  - 0 of 10,000 random erasers fell inside the frozen damage-matching window, so the comparison family is unmatched. The causal endpoint was **not run**.
  - Records: [`docs/proposals/X4F_FEASIBILITY_GATES_REPORT.md`](docs/proposals/X4F_FEASIBILITY_GATES_REPORT.md) and the governing [`docs/proposals/X4F_COORDINATOR_REVIEW_ADDENDUM.md`](docs/proposals/X4F_COORDINATOR_REVIEW_ADDENDUM.md).
- **Oracle profile (job 0014).**
  - B_K = E‖m32 − m_K‖ for K = 1, 2, 4, 8, 16, 32 on calibration: 0.369, 0.198, 0.067, 0.0092, 0.00018, 0 (validation is similar).
  - The first-harmonic oracle posterior converges quickly relative to 32 observations. Practical headroom against the 0.01 reference holds only among the evaluated K ≤ 4.
  - This is not a memory horizon of the model or the world, and K8 still carries nonzero information.
  - Record: `agent-handoff/jobs/0014/review.md`.
- **K8 history-origin cohort.**
  - B8 = 0.00925, with one-sided 95% upper endpoint 0.00949 < 0.01. The frozen headroom FAIL fired, so a ≥ 0.01 primary effect lacks headroom under this design.
  - Identities and oracle checks passed. No model activations or PH were computed.
  - Record: `x4-history-feas-store/GATE_REPORT.json`.
- **X5 G1.**
  - Paired learning delays (conductance vs flat kernel) were 250 / 0 / 0 steps. The registered all-three ≥ 250-step claim is rejected, because one pair's bootstrap q975 upper bound is 0 < 250.
  - Closed without a fresh test (D-081).
  - This is not a general geometry or curvature null: the kernel change is confounded with movement speed.
  - Records: [`docs/proposals/X5_G1_TRAINING_PROTOCOL_V4.md`](docs/proposals/X5_G1_TRAINING_PROTOCOL_V4.md), `agent-handoff/jobs/0013/review.md`.
- **K4.**
  - The frozen circular-history feasibility pipeline passed identity and the exact process/reference gate (moment errors ≤ 8e-16). It then stopped at its first chart gate: at the frozen midpoint scale, the calibration landmark graph of the first model is disconnected.
  - By rule there was no retry or refit, and scoring was not released.
  - This is an operational result for the frozen chart rule. It is **not evidence about Δ4**.
  - Records: [`docs/proposals/CIRCULAR_HISTORY_K4_PROTOCOL_DRAFT.md`](docs/proposals/CIRCULAR_HISTORY_K4_PROTOCOL_DRAFT.md), `agent-handoff/jobs/0018/report.md`.
- **D-1.**
  - Every gate passed: exact enumeration of all 37,190 reachable histories, float and 80-digit Decimal cross-checks, and controls.
  - Licence (agent-handoff/jobs/0020/review.md): "It is an existence result for an **orientability** distinction (cylinder vs Möbius, equal Betti numbers) that is unnecessary at horizon 1 on the decision phase and necessary at horizon 2, at reachable histories. The decisive witness is the posterior-isolation pair. It says nothing about square vs cylinder, β₁, B2, or trained models."
  - Record: [`tools/d1_seam/OUTPUTS_0020.md`](tools/d1_seam/OUTPUTS_0020.md).
- **E4 circular coordinates (methodological caveat).** E4's circular coordinates (S7; `src/topo_pilot/topology/circular.py`) are computed at the midpoint scale of the selected H1 bar. As documented in that code, if the 1-skeleton at that scale is disconnected, each off-giant component receives an independent constant offset, and the construction certifies neither integer closure nor primitive winding. The descriptive agreement values reported in E4 (0.88–0.89) stand as reported. In the geometry-only diagnostic of job 0023 (panels 1–2, the three O models), at most one point per panel fell outside the giant component; record `agent-handoff/jobs/0023/report.md`. This caveat changes no E4 verdict.

## Reproduce (Windows, CPU)

```powershell
python -m venv .venv; .\.venv\Scripts\python.exe -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock -e .
.\.venv\Scripts\topo-pilot.exe stage S0   # environment and contract sanity
.\.venv\Scripts\topo-pilot.exe stage S1   # worlds, kernels, emissions, PH calibration (~30 s)
.\.venv\Scripts\topo-pilot.exe stage S2   # data, exact oracle, baselines, σ, discriminability (~5 min)
.\.venv\Scripts\topo-pilot.exe prereg     # regenerates the S2 tables in PREREGISTRATION.md
.\.venv\Scripts\topo-pilot.exe report --level E0
.\.venv\Scripts\topo-pilot.exe stage S3   # smoke run + throughput (G-E)
.\.venv\Scripts\topo-pilot.exe stage S4   # 7 training runs on CPU (~1.6 h) + F1 analysis (G-F)
.\.venv\Scripts\topo-pilot.exe stage S5   # 6 training runs under P (~1.5 h) + analysis (G-F for P)
.\.venv\Scripts\topo-pilot.exe stage X4   # secondary readout-geometry analyses over S4 and S5 (~4 min)
.\.venv\Scripts\topo-pilot.exe stage S6   # dynamics (H4), checkpoint-order null, layer sweep, V1/V5 curves
.\.venv\Scripts\topo-pilot.exe stage S7   # 2 U + 2 N runs (~1.2 h), dev panels, probes, circular coordinates, sensitivity (G-G)
.\.venv\Scripts\topo-pilot.exe stage S8   # fresh-clone rerun of S0-S3, store integrity, report reproduction, tests (G-H)
.\.venv\Scripts\topo-pilot.exe report     # regenerates E0, E2, E3 and E4 from MetricRecords
```

## The question, in one paragraph

Train a small causal transformer from scratch to predict the next symbol of sequences emitted by a hidden random walk on a world whose topology is known: a **cylinder** versus a **square**. The two worlds have the same number of states, the same emission statistics, and the same dynamics rule. The **single finding** (F1) the project is built around: does training increase a persistent H₁ signal in the residual stream that distinguishes the cylinder from the square, beyond initialisation and consistently across seeds and sample panels?

Three ingredients make the answer interpretable:
- an exact Bayesian oracle;
- matched controls: an emission whose spatial smoothness is permuted away, and an emission that carries no information;
- representation baselines for known pitfalls: symbol mixing, per-state centroids, and the Gaussian noise floor.

The answer is interpretable **whether it is positive or negative**.

## How to use this package

1. Unzip, and open the folder as the working directory of a capable coding agent (the "conductor").
2. Give it `ORCHESTRATOR_PROMPT.md` as its instructions.
3. The conductor:
   - builds the modules wave by wave, with cheaper sub-agents working in parallel;
   - verifies each module in isolation;
   - runs the stages;
   - stops at four human checkpoints (H1–H4) for your approval.
4. You can stop after any stage and still have a working, reportable result (exit points E0–E4).

## Map

| Path | What it is |
|---|---|
| `ORCHESTRATOR_PROMPT.md` | the master prompt for the conductor model |
| `docs/RESEARCH_SUMMARY.md` | binding research decisions (English) |
| `docs/RESEARCH_PLAN_HE.md` | the full plan with rationale and literature (Hebrew) |
| `docs/STAGES.md` | build waves, run stages S0–S8, gates, exit points, budgets, cut paths |
| `docs/CONVENTIONS.md` | OOP, docs, tests, and logging rules |
| `docs/DATA_SCHEMAS.md` | every artifact, field, shape, and access rule |
| `docs/EXECUTION.md` | local vs external execution (bundles for any GPU machine; no cloud-drive dependency) |
| `docs/HANDOFF.md` | how another model or person resumes the work |
| `docs/EXTENSIONS.md` | X1 orientability, X2 unions of tori, X3 higher-dimensional holes |
| `agents/` | brief templates, report format, review checklist |
| `src/topo_pilot/<module>/SPEC.md` | the contract of each of the 12 modules |
| `tests/<module>/TEST_PLAN.md` | the separate test plan of each module; `tests/integration/` runs at gates only |
| `configs/` | `base.yaml` (closed decisions), `stages.yaml`, `extensions/` |
| `state/` | `PROGRESS.md` (overwritten), `DECISIONS.md` (append-only) |
| `tools/SPEC.md` | repository checks: affected tests, import and leakage rules, file sizes, state hygiene |
| `tools/<study>/` | study code and drivers: `d1_seam`, `d2a`, `c1prime`, `c1prime_registry`, `k4b`, `x6_stage0`, `x6_stage1`, `x6zc`, `c2_readout`, `c2_nd`, `hws`, `hwsb`, `hwsc` and others (chart diagnostics, theory checks) |
| `docs/code_index/` | generated index of every tracked code file: imports, callers, signatures (`tools/build_code_index.py`) |

## Modules and dependencies

```mermaid
flowchart LR
  C[contracts] --> W[world] & P[process] & D[dataset] & O[oracle] & L[learner] & A[activations] & PR[prediction] & T[topology] & AN[analysis] & X[experiment] & EX[executors]
  W --> P --> D & O
  D -->|public tokens only| L --> A
  O --> PR & AN
  A --> PR & AN
  T --> AN
  PR & AN & EX --> X
```

## License

Code (`src/`, `tools/`, `tests/`, `configs/`, build files) is released under the MIT licence ([LICENSE](LICENSE)). Documentation, reports and research records are released under CC BY 4.0 ([LICENSE-docs](LICENSE-docs)).
