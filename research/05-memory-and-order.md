# 5. Memory and order

[Programme](../README.md) · previous: [Learning the circle](04-learning-the-circle.md) · next: [What the prediction uses](06-what-the-prediction-uses.md)

A circle that can be read from the last symbol tells us little about inference. A filter that follows the walker combines all that it has seen, and its estimate of the direction depends on the early observations as well as the recent ones. The question is whether the angle of the network's loop does the same, and if so, whether it depends only on the content of the old observations or also on their order.

## How old memory is measured

Let $`m_{32}`$ be the mean direction of the hidden column according to the exact filter after 32 observations, and $`m_4`$ the same quantity computed from the last four alone. The difference $`r_4=m_{32}-m_4`$ is what the older observations add. By construction it has zero correlation with every function of the last four observations ([proof](proofs/finite-memory.md)). Read the angle of the network's loop as a unit vector in the plane. If this vector has positive covariance with $`r_4`$, that is, if the mean of their inner product is positive, then the angle depends on observations older than the last four.

Each study fixed in advance the loop to be read, a margin of 0.01 for the covariance, and the rule of decision. The exact filter was scored on the same histories, to give the scale.

## What was found

![Covariance with the older observations in five worlds, for the networks and for the exact filter](figures/memory.svg)

The sensor width is measured in cells. The probability of staying is the chance that the walker does not move at a given step. The second column gives the covariance in each of the three networks.

| World (sensor width, probability of staying) | Networks | Exact filter | Registered outcome |
| --- | --- | --- | --- |
| original (1.25, 0.20) | 0.0071, 0.0081, 0.0074 | 0.0085 | below the margin in 3 of 3 |
| wider sensor (1.75, 0.20) | 0.0438, 0.0423, 0.0435 | 0.0473 | above in 3 of 3 |
| slow walk (1.25, 0.83) | 0.0349, 0.0337, 0.0349 | 0.0365 | above in 3 of 3 |
| noisier sensor (2.00, 0.20) | 0.0776, 0.0832, 0.0833 | 0.0893 | above in 3 of 3 |
| noisiest, slower (2.50, 0.50) | | | no outcome |

The negative result in the first row is explained by the exact filter, which itself scores 0.0085, so no network could have passed without exceeding it. In this world the sensor is clear enough that the old observations add little. We then searched among worlds with the exact filter alone, chose one in which the old observations matter more, and trained new networks on it. In this world and in two others the networks passed, at 87–96% of the covariance of the exact filter.

In the noisiest world the loop of one network could not be read reliably, and the study returned no outcome for the world.

The prediction depends on the old observations as well. If only the symbols before the last four are exchanged, the predictions of the three networks of the wider sensor change along the direction in which the exact forecast changes, with a slope of 0.88–0.93. This concerns the whole prediction. The part of it that passes through the circle was not measured.

Forgetting costs more in a slow world. When the walker moves slowly, the loss paid by a filter that sees only the last eight symbols grows from 0.00025 nats in the original world to 0.0109 in the slow one, about 43 times as much. Across four worlds, six of the twelve networks predict better than that filter, among them all three of the slow world, and hence must use older observations. None of the three networks of the original world predicts better than it.

A large covariance with the old observations is not a good estimate of the position. In the original world, averaging the directions of the last eight symbols without weights gives a covariance of 0.027, three times that of the exact filter, and locates the walker less accurately (0.860 against 0.919). We use the measure only to establish dependence on the past, and not to compare the accuracy of predictors.

## The order of observations

A histogram of past symbols does not record their order. In the slow world we took 2,048 new histories, permuted a segment of each in 24 ways that keep the last symbols and the histogram, and tested the three networks already trained on it.

The first question is how much the order is worth. The networks gain 82–84% of what the exact filter gains from knowing the order. The whole gain is only 0.0004 nats, so the order is almost irrelevant in this task.

The second question is whether the order is used in a way that cannot be written as a sum of contributions, one for each symbol in its place. The networks recover 2.3–2.7% of the energy of this part of the filter's response, with lower bounds above zero. However, a calculation made afterwards showed that a purely additive rule keeps 99.4% of the filter's gain. Almost all of this gain is available to a weighted sum over time.

## Evidence

| Statement | Status | Where |
| --- | --- | --- |
| A function of the last four observations has zero covariance with $`r_4`$ | proved | [note](proofs/finite-memory.md) |
| Original world, below the margin | registered | [`tools/k4b/`](../tools/k4b/), [record](records/memory/original_world.json) |
| Choice of a world by the exact filter | registered search | [`tools/hws/`](../tools/hws/), [record](records/memory/world_sweep_oracle.json) |
| Wider sensor | registered, supported | [`tools/hwsc/`](../tools/hwsc/), [record](records/memory/wider_sensor.json) |
| Slow walk and noisier sensor | registered, supported | [`tools/hwsg/`](../tools/hwsg/), [slow walk](records/memory/slow_walk.json), [noisier sensor](records/memory/noisier_sensor.json) |
| Noisiest world | registered, inconclusive | [record](records/memory/noisiest_sensor.json) |
| Predictions follow changes in old observations | registered | [`tools/hwsu/`](../tools/hwsu/), [record](records/memory/old_history_moves_prediction.json) |
| Cost of forgetting in a slow world, unweighted average | retrospective | [paper, version 3](../papers/earlier-versions/Learning-the-Circle-v3.pdf), [current paper](order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf) |
| Value of order and recovery of the nonadditive part | registered | [study and replay](order-study/README.md) |
| Additive rule keeps 99.4% | computed afterwards | [current paper](order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf), Appendix A.6 |

An earlier attempt at the same question stopped before any score was released, because the graph used to read the loop was disconnected ([record](records/memory/first_attempt_feasibility.json)). Another stopped when the exact filter turned out to have no room above the margin for a memory of eight symbols. Both are described in [Failed and void results](failed-and-void.md).

## Connections and open questions

The order of observations is worth little in the slow world, and almost all of that little is available to a weighted sum over time. The world with holonomy on [page 3](03-beyond-homology.md) is the opposite case, in which counting the events is provably insufficient. The angle depends on the past, and by [page 6](06-what-the-prediction-uses.md) the prediction depends on the angle, but the two were shown on different networks, and the path from the old observations through the circle to the prediction has not been tested.

We would like a measure of memory that also ranks predictors by accuracy, and a bound on the rate at which the exact filter forgets in these worlds, for which we have only numerical values. It would also be natural to train a network on a task in which a nonadditive use of order is worth something.
