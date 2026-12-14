# Register of claims

[Programme](../README.md)

Every result stated on the research pages is listed here with its standing. *Proved* means a mathematical statement with a written proof, checked inside the project and not refereed. *Exact* means a computation on the hidden process and its exact filter, in rational arithmetic or with bounds on the error, with no network involved, and *sampled* means the same with histories drawn at random. A *registered* result is a statement about trained networks whose rule of decision was fixed before the deciding data were read, and its outcome may be support, rejection or no decision. An *exploratory* measurement was chosen or corrected after the data were seen. A *void* result was withdrawn because of a defect.

For registered studies, *supported* and *rejected* refer to the rule as it was written. *Inconclusive* means that the rules allowed no decision, usually since a check that had to pass first did not.

The registrations were dated and committed inside the project. Apart from what the public history of this repository shows, they have no external timestamp.

## The circle in a forecast

| # | Claim | Standing | Support |
| --- | --- | --- | --- |
| 1 | Homology and period of the clique complexes with two bands of edges | Proved; the case $1\le b<a$ is computed in our paper, the cases $b=-1$ and $b=a$ follow from known results, and $b=0$ is elementary | [paper](../papers/topology-of-prediction/You-Spin-Me-Round-Twice.pdf), Theorem 1 |
| 2 | Period 2 on the curve of twelve points exactly when $B^2>A^2/\sqrt3$ | Proved | paper, Corollary 2 |
| 3 | Unmarked persistence diagrams do not determine the period | Proved by example | paper, Section 4 |
| 4 | For every finite set of histories some exact predictor has only negligible loops | Proved | [note](proofs/loop-certificates.md), Theorem 3 |
| 5 | Trained networks have the period of the ideal forecast, 1 or 2, in three seeds | Registered, in the sense that criteria were fixed before training | paper, Table 2 |
| 6 | The network's circle is wider than its forecast requires | Registered, failed in all samples | paper, Section 6 |
| 7 | On a square whose sensor closes into a ring the learned profile closes as well | Registered as a control | paper, Table 2 |
| 8 | A certified ratio above 1 in the forecast cloud appears when either the world or the sensor closes the ring; it is large only when both do | Sampled | [outputs](../docs/proposals/THEORY_OUTPUTS/) |
| 9 | The exact filter is equivariant under the symmetries that the walk and the sensor share, and a network with small excess loss is nearly equivariant in its output | Proved; elementary | [note](proofs/symmetry.md) |

## Certificates for loops

| # | Claim | Standing | Support |
| --- | --- | --- | --- |
| 10 | Any map to the circle with $`\delta<r^*`$ and nonzero winding certifies a bar covering $`[\delta,r^*)`$ | Proved; elementary | [note](proofs/loop-certificates.md), Theorem 1 |
| 11 | No map certifies a ratio above $\max d/b$ | Proved | note, Corollary 2 |
| 12 | A linear-softmax readout bounds $`r^*`$ from below | Proved | note, Theorem 5 |
| 13 | Loops of beliefs pass to representations of bounded distortion | Proved | note, Theorem 4 |
| 14 | One fixed map on the cylinder exceeds the ceiling of the square at 500, 1,000 and 2,000 histories | Sampled, three samples per size | [output](../docs/proposals/THEORY_OUTPUTS/kappa_ceiling_500_1000_2000.json) |
| 15 | The ceiling of a world without a hole grows at most logarithmically | Conjecture | note, open questions |

## Beyond homology

| # | Claim | Standing | Support |
| --- | --- | --- | --- |
| 16 | Orientation enters the likelihood only through readings after an odd number of seam crossings | Proved | [note](proofs/orientation-and-gluing.md), Theorem 2 |
| 17 | One-step forecasts are blind to orientation where two-step forecasts are not, with a closed formula | Proved and Exact | note, Theorems 1 and 3; [record](records/beyond_homology/orientation_oracle.json) |
| 18 | One training recipe learns the orientation world well enough to be tested | Registered, failed | [record](records/learning/learnability.json) |
| 19 | A single symbol carries no information about a Dehn twist, and longer histories accumulate it | Exact up to 4 symbols, Sampled beyond | [record](records/beyond_homology/dehn_twist_oracle.json) |
| 20 | Counts of crossings in each direction suffice for prediction exactly when the holonomy at the puncture is trivial | Proved | [note](proofs/holonomy.md), Theorem 2 |
| 21 | Windows of 7 symbols carry no information about order that affects the next symbol, and 8 suffice | Proved | note, Theorem 3 |
| 22 | Trained networks use the order of crossings at the registered size | Registered, inconclusive (mean response 0.061 against 0.25) | [record](records/beyond_homology/holonomy_trained.json) |
| 23 | The cause of the response of one abelian control network to order | Registered study, cause not found | [record](records/beyond_homology/holonomy_placebo_check.json) |

