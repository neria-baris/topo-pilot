# Terms used in PROTOCOL.md and in the result files

`PROTOCOL.md` is the protocol exactly as it was written inside the project, so it uses the
project's working terms. The article uses plain names for the same things.

| In the protocol and result files | In the article |
|---|---|
| bridge, bridge analysis, job 0325 | the exploratory intervention analysis |
| final study, job 0323, `hwbm` | the final study of the loop's radius |
| world `w*`, `mid`, `lo` | the wider, noisier and slow-walk environments |
| rows, TEST rows, CAL rows | histories; test histories; calibration histories |
| token, token order, raw order | symbol; each model's own order of symbols |
| canonical order | the order of symbols used by the exact filter |
| dose, `doses` | the size d of the intervention (0.05, 0.1, 0.2) |
| radius arm, angle arm | scaling the loop's radius; rotating the loop |
| placebo, `controls` | the 32 random planes moved by the same distance |
| population `E`, `ALL` | eligible histories; all histories that have a reference |
| kappa, `mu_1` | the certainty r_B; the first circular moment M1 |
| `B1`, carrier plane | the fitted plane of the loop |
| `D` (in `D_singular_values`) | the linear map from the plane to the first moment |
| I-projection | the posterior closest in KL divergence with a given first moment |
| `sigma`, frozen scale | the scale of the final normalisation, held at its natural value |
| `test_block` 0 and 1 | the histories of the final study; the fresh histories |
| R-0325-1 | the symbol-order defect of the registered radial statistic |

Names of the form `hwbm_*.function` refer to the project's internal analysis code, which is
not part of this package. `bridge_verify.py` recomputes the reported statistics from the
per-history terms in `bridge_rows_*.npz` without that code.
