# Job 0325 - exploratory bridge: angle versus radius intervention on the loop plane

Status: EXPLORATORY. Written 2026-12-13 by coordinator 54865586 on the owner's instruction of
the same day (final round toward article version 4), after the outcomes of the final study of
the loop's radius (jobs 0322-0324) were read. It changes no frozen outcome, opens no new
licence and writes nothing into any frozen store. It is run directly by the coordinator, not
through the meter. This file fixes the analysis before the script is run for the first time.

## Question

In the same models, at the same site and on the same histories as the final study: does the
prediction respond to a small rotation of the loop coordinate the way a Bayesian observer
responds to a rotation of the first circular moment, and how does that compare with the
response to a radial change of the same size?

## Fixed inputs (all reused, nothing retrained, nothing refitted differently)

- Models: 620301-3 (noise 1.75, step 0.2), 620621-3 (noise 2.0, step 0.2), 620611-3 (noise
  1.25, slow walk). Checkpoints at step 5000, read-only from the parent stores.
- Site: residual stream after layer 3, position 32. Plane B1, centre a0 and coordinates
  c = B1^+ (a - a0), fitted on the 8,192 calibration rows exactly as in the final study
  (tools/hwbm at aeea594: hwbm_carrier.fit_carrier).
- Histories: the 8,192 TEST rows of the final study (role test, block 0).
- Bayesian belief b, certainty kappa = |mu_1|, predictions q = b T E: hwbm_oracle.

## Arms (size d; main size d = 0.1 as in the final study; sensitivity d = 0.05, 0.2)

- Radius: c -> (1 +- d) c (hwbm_intervention.dose_states).
- Angle: c -> R(+-t) c with chord 2 sin(t/2) = d (hwbm_intervention.phase_arm), so both arms
  move the activation by the same distance in the plane coordinates.
- The rest of the activation is unchanged. Predictions p from the closed form of the final
  normalisation and unembedding (checked against patched logits for the angle arm).

## Bayesian references (same family for both arms)