## Learning the circle

| # | Claim | Standing | Support |
| --- | --- | --- | --- |
| 24 | Training increases loop persistence on the cylinder more than on the square | Registered, supported in 3 of 3 seeds | [report](../reports/E2/summary.md) |
| 25 | The leading loop follows the hidden column, agreement 0.88–0.89 | Descriptive, planned | [report](../reports/E4/summary.md) |
| 26 | Distances between states follow beliefs better than last-symbol beliefs, 48 of 48 | Registered as a question of sign, consistent | [report](../reports/E2/summary.md) |
| 27 | The contrast survives a permuted sensor | Registered, not met; uninformative, since exact beliefs fail as well | [report](../reports/E3/condition_P.md) |
| 28 | The loop rises only after the network uses history | Registered, rejected | [report](../reports/E3/summary.md) |
| 29 | Warping the cylinder delays learning by at least 250 steps | Registered, rejected | [record](records/learning/kernel_pair_verdict.json) |

## Memory and order

| # | Claim | Standing | Support |
| --- | --- | --- | --- |
| 30 | The residual $`r_4`$ has zero covariance with every function of the last four observations | Proved | [note](proofs/finite-memory.md) |
| 31 | The loop's angle depends on observations older than four, in three worlds | Registered, supported in 9 of 9 networks | [wider](records/memory/wider_sensor.json), [slow](records/memory/slow_walk.json), [noisier](records/memory/noisier_sensor.json) |
| 32 | The same in the original world | Registered, below the margin in 3 of 3; the exact filter is below it as well | [record](records/memory/original_world.json) |
| 33 | The same in the noisiest world | Registered, inconclusive | [record](records/memory/noisiest_sensor.json) |
| 34 | The dependence is present when the angle first becomes valid, in the world with the wider sensor | Registered, in 3 of 3 networks | [record](records/memory/onset_in_training.json) |
| 35 | Predictions follow changes confined to old observations, in the world with the wider sensor | Registered, supported in 3 of 3 | [record](records/memory/old_history_moves_prediction.json) |
| 36 | Forgetting beyond eight symbols costs about 43 times more in a slow world | Exploratory, about the exact filter | [paper, version 3](../papers/earlier-versions/Learning-the-Circle-v3.pdf) |
| 37 | Networks recover 2.3–2.7% of the nonadditive part of the response to order | Registered, supported in 3 of 3 | [study](order-study/README.md) |
| 38 | An additive rule keeps 99.4% of the value of order | Exploratory, about the exact filter | [paper](order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf), Appendix A.6 |

## What the prediction uses

| # | Claim | Standing | Support |
| --- | --- | --- | --- |
| 39 | Exchange of a six-dimensional circle code carries 0.85 of the response of the prediction | Registered, supported in 3 of 3 | [record](records/use/exchange.json) |
| 40 | The complement of the code carries 0.14–0.15; in copies edited to ignore the code, the method returns 0.02–0.03 | Registered, supported in 3 of 3 | [record](records/use/removal_and_complement.json) |
| 41 | Replacing the angle along a fitted circle changes the prediction accordingly | Registered, inconclusive, stopped at calibration | [record](records/use/replacement_along_circle.json) |

## Belief, forecast and uncertainty

| # | Claim | Standing | Support |
| --- | --- | --- | --- |
| 42 | The next symbol, all single later symbols, and two symbols jointly determine 5, 9 and 11 coordinates of the belief | Proved, with a general formula | [theorem](order-study/internal/JOINT_FORECAST_THEOREM.md) |
| 43 | A larger radius sharpens the prediction in more than 99.9% of eligible histories | Registered, supported in six networks | [paper](order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf) |
| 44 | The registered comparison of the radius with the exact filter | Void | [account](failed-and-void.md) |
| 45 | Rotation moves the prediction in nearly the direction of a rotated belief, $C$ 0.92–0.95, and 11–27% too far | Exploratory, nine networks | [analysis](order-study/bridge/) |
| 46 | Scaling moves it in a similar direction to a change of certainty, $C$ 0.73–0.87, by about half the size | Exploratory, six networks | [analysis](order-study/bridge/) |
| 47 | The direction of the loop is followed more faithfully than its radius | Prospective rule, met in 4 of 4 new networks | [manuscript](../papers/circle-and-uncertainty-followup/Learning-the-Circle-Followup.pdf) |
| 48 | Training on a joint target makes the half-turn sign of the direction more readable from the state, by 0.10 in $R^2$ | Prospective rule, not met, two seeds | same |
| 49 | Evidence that the forecast does not need becomes less linearly readable | Exploratory, 3 of 4 small networks | [page 7](07-belief-forecast-uncertainty.md); not checkable from this repository |
