# HWBM-DESIGN-v1, amendment 1 (owner addendum 49, 2026-11-08)
The frozen file HWBM-DESIGN-v1.md is unchanged and keeps its sha256. This text adds to it; where they differ, this text wins. Result-blind: no model-phase study row had been drawn.

Also recorded here, as corrections of fact found on the real path:
- **§12 l.226:** hwsg-store has no obligation file. It is covered by a fail-closed array-family source (job 0309 F-1, job 0311 G-5, G-6).
- **§3 l.59, §7.3 l.130:** E1 forms the intervention logits on VAL, sealed, so the intervention family's power is measured (0309 F-7).
- **§8.1 in P1:** a statistic disabled in a world by the O gates carries no claim and does not count in its family's power; a family with no remaining statistic is NOT_APPLICABLE (0309 F-8).
- **§7.3 l.130 in E2:** a family failing P1 stays report-only, and the endpoint code enforces this (0309 F-9, 0311 G-2, G-3).
- **§11 l.223 KR3:** the statistic is G_{R|C} under the decoy carrier, with every carrier-dependent confound recomputed under it (0309 F-10). It is shown able to fire by a planted case (0311 G-1).

## A1. Report-only statistics per model, at the endpoint (§6)
None is in Θ; none enters c_α, P1, N*, or any licence. Each comes with a marginal bootstrap interval from the same endpoint draws, labelled "marginal, not simultaneous".
- **G_{R|C, no norms}:** the increment with group 6 removed from C. §6 l.89 already lists it as reported; it was not implemented.
- **G_{R|C, complement norm}:** the increment with group 6 reduced to ‖a⊥‖.
- **R²_norms:** out-of-sample R² of r on the four columns of group 6, OLS fitted on CAL and evaluated on TEST. It uses no certainty quantity.

## A2. RADIUS_SIZE_NOT_SEPARABLE (§13)
- **Rule:** CFID passed, the representation family not disabled, lower G_R > M, and NOT lower G_{R|C} > M.
- **Meaning, in reports:** "the radius predicts certainty, and within the tested predictors it cannot be separated from the overall activation size". Never "no information", never "only a confound".
- **Summary precedence:** after FEW_HARMONICS, before ANGLE_ONLY (they exclude each other, as ANGLE_ONLY needs upper G_R ≤ M), before CONFOUND_DRIVEN.
- **CONFOUND_ASSOCIATED_RADIUS when A2 holds:**
  - if group 6 is the only named group, the flag is false: the norms contain the radius by the identity ‖a−a0‖² − ‖a⊥‖² = ‖a_par‖², so naming them is not evidence of confounding;
  - if other groups are named too, the flag stays true with only those groups named, and the summary stays RADIUS_SIZE_NOT_SEPARABLE.
- **Cross-world:** added to the export's per-world and cross-world claim keys with the same 3/3 rule as the others.
- **Unchanged:** every other label, margin, and the primary estimand.

## A3. Reporting duty
Every report of a G_{R|C} outcome gives R²_norms beside it. When G_{R|C, complement norm} is positive while the primary is not, the report says the sensitive statistic cannot tell radius from overall size, and that on planted targets it reported a finding when only overall size carried the target (job 0313). The radial intervention, in the worlds where it is licensed, is the separate evidence.