The posterior closest in KL to b whose first circular moment equals a target, the axial
marginal kept (the construction of hwbm_oracle.i_projection_rows, with a general target):
- radius: target (1 +- d) mu_1 (identical to the final study's reference at d = 0.1);
- angle: target exp(+- i s t) mu_1, where s = +-1 is the orientation of the calibration map
  from c to mu_1 (sign of the determinant of hwbm_carrier.fit_D on calibration rows).
Rows where the Newton solve does not converge are infeasible and are left out, with the count
reported.

## Statistics

With dp = p_plus - p_minus and dq = q_plus - q_minus over rows i of a population:
- A = sum <dp_i, dq_i> / sum |dq_i|^2 (size and direction);
- C = sum <dp_i, dq_i> / sqrt(sum |dp_i|^2 sum |dq_i|^2) (direction only);
- G = sqrt(sum |dp_i|^2 / sum |dq_i|^2) (size only), so A = C G.
Populations: E = the eligible rows of the final study (fixed by the Bayesian observer only,
at d = 0.1), intersected with feasibility of the arm; ALL = all feasible rows.
Intervals: percentile intervals from 2,000 row resamples, per model, not simultaneous.
Reproduction check: A of the radius arm on E at d = 0.1 and the largest random-plane value
must equal the stored outcome values of job 0323 to 1e-9.

## Controls and validity checks

- Random planes: the 32 frozen random planes of the final study. Radius control as in the
  final study. Angle control: rotate the activation's component inside the random plane, the
  shift rescaled to the Euclidean length of the real angle shift. A and C against the
  matching Bayesian reference.
- Support: fraction of patched states beyond the natural 99th-percentile distance
  (hwbm_support.arm_fraction) for every arm and size, beside the natural fraction.
- Normalisation: relative change of the normalisation scale under each arm; A and C
  recomputed with the scale frozen at its natural value.
- Size sensitivity: d = 0.05, 0.1, 0.2.

## Entropy analysis (for the question why a radial change sharpens almost always)

- Fraction of rows with H(p_plus) < H(p) < H(p_minus) for the radius arm, the angle arm and
  the random-plane radius controls.
- First-order terms of dH/d(dose) = -Cov_p(z, dz): the own-variance term Var_p(v), the cross
  term Cov_p(z - v, v) and the normalisation term, where v is the logit contribution of the
  scaled component; fraction of rows where the first-order sign matches the realised sign.
- Pure temperature comparison: dp_temp = softmax((1 + d) z) - softmax((1 - d) z); its
  direction agreement with the radius arm's dp and with the Bayesian dq.

## Reading rule fixed in advance

No pass/fail threshold and no new label. The article may say that the angle response is
"Bayes-like in direction" only if C on E is above 0.5 in every model with eligible rows and
above every random-plane value, and must report A, C and G for both arms side by side with
the support fractions. Whatever comes out is reported, including a result that contradicts
the expectation that the angle arm aligns better than the radius arm.

## Outputs

`jobs/0325/out/bridge_results.json` (all statistics), `bridge_rows_<model>.npz` (per-row terms
at d = 0.1, enough to recompute A, C, G and the intervals without the models), `run.log`.
Budget: at most two hours of computing; stop and record the limitation if exceeded.

## Amendment 1 (2026-12-13, after reading the first model's output, before any full run)

Finding R-0325-1. The first model reproduced the stored radius value exactly, and the angle
arm showed a full-size response (G 1.33) with no direction agreement (C 0.04). The cause is
in the final study's code, not in the networks: each model was trained on its own renaming
of the 36 tokens (`perm`), the Bayesian predictions q = b T E are in canonical token order,
and `hwbm_support.intervention_rows` compares `softmax(logits)` in the model's raw order with
q. Check on 1,024 TEST rows: KL(q || p) is 2.30 / 1.40 / 5.55 nat in raw order and 0.0037 /
0.0042 / 0.0040 nat in canonical order (models 620301, 620621, 620611). The learning gate
(`hwsb_eval.model_predictive`) converts with `to_canonical`; the intervention path does not.

Consequences recorded here:
- The stored values A_rad, A_rad minus placebo and the largest random-plane value of job 0323
  do not measure agreement with the Bayesian response. Entropy agreement, mode retention,
  coverage and every representation statistic do not depend on token order and stand.
- The frozen records are not edited and no frozen label is changed.
- This analysis puts the model's outputs in canonical order (`p[:, perm]`) for every
  statistic, and reports beside them the raw-order radius value, which must reproduce the
  stored value to 1e-9. Everything else in the protocol above is unchanged.

## Amendment 2 (2026-12-13, written while the main run was in progress, before its results were assembled)

Replication on fresh histories. The main run uses the TEST histories of the final study, and
amendment 1 was made after one model's output on those histories had been seen. To check that
nothing depends on those rows, the script is run a second time, unchanged except for the
sampling block (`BRIDGE_BLOCK=1`: 8,192 histories per environment from block 1 of the same
test stream, never drawn before in the project), into `jobs/0325/out_block1/`. The same
models, plane fit (calibration rows), arms, references, statistics and controls apply; the
reproduction check against stored values does not apply. The fresh-history values are
reported beside the main ones whatever they are, and nothing in the analysis is changed
after seeing them. This consumes block 1 of the test stream: a later registered test must
not use it.

## Technical note (2026-12-13, during the fresh-history run)

The fresh-history run stopped with a program error at the first slow-walk model: on block 1
no history of that model has a feasible radius reference (block 0 had one), and the
random-plane code took the maximum of an empty list. Three models had finished. The script
now skips the control block of an arm that has no feasible history, and a run restricted to
named models continues the partial results file. No statistic, population, seed or
reference was changed; the main run is unaffected (its control blocks were all non-empty).
The remaining six models were then run with the same command plus their names.
