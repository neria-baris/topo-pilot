# 1. The circle in a forecast

[Programme](../README.md) · next: [Certificates for loops](02-certificates-for-loops.md)

A walker goes once around a cylinder. A good forecast of what the walker will emit next also changes as it goes around, and traces a closed curve of its own. We ask how many times that curve goes around, whether it must go around at all, and how its shape depends on the world and on the quantity that is predicted.

The question comes before any network. If the ideal forecast already has a circle, then a circle inside a network that predicts well may be a copy of the forecast, and says nothing yet about the world. If the forecast goes around twice while the world goes around once, the two explanations come apart and can be compared.

The world is a grid of $12\times12$ cells whose columns are arranged in a ring. A walker moves on it one step at a time and a noisy sensor emits one of 36 symbols that hint at its position. The symbols form a $6\times6$ array, so that one column of symbols covers two columns of cells. For any statistic of the history, such as the forecast, we average over all histories that ended in a given column. This gives twelve points in a fixed cyclic order, which we call a profile.

To count turns, join two points of the profile whenever their distance is at most $r$ and fill every clique. In the resulting Vietoris–Rips complex $`K_r`$ the circuit $0,1,\dots,11$ defines a class $`[\gamma]\in H_1(K_r;\mathbb Z)`$. Its *period* $`d_r`$ is the nonnegative generator of the group of values that classes of $`H^1(K_r;\mathbb Z)`$ take on $\gamma$. It is 1 when some circular coordinate winds once along the circuit and 2 when every coordinate winds an even number of times and one winds twice.

## What is proved

When a profile almost repeats itself after half a turn, every point is close to its neighbours and also to the points almost opposite it. Let $K(a,b)$ be the clique complex on $2m$ cyclic labels, $m\ge4$, whose edges join labels at cyclic distance at most $a$ or at least $m-b$, where $1\le a<m$, $-1\le b\le a$ and $a+b<m$. Then the pair $`(H_1(K(a,b);\mathbb Z),d)`$ is

| Long band | Condition | $`H_1`$ | Period |
| --- | --- | --- | --- |
| none, $b=-1$ | $3a<2m$ | $\mathbb Z$ | 1 |
| exact opposites, $b=0$ | $2a<m$ | $\mathbb Z^{m+1}$ | 1 |
| almost opposites, $b\ge1$ | $2a+b<m$ | $\mathbb Z$ | 2 |
| any other case | | 0 | 0 |

In the third row the homology is infinite cyclic, yet the circuit of the world is twice a generator. Several cases follow from the work of Adamaszek and of Adamaszek and Adams on cycle powers and cyclic graphs. The case $1\le b<a$ is computed in our paper.

![Three clique complexes on twelve labels, and a chart of the period for every pair of bands](figures/two_band.svg)

On twelve points there is a sharp threshold. Let them lie on the curve $(Ae^{i\theta},Be^{2i\theta})$, which combines a single turn with a double one. The circuit has period 2 over a range of scales exactly when $B^2>A^2/\sqrt3$. Perea and Harer had already found the double winding on this curve, with a sufficient sampling bound.

The persistence diagram does not determine the period. Two numberings of the same doubled hexagon have identical persistence diagrams, and their circuits have periods 1 and 2. Hence the period cannot be recovered from the diagram without the marked circuit.

Prediction alone does not force a circle. For any finite set of histories whose forecasts give every symbol a positive probability, there is a representation in 37 dimensions that reproduces every forecast exactly through a linear-softmax readout, and whose persistence bars in degree one are all as short as we like ([proof](proofs/loop-certificates.md), Theorem 3). It suffices to add one coordinate that numbers the histories, with a large enough scale.

## What was found

Networks go around as often as the forecast does. We trained transformers on the same histories with two different targets, one that repeats once per turn of the world and one that repeats twice. In all three seeds the full internal state has period 1 in the first task and period 2 in the second, exactly as the ideal forecast does, and the widths of the two period intervals almost agree.

| Task | Period | Width in the network | Width in the ideal forecast |
| --- | --- | --- | --- |
| Target repeats once per turn | 1 | 0.581 | 0.588 |
| Target repeats twice per turn | 2 | 0.317 | 0.325 |

The width is the length of the range of scales $r$ on which the circuit has the stated period, divided by the largest distance in the profile. Entries are medians over three training seeds and two samples of histories. We had also fixed in advance a test that asks whether the network's circle is wider than the forecast requires. It failed in every sample, and so we have no evidence that the network recovered the world beyond its task.

