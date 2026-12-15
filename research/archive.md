# Map of the material

[Programme](../README.md) · [Register of claims](claims.md)

The repository grew by studies, and its directories carry the short names they were given at the time. This page says what each of them is and where its result is reported. The weights and data that belong to them are listed in [Availability of materials](materials.md).

## Studies

| Directory | Study | Outcome | Page |
| --- | --- | --- | --- |
| [`src/topo_pilot/`](../src/topo_pilot/), [`reports/`](../reports/) | the first experiment: cylinder and square, 17 networks | supported, with two rejected secondary claims | [4](04-learning-the-circle.md) |
| [`tools/theory_exact/`](../tools/theory_exact/) | certificates, ceilings, hybrid worlds | computed | [1](01-circle-in-a-forecast.md), [2](02-certificates-for-loops.md) |
| [`tools/d1_seam/`](../tools/d1_seam/) | cylinder and Möbius strip, exact | passed | [3](03-beyond-homology.md) |
| [`tools/d2a/`](../tools/d2a/) | learning the orientation world | not learned | [3](03-beyond-homology.md) |
| [`tools/x2a_stage0/`](../tools/x2a_stage0/) | two tori and a Dehn twist, exact filter | passed | [3](03-beyond-homology.md) |
| [`tools/x6_stage0/`](../tools/x6_stage0/) | holonomy, exact | passed | [3](03-beyond-homology.md) |
| [`tools/x6_stage1/`](../tools/x6_stage1/) | holonomy, twelve networks | inconclusive | [3](03-beyond-homology.md) |
| [`tools/x6zc/`](../tools/x6zc/) | the control network that responded | unexplained | [3](03-beyond-homology.md) |
| [`tools/x4_oracle_profile/`](../tools/x4_oracle_profile/) | how fast the exact filter forgets | computed | [5](05-memory-and-order.md) |
| [`tools/x4_circle_history/`](../tools/x4_circle_history/) | first attempt to measure old memory | stopped | [5](05-memory-and-order.md) |
| [`tools/chart_diag/`](../tools/chart_diag/) | why the angle could not be read in that attempt | diagnostic | [5](05-memory-and-order.md) |
| [`tools/k4b/`](../tools/k4b/) | old memory in the original world | below the margin | [5](05-memory-and-order.md) |
| [`tools/hws/`](../tools/hws/), [`tools/hwsb/`](../tools/hwsb/) | search for a world, and its training pilot | a world selected; pilot passed | [5](05-memory-and-order.md) |
| [`tools/hwsc/`](../tools/hwsc/) | old memory, wider sensor | supported | [5](05-memory-and-order.md) |
| [`tools/hwsu/`](../tools/hwsu/) | effect of old observations on predictions | supported | [5](05-memory-and-order.md) |
| [`tools/hwsg/`](../tools/hwsg/) | old memory in three further worlds | two supported, one inconclusive | [5](05-memory-and-order.md) |
| [`tools/hwsd/`](../tools/hwsd/) | when the dependence appears in training | present from the first valid angle | [4](04-learning-the-circle.md) |
| [`research/order-study/`](order-study/) | order of observations, intervention analysis, theorem on joint forecasts | supported, exploratory, proved | [5](05-memory-and-order.md), [7](07-belief-forecast-uncertainty.md) |
| [`research/topology-study/`](topology-study/) | the paper *You Spin Me Round (Twice)*: period of the forecast and of the state, sixteen networks | criteria met, except the test of a wider circle | [1](01-circle-in-a-forecast.md), [4](04-learning-the-circle.md) |
| [`research/uncertainty-study/`](uncertainty-study/) | the follow-up manuscript: certainty and direction, separate and joint targets, eight networks | as reported in the manuscript | [7](07-belief-forecast-uncertainty.md) |
| [`research/matched-targets-study/`](matched-targets-study/) | period against strength of the target, chains fixed in advance, torus and Klein bottle | exploratory; full state met the criterion in 4 of 12 | [1](01-circle-in-a-forecast.md) |
| [`tools/c1prime/`](../tools/c1prime/), [`tools/c1prime_registry/`](../tools/c1prime_registry/) | replacing the angle along a fitted circle | inconclusive | [6](06-what-the-prediction-uses.md) |
| [`tools/c2_readout/`](../tools/c2_readout/) | exchange of the circle code | supported | [6](06-what-the-prediction-uses.md) |
| [`tools/c2_nd/`](../tools/c2_nd/) | complement of the code, and copies edited to ignore it | supported | [6](06-what-the-prediction-uses.md) |
| [`tools/hwbm/`](../tools/hwbm/) | rotating and scaling the loop, nine networks | one statistic void, two statements supported | [7](07-belief-forecast-uncertainty.md) |

