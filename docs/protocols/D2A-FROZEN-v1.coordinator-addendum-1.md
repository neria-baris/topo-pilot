# D2A-FROZEN-v1: coordinator addendum 1. S6 CPU ceilings doubled (owner addendum 5)

- **Authority:** archive/owner-decisions-20261015/OWNER_DECISIONS.addendum-5.md (the owner chose ×2). The base protocol, D2A-FROZEN-v1.md (CBE3117F…C90B), is not edited.
- **Scope:** this addendum replaces only the numeric CPU and wall limits in §4.7 (per-model note), §10.7 S6, §11.3 (supervisor budgets) and §11.5 (ceiling column and meter arguments). Every other line stays bound.

**Replacement values**
- Per-model cutoff: **7 CPU-h** (was 3.5; now 2.5 × the 2.8 CPU-h anchor, and 1.63 × the E4-maximum scenario of ≈ 4.30).
- Stage ceilings: preflight **2**, stage 0 **2**, stage 1 **14**, stage 2 **84**, stage 3 **12** CPU-h.
- Total ceiling: **114 CPU-h**.
- Meter per wave: `--max-cpu` = 3 × 7 × 3,600 = **75,600 s** (**50,400 s** for W1); `--max-wall` = **6 h**.

**Consequences for §11.5's scenarios.** At the E4 maximum, stage 1 (≈ 8.6) and stage 2 (≈ 51.6) now fit within their ceilings. The sentence "a W1 training would reach the 3.5 CPU-hour cutoff before 10k updates" no longer holds under the amended limit. Stage 3 stays unvalidated; its 12 CPU-h ceiling may still produce INCOMPLETE.

**Tests.** If an author-B test asserts the old numbers (the `Limits` assertions that Codex Q3 cites), that expectation is now wrong. The fix belongs to the **test author**, never to the implementer (rulings file, Q3).
