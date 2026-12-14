# Topology, hidden worlds and prediction

**Neria Baris** · MSc Mathematics and Foundations of Computer Science, University of Oxford

A research programme between algebraic topology and deep learning. We build small hidden worlds whose shape is known exactly, train networks only to predict what those worlds emit, and ask how much of this shape a good predictor must retain, how much a trained network does retain, and which part its predictions use.

Take a walker who goes around a cylinder in the dark. At every step it emits a noisy symbol, and a network that never hears of any cylinder learns to predict the next one. After training there is often a circle in the network's internal states. It is natural to say that the network has discovered the cylinder. However, the best possible forecast also goes around in a circle as the walker does, so the circle in the internal states may only reflect the circle in the forecast. Moreover, some networks could give the same forecasts with no circle at all, and other worlds have a shape that homology does not see. Each of the seven questions below concerns one part of the following diagram.

![From a hidden world through histories, beliefs and forecasts to the states of a trained network, with the seven questions on the arrows](research/figures/programme.svg)

**Words used here.** A *world* is a grid of cells on which a walker moves, and the *sensor* is the noisy rule that turns its cell into a symbol. A *history* is the last 32 symbols. The *belief* is the exact probability of each cell given the history, computed by Bayes' rule, and the procedure that computes it is the *exact filter*. The *forecast* is the exact probability of each next symbol, obtained from the belief. The *state* is the list of 128 numbers at the end of the network after it has read the history. A *seed* is one independent training run, and a *sample* is a fresh draw of histories. A result is *registered* if its rule of decision was written down and committed in the project before the deciding data were read.

## The seven questions

| | Question | Where it stands |
| --- | --- | --- |
| 1 | [How many times a forecast goes around when the world goes around once](research/01-circle-in-a-forecast.md) | A theorem gives the number of turns, once or twice, from the pattern of columns whose forecasts are close. Trained networks go around as many times as the forecast does. |
| 2 | [When a finite cloud provably has a loop](research/02-certificates-for-loops.md) | A map to the circle that winds along a closed chain of points without jumping certifies a loop, and the barcode gives a ceiling on what any map can certify. |
| 3 | [Which features of a world are invisible to homology but visible to prediction](research/03-beyond-homology.md) | Orientation, gluing by a Dehn twist, and holonomy, with exact answers for an ideal predictor. Trained networks have not reliably learned any of them. |
| 4 | [Whether training makes the circle appear, and when](research/04-learning-the-circle.md) | It does, in three of three seeds and very early. Between 47% and 89% of the effect is already present in the embedding of the last symbol. The registered hypothesis that it appears only after the network begins to use the history was rejected. |
| 5 | [Whether the circle depends on the past](research/05-memory-and-order.md) | In the original world the past matters too little to tell. In three worlds where the exact filter depends on it more, the angle does as well, in nine of nine networks. |
| 6 | [Whether the prediction uses the circle](research/06-what-the-prediction-uses.md) | In three small networks on the original world, exchanging six coordinates tied to the circle carries 85% of the change of the prediction that a shifted history causes. |
| 7 | [Whether the circle represents certainty as well as direction](research/07-belief-forecast-uncertainty.md) | A theorem counts the coordinates of the belief that each target determines. The evidence from networks is partial, and one registered result is void. |

The questions depend on one another. Since the forecast may already contain a circle (1), a circle in a network (4) is evidence about the world only if it goes beyond the one in the forecast, and a certificate (2) is needed to establish that a finite cloud has a loop at all. Whether the circle depends on the past (5) and whether the prediction uses it (6) are separate questions, and its interpretation depends on what the training target determines (7). Finally, worlds can differ in ways that homology does not detect (3).

## Selected results

**The circle of the world can be twice a generator.** Average the forecast over all histories that end in the same column, and the twelve columns give twelve points in cyclic order. When every point of this closed profile is close to its neighbours and also to the points almost opposite it, and these two bands are not too wide, the first homology of its Vietoris–Rips complex is $\mathbb Z$, and the circuit that the world runs through is twice a generator. Networks trained on a forecast that repeats twice per turn show this period in their full internal state. Networks trained on the same histories with a forecast that repeats once do not.

![Twelve points joined to their neighbours, to their exact opposites, and to the points almost opposite](research/figures/two_band.svg)