## Documents

| Document | What it holds |
| --- | --- |
| [`PREREGISTRATION.md`](../PREREGISTRATION.md), [`PREREGISTRATION_X4.md`](../PREREGISTRATION_X4.md) | the rules of the first experiment and of its secondary analyses |
| [`docs/RESEARCH_PLAN_EN.md`](../docs/RESEARCH_PLAN_EN.md), [`docs/RESEARCH_SUMMARY.md`](../docs/RESEARCH_SUMMARY.md) | the original plan with its reasons and literature, and the decisions taken from it |
| [`docs/EXTENSIONS.md`](../docs/EXTENSIONS.md) | worlds planned beyond the cylinder: orientability, unions of tori, higher-dimensional holes |
| [`docs/proposals/RESEARCH_LANDSCAPE.md`](../docs/proposals/RESEARCH_LANDSCAPE.md) | related work, as it was read at the time |
| [`docs/proposals/X6_TOPOLOGICAL_INVARIANTS.md`](../docs/proposals/X6_TOPOLOGICAL_INVARIANTS.md), [`X5_GEOMETRY_OPTIMIZATION.md`](../docs/proposals/X5_GEOMETRY_OPTIMIZATION.md) | which invariants can be identified from observations, and how geometry may affect learning |
| [`docs/proposals/X5_RATE_MATCHED_SUCCESSOR_V1.md`](../docs/proposals/X5_RATE_MATCHED_SUCCESSOR_V1.md), [`D2_LEARNABILITY_DIAGNOSTIC_V1.md`](../docs/proposals/D2_LEARNABILITY_DIAGNOSTIC_V1.md) | designs that were not run |
| [`docs/protocols/`](../docs/protocols/), [`docs/x6/`](../docs/x6/) | protocols fixed before the studies of orientation, gluing, holonomy, the reading of the angle and the loop's radius, with their hashes |
| other files in [`docs/proposals/`](../docs/proposals/) | protocols, feasibility reports and corrections of the individual studies |
| [`state/DECISIONS.md`](../state/DECISIONS.md) | the log of decisions and corrections |
| [`docs/code_index/`](../docs/code_index/README.md) | generated index of the code |
| [`docs/archive/README-experiment-record.md`](../docs/archive/README-experiment-record.md) | the former front page, with the full account of the first experiment |
| [`docs/archive/`](../docs/archive/README.md) | superseded plans and drafts, with a table of their former paths |

## Names in the code

The programs, protocols and records use letters that the research pages avoid.

| Name | Meaning |
| --- | --- |
| E0 to E4, S0 to S8 | reports and stages of the first experiment |
| O, P, N, U | smooth, permuted, uninformative and fully visible sensors |
| K4b, HWS with a further letter | the studies of old memory |
| C1′, C2, C2ND | replacement and exchange of the circle, and exchange of its complement |
| HWBM | the study of the loop's radius |
| D-1, D-2a | the orientation world, exact and trained |
| X2A, X6, X6S1, X6ZC | the Dehn twist, and the three studies of holonomy |
| X4, X5 | the plan for causal tests, and the pair of flat and warped cylinders |