![Profiles of three trained networks: one turn, two turns, and an arc on the square closed artificially](../papers/topology-of-prediction/profiles.svg)

A circle can come from the sensor. On an ordinary square, columns 0 and 11 are far apart. If the sensor treats them as neighbours, the learned profile still closes into an apparent circle, of width 0.216, although the world has $`H_1=0`$. A computation on exact forecasts agrees with this. The table gives, for clouds of 1,000 forecasts, the certified ratio that is defined on [the next page](02-certificates-for-loops.md). A ratio above 1 proves a loop in the sample. The clouds there consist of beliefs, so the numbers are not comparable between the pages.

| World | Layout of the sensor | Certified ratio of scales, range over six samples |
| --- | --- | --- |
| cylinder | cylinder | 5.7–7.5 |
| cylinder | square | 1.46–1.62 |
| square | cylinder | 1.67–2.16 |
| square | square | none |

A ratio above 1 appears when either the world or the sensor closes the ring. The two middle rows are weak, however, and of the size that small loops of the sample can produce in a world without a hole. A circle in the forecast therefore does not reveal its source. To attribute it to the world, one needs a control world with the same sensor and without a hole.

One can also decompose the exact forecast into Fourier components around the ring. When the walker's column is shifted by one column of symbols, about 82% of the squared change of the logarithm of the forecast lies in the component that oscillates once per turn, 15% in the next and 3% in the third. The single turn thus dominates the usual forecast.

Three further observations help in interpreting the results. The paper makes them only briefly, and its [first drafts](../papers/README.md) discuss them at more length.

A profile is made of averages, and averages can hide structure. If two opposite states are equally likely in every column, their mean is constant and the profile is a point, although the states themselves still depend on the column. Everything above concerns profiles of means.

The factor two can also be seen as torsion in relative homology. When the period is 2 and $`H_1(K)=\mathbb Z`$, which has no torsion, the pair formed by the complex and the marked circuit $C$ has $`H_1(K,C;\mathbb Z)\cong\mathbb Z/2`$.

Folding the sensor and folding the target are different operations. If columns $x$ and $x+6$ have the same distribution of histories, then every statistic of the history has an even period or none. If only the target repeats, a network may keep the difference between the two columns without any loss in prediction, and the observation that it does not show a period of 1 is empirical.

## Evidence

| Statement | Status | Where |
| --- | --- | --- |
| Two-band theorem, threshold, hexagon example, readout transfer, symmetry control | proved | [paper](../papers/topology-of-prediction/You-Spin-Me-Round-Twice.pdf), Section 4 and Appendix A |
| Exact prediction does not force a loop | proved | [note](proofs/loop-certificates.md) |
| Networks follow the period of the forecast | criteria fixed before training | [paper](../papers/topology-of-prediction/You-Spin-Me-Round-Twice.pdf), Table 2 |
| A circle wider than the task requires | test failed | same |
| World against sensor, harmonic shares | exact computation on samples | [`tools/theory_exact/`](../tools/theory_exact/), [outputs](../docs/proposals/THEORY_OUTPUTS/) |

The trained weights, evaluation tables, protocol and code of the paper are in [`topology-study/`](topology-study/README.md), and its checks reproduce Tables 2 and 3 ([materials](materials.md)).

## Connections and open questions

The sensor folds twelve columns into six columns of symbols, and this is also why a single symbol determines only 5 of the 11 coordinates of a belief on [page 7](07-belief-forecast-uncertainty.md). A profile consists of twelve averages. For the cloud of all histories one needs the certificates of [page 2](02-certificates-for-loops.md). Since exact prediction is possible without a circle, its appearance in a network is a fact about training, which [page 4](04-learning-the-circle.md) studies. The forecast also inherits every [symmetry](proofs/symmetry.md) that the walk and the sensor share.

A later exploratory [study](matched-targets-study/CONCLUSIONS.md), with smaller networks trained for less time, matched the strength of the signal of the two targets. Its forecasts went to period 2 every time, but the full state met the criterion fixed in advance in only 4 of 12 comparisons, so the result of the paper may depend on depth, signal or training time. We do not know where the period of a trained network switches when the target is a mixture of one turn and two. Only the two ends were trained, and the theorem places the switch of the curve at $1/\sqrt3$. Nor do we know which conditions on a training procedure make the circle of the forecast appear in the full state. For worlds with more than one circle the period becomes a matrix, and the analogue of the theorem is open.