**Exact prediction does not force a circle.** For any finite set of histories whose forecasts give every symbol a positive probability, there is a representation in 37 dimensions that gives every forecast exactly and whose persistence bars in degree one are as short as we like. The presence of a circle in a trained network therefore does not follow from the accuracy of its predictions. [Proof](research/proofs/loop-certificates.md).

**The order of events matters exactly when there is holonomy.** In a world built from a flat $`S_3`$ local system on a punctured torus, counting how often each seam was crossed in each direction, since the sheet was last seen, is enough for optimal prediction if and only if the holonomy around the puncture is trivial. No window of seven symbols contains any information about the order that bears on the next symbol, and a window of eight does. [Theorems](research/proofs/holonomy.md).

![Crossing the two seams in different orders leads to different sheets](research/figures/order.svg)

**The angle of the loop depends on old observations in three worlds.** We measure this by a covariance that vanishes for every function of the last four observations. Nine networks in three worlds exceed the margin fixed in advance, and reach 87–96% of the covariance of the exact filter.

![Dependence of the loop on old observations in five worlds](research/figures/memory.svg)

**One observation determines 5 coordinates of the belief out of 11, all single later ones 9, and two consecutive ones together all 11.** The training target thus determines only part of the belief in the first two cases. This does not bound what can be read from a trained state, as [page 7](research/07-belief-forecast-uncertainty.md) shows. [Theorem](research/order-study/internal/JOINT_FORECAST_THEOREM.md).

About half of the registered questions about trained networks were answered in the negative or not at all. Each statement in the repository carries its standing, from *proved* to *void*, in the [register of claims](research/claims.md). The studies that failed, and the one result that was withdrawn, have [a page of their own](research/failed-and-void.md).

## Papers

| | |
| --- | --- |
| **You Spin Me Round (Twice): The Topology of Prediction** | [PDF](papers/topology-of-prediction/You-Spin-Me-Round-Twice.pdf) · [source](papers/topology-of-prediction/source/). Questions 1 and 4. |
| **Learning the Circle, Representing Uncertainty** | [PDF](research/order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf) · [Hebrew](research/order-study/paper/Topo-Pilot-Article-v4.1-HE.pdf) · [data and replay](research/order-study/README.md). Questions 4 to 7. |
| **Follow-up on joint targets** | [PDF](papers/circle-and-uncertainty-followup/Learning-the-Circle-Followup.pdf). Question 7. |

The results on certificates (2) and on orientation, gluing and holonomy (3) have not appeared in a paper. [Earlier versions](papers/README.md) are kept, with a note on what each contains that the final ones do not.

## Where to start

- **With a background in topology**, begin with [the circle in a forecast](research/01-circle-in-a-forecast.md), then the [certificates](research/proofs/loop-certificates.md) and the [holonomy note](research/proofs/holonomy.md). Neural networks enter them only in the results of the experiments.
- **With a background in machine learning**, begin with [learning the circle](research/04-learning-the-circle.md), then [memory](research/05-memory-and-order.md) and [use](research/06-what-the-prediction-uses.md).
- **To judge the evidence**, read the [register of claims](research/claims.md) and the [failed and void results](research/failed-and-void.md), then [reproduce](research/reproduce.md) the part that runs in a minute.
- **To see what is left**, read the [open questions](research/open-questions.md).

## The repository

| Path | Contents |
| --- | --- |
| [`research/`](research/) | the seven research pages, [proofs](research/proofs/), [outcome records](research/records/README.md), figures, and the replay of the [order study](research/order-study/README.md) |
| [`papers/`](papers/README.md) | manuscripts, current and earlier |
| [`src/topo_pilot/`](src/topo_pilot/) | worlds, exact filter, networks and topology of the first experiment |
| [`tools/`](tools/) | the later studies, one directory for each, with protocols and code |
| [`reports/`](reports/), [`docs/`](docs/) | reports of the first experiment, plans and protocols |

A [map of all the material](research/archive.md) says what each study directory and document is, and where its result is reported, and explains the short names used in the code. The front page that this one replaces is [kept in full](docs/archive/README-experiment-record.md).

Code is under the [MIT licence](LICENSE), and the documentation under the terms in [LICENSE-docs](LICENSE-docs).
