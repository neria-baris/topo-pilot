# 4. Learning the circle

[Programme](../README.md) · previous: [Beyond homology](03-beyond-homology.md) · next: [Memory and order](05-memory-and-order.md)

We hide a walker on a surface and show a transformer only the symbols that the walker emits. It is trained to predict the next one, and nobody tells it that there is a surface. We ask whether training makes the topology of the surface appear in the states of the network, and when.

The surfaces are a cylinder and a square. They have the same number of cells, the same rule of motion and the same sensor up to the seam, and they differ in one Betti number. The network is small (4 blocks, 4 heads, width 128) and is trained from scratch, so that everything in it was learned from the symbols.

For each trained network we collect the internal states of 512 new histories, take their pairwise distances, and compute the persistent homology of the cloud in degree one. The score $S$ is the length of the longest finite bar divided by the 95th percentile of the distances. The quantity of interest is the growth of $S$ during training on the cylinder minus its growth on the square. It is compared with the variation between samples, for three seeds and eight samples each. The comparison and its rule were written down before the runs, in the [preregistration](../PREREGISTRATION.md).

## What was found

The contrast appears with training. It was positive in 8 of 8 samples for every seed, and above the variability threshold in all three.

The threshold is the largest 95th percentile of the differences of $S$ between samples of the same network. The agreement is a circular correlation, equal to 1 when the two angles differ by a constant rotation or reflection.

| Seed | Median contrast | Threshold | Agreement of the loop's angle with the hidden column |
| --- | --- | --- | --- |
| 1729 | 0.158 | 0.097 | 0.891 |
| 2718 | 0.176 | 0.084 | 0.892 |
| 3141 | 0.173 | 0.084 | 0.884 |

![The contrast between cylinder and square in eight samples for each seed](../reports/E2/fig_f1_contrasts.png)

The angle of the loop follows the hidden column. The circular coordinate of the longest bar agrees with the direction of the hidden column at 0.88–0.89, where an untrained network scores 0.06–0.12 and the exact belief scores 0.915. The coordinate was never given to the network.

![Circular coordinates recovered from the network against the hidden column](../reports/E4/fig_circular.png)

The distances follow those between exact beliefs. In all 48 samples, eight for each of six networks, the distances between internal states follow the distances between exact beliefs better than they follow the distances between beliefs based on the last symbol alone.

## What this does not show

Three controls, reported in the same study, limit how far the result goes. The embedding of the last symbol already accounts for 47–89% of the contrast, so a good part of the circle is available before any history is used. A linear decoder reads the belief from the state with $R^2=0.83$, and reads it from the exact forecast of the next symbol with $R^2=0.84$. The state carries no linear surplus over the forecast. Finally, when the sensor's symbols are permuted so that neighbouring cells no longer emit similar symbols, the contrast disappears. This does not indicate a failure of the network, since the exact beliefs do not separate the two worlds by this measure either.

The circle is therefore learned and follows the world, and the experiment does not decide whether it reflects the world beyond what the forecast needs. [Page 1](01-circle-in-a-forecast.md) returns to this with a task built to separate the two.

## When it appears

We expected the loop to appear only once the network had begun to use the history. The expectation was registered, and it failed. In all three networks on the cylinder the raw score rose after 50 steps, before the first sign of history use at 100. It rose as early on the square.

![Loop score and prediction loss during training](../reports/E3/fig_dynamics.png)

The raw score can rise for reasons that have nothing to do with the circle, and so a later study asked a narrower question on three other networks, trained in the world with the wider sensor of [page 5](05-memory-and-order.md). The question was whether the angle, when it first passes its checks, already depends on observations older than the last four. In all three networks the dependence was present at that checkpoint or earlier, and in none did it appear only afterwards. The angle first passes its checks after 200, 400 and 200 steps of 5,000, and the dependence is present by steps 200, 100 and 100. The checkpoints are too sparse to say which came first.

A second pair of worlds has the same states, the same sensor and the same topology, and differs in how fast the walker moves in different parts of the cylinder. One member of the pair is flat and the other is warped. We expected the warped world to be learned at least 250 steps later. The delays were 250, 0 and 0 steps. The claim required the delay in every pair, and was rejected. The experiment leaves open whether geometry has another effect, since the warping also changes the speed of the walk.

## Evidence

| Statement | Status | Where |
| --- | --- | --- |
| Contrast between cylinder and square | registered, supported | [report](../reports/E2/summary.md), [preregistration](../PREREGISTRATION.md) |
| Agreement of the angle, linear decoding, controls | descriptive, fixed before the data were read | [report](../reports/E4/summary.md), [interpretation](../reports/E4/interpretation.md) |
| Distances follow beliefs, 48 of 48 | registered as a question of sign, consistent | [report](../reports/E2/summary.md) |
| Permuted sensor | registered rule not met, and not informative by design | [report](../reports/E3/condition_P.md) |
| The loop waits for the use of history | registered, rejected | [report](../reports/E3/summary.md) |
| Old observations present by the time the angle is valid | registered | [`tools/hwsd/`](../tools/hwsd/), [record](records/memory/onset_in_training.json) |
| Warped world learned 250 steps later | registered, rejected | [feasibility](../docs/proposals/X5_G1_FEASIBILITY_REPORT.md), [protocol](../docs/proposals/X5_G1_TRAINING_PROTOCOL_V4.md), [record](records/learning/kernel_pair_verdict.json) |

The pipeline was rerun from a clean copy on the same machine, with one of the 17 training runs repeated. All 307 files shared with the original were reproduced bit for bit, and the rerun nevertheless counts as a failed gate, because one timing record was missing from the original run. The [record of the experiment](../docs/archive/README-experiment-record.md) keeps this entry as it was.

## Connections and open questions

The embedding of the last symbol accounts for so much of the circle that its presence alone says little about inference, and [page 5](05-memory-and-order.md) therefore isolates the part of the angle that comes from older observations. Agreement between the angle and the hidden column does not show that the network uses the angle either, and this is the subject of [page 6](06-what-the-prediction-uses.md).

The main open question is what in the training procedure selects a representation with a circle, when the same forecasts are available without one. A denser set of early checkpoints would show whether the circle or the use of history comes first. The effect of curvature itself should be tested with the speed of motion held equal.
