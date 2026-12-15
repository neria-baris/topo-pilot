# 7. Belief, forecast and uncertainty

[Programme](../README.md) · previous: [What the prediction uses](06-what-the-prediction-uses.md) · next: [Register of claims](claims.md)

A belief about the walker has a direction, where it probably is, and a certainty, how sure we are. On the circle the two appear together in one complex number, the first moment

```math
M=\sum_x b(x)\,e^{2\pi ix/12},
```

whose angle is the direction and whose length measures the concentration. The loop in the network also has an angle and a radius. It is tempting to read the one as the other, and say that the network represents its uncertainty as the radius of the loop. We ask when such a reading can be justified at all, and what the networks say.

## What a prediction determines

A network is trained on predictions, so it is pushed to represent only what its targets depend on. For the twelve columns, a belief has 11 free coordinates. The targets determine the following numbers of them.

| What is predicted | Coordinates of the belief that it determines |
| --- | --- |
| the next symbol | 5 of 11 |
| the symbol at each later time, separately | 9 of 11 |
| the next two symbols together | 11 of 11 |

The count is a theorem, with a general form. For $2m$ columns seen through $m$ symbols as in our worlds, the three numbers are $m-1$, $2m-1-\gcd(2,m)$ and $2m-1$. Two beliefs may therefore agree on every single future observation and still differ, and no accuracy on separate observations can tell them apart. One joint observation of two consecutive symbols can.

Another relation limits what can be concluded on the usual task. Along the first harmonic, the belief and the forecast of the next symbol are proportional up to an absolute error of 0.0016 in the original world, and of at most 0.005 in all five. A radius that carries the certainty of the belief carries the certainty of the forecast too, and on the usual task nothing distinguishes the two descriptions.

![Four descriptions of the plane of the loop and what would separate them](order-study/paper/hypotheses.svg)

## What was found in the plane of the loop

The following results come from the nine networks of the wider, slow and noisier worlds of [page 5](05-memory-and-order.md), and compare what happens when the loop is changed by hand with what an exact filter would do if its belief were changed in the corresponding way. We write $C$ for the cosine between the two changes of the prediction, and $A$ for the part of the network's change that lies along the filter's, as a fraction of the size of the latter.

| Change | Direction $C$ | Size $A$ | Networks |
| --- | --- | --- | --- |
| Rotating the loop | 0.92–0.95 | 1.11–1.27 | nine |
| Scaling its radius | 0.73–0.87 | 0.47–0.56 | six |

Rotation behaves like a change of direction in the belief, with some overshoot. Scaling moves the prediction in the direction of a change of certainty, with about half the expected size. Larger radius gives a sharper prediction in more than 99.9% of the histories tested. A plain change of temperature agrees with the filter's direction about as well (0.82–0.83), so this agreement alone would not single out the radius. After the temperature part is removed from both sides, $C$ is 0.68–0.86.

These comparisons are exploratory. The registered analysis of the radius is void, because the two predictions it compared were stored with their symbols in different orders. The defect was found after the result, the registered verdict was withdrawn and not replaced, and the numbers above come from a corrected analysis that was not registered. The statement about sharpness does not depend on the defect.

Two further facts limit the reading of the radius as certainty. It can be predicted at 90–97% from the sizes of the network's activations, so it is not shown to be a coordinate of its own. The comparison also covers only histories on which the changed belief exists and keeps the most likely symbol of the exact filter. These are 78% and 99% of the histories in two of the worlds, and none in the slow world.

The entropy of the belief can be decoded from the state of the three slow-world networks with $R^2$ of 0.66–0.68, against 0.62 from the network's own prediction and about zero from the direction alone. This does not show that the prediction uses it.

## New networks and a target that needs more

A later manuscript repeats the comparison prospectively on four newly trained networks, with the rule fixed beforehand.

| Change | Direction $C$ | Ratio of sizes |
| --- | --- | --- |
| Rotating the loop | 0.940–0.947 | 1.16–1.21 |
| Scaling its radius | 0.839–0.854 | 0.46–0.54 |

The direction of the loop was again followed more faithfully than its radius, in all four networks. Neither change met the stricter criterion that 80% of the histories should fall within a joint tolerance of the exact answer.

The manuscript then tests a related idea on a law designed for the purpose. After the usual 32 symbols the network predicts two further symbols. One kind of network is trained on the joint law of the two, and the other on the product of their separate laws. The product does not change when the direction of the belief is turned by half a circle, and the joint law does. The question is whether the direction, including the sign that the first target ignores, can be read from the state by comparing a history with its half-turn. With two seeds of each kind, it can be read with $R^2$ of 0.99 from the networks trained on the joint law and 0.97 from the others, against 0.83 from an untrained network. The difference between the two targets was below the 0.10 fixed in advance, and so we found no clear effect of the target on what can be read from the state. Since the second number is already close to 1, the test could hardly have found one. It is also no equivalence result, and it does not test the theorem on the original walk.

A separate project, called Three Graphs, asks what becomes of evidence that bears on the world but not on the forecast. In a world of seven rooms, one hidden bit was needed for the answer and another, equally well supported by the observations, was not. Four networks of two blocks were trained, from two initialisations.

The needed evidence became fully readable in all four. The other became less readable by a linear decoder in three of the four, from 0.81 to 0.19 in one of them, and it stayed above chance level. Similar partial suppression was reported before in other settings ([Hermann and Lampinen, 2020](https://arxiv.org/abs/2006.12433); [Lambrechts, Bolland and Ernst, 2022](https://arxiv.org/abs/2208.03520)), and we claim nothing new about networks. The larger experiment that had been planned was cancelled, because its most probable outcome was already known.

The pilot also raised two methodological points. A test intended to show that a network composes two moves of the world turned out, by direct calculation, to be solvable exactly without any composition. Moreover, the failure of a linear decoder to find the strength of a belief says little, since it fails equally on the exact belief.

## Evidence

| Statement | Status | Where |
| --- | --- | --- |
| Ranks 5, 9, 11 and the general formula | proved | [theorem](order-study/internal/JOINT_FORECAST_THEOREM.md), [paper](order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf), Appendix E |
| Sharper prediction at larger radius | registered, supported in six networks | [paper](order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf), [`tools/hwbm/`](../tools/hwbm/) |
| Directions and sizes for nine networks | exploratory | [bridge analysis](order-study/bridge/), paper |
| Registered analysis of the radius | void | [Failed and void results](failed-and-void.md) |
| Entropy readable from the state | computed afterwards | paper |
| Four new networks; separate and joint targets | prospective rules, two seeds in the second part | [manuscript](../papers/circle-and-uncertainty-followup/Learning-the-Circle-Followup.pdf) |
| Three Graphs | exploratory, four small networks | not checkable here, since the repository of the project is not public |

The code, weights, protocol and results of the later manuscript are in [`uncertainty-study/`](uncertainty-study/README.md) ([materials](materials.md)).

## Connections and open questions

The count of coordinates continues [page 1](01-circle-in-a-forecast.md), where a target that repeats hides half of the turn. The gain from two symbols observed jointly has a parallel on [page 3](03-beyond-homology.md), where at certain histories the forecast of one step does not see the orientation and the forecast of two steps does.

It is open whether a network trained on joint observations uses the additional coordinates, beyond having them. A task in which the certainty of the belief and the certainty of the forecast move in opposite directions would separate the two, which the present task cannot do. One may also ask whether some rotation in trained networks matches the filter in size as well as in direction. A [proposed experiment](order-study/NEXT_EXPERIMENT.md) is written and was not run.
