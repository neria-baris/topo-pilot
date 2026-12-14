# Topology, hidden worlds and prediction

Neria Baris · MSc Mathematics and Foundations of Computer Science, University of Oxford

A research programme between algebraic topology and deep learning. When a network learns to predict a hidden process, three structures are involved. One is the structure of the world that produces the data, another is the structure that the task of prediction induces on histories, and the third is the one that forms inside the network, of which its predictions may use only a part. We ask how the three are related. For this we build small hidden worlds whose topology is known and whose optimal predictor can be computed, so that a trained network can be compared with an exact answer.

Take a walker that goes around a cylinder in the dark. At every step it emits a noisy symbol, and a network that never hears of any cylinder learns to predict the next one. After training there is often a circle in the network's internal states. It is natural to say that the network has discovered the cylinder. However, the best possible forecast also goes around in a circle as the walker does, so the circle in the internal states may only reflect the circle in the forecast. Moreover, the same forecasts can be obtained from states whose loops are all as short as we like, and other worlds have a shape that homology does not see. Each of the seven questions below concerns one part of the following diagram.

![From a hidden world through histories, beliefs and forecasts to the states of a trained network, with the seven questions on the arrows](research/figures/programme.svg)

We use the following words throughout. A *world* is a grid of cells, twelve columns by twelve rows in most of them, on which a walker moves, and the *sensor* is the noisy rule that turns its cell into a symbol. A *history* is the last 32 symbols. The *belief* is the exact probability of each cell given the history, computed by Bayes' rule, and the procedure that computes it is the *exact filter*. The *forecast* is the exact probability of each next symbol, obtained from the belief, and the *target* is what the network is trained to predict. The *state* is the list of 128 numbers at the end of the network after it has read the history. When the states form a *loop*, its *angle* is the position along it. A *seed* is one independent training run, and a *sample* is a fresh draw of histories. A result is *registered* if its rule of decision was written down and committed in the project before the deciding data were read.

## The seven questions

The first three questions ask what is preserved from the world to the forecast, and from the forecast to a representation. Not every feature of the world reaches the forecast, and a network that predicts exactly need not keep the shape of the forecast.

| | Question | Where it stands |
| --- | --- | --- |
| 1 | [How many times a forecast goes around when the world goes around once](research/01-circle-in-a-forecast.md) | A theorem gives the number of turns, once or twice, from the pattern of columns whose forecasts are close. Trained networks go around as many times as the forecast does. |
| 2 | [When a finite cloud provably has a loop](research/02-certificates-for-loops.md) | A map to the circle that winds along a closed chain of points without jumping certifies a loop, and the barcode gives a ceiling on what any map can certify. |
| 3 | [Which features of a world are invisible to homology but visible to prediction](research/03-beyond-homology.md) | Orientation, gluing by a Dehn twist, and holonomy, with exact answers for an ideal predictor. Trained networks have not reliably learned orientation or holonomy, and no network was trained on the twist. |

The next two ask how the structure forms in training, and how a predictor combines what it has observed. In one of the worlds a weighted sum over the past is almost enough, and in another the order of events is needed.

| | Question | Where it stands |
| --- | --- | --- |
| 4 | [Whether training makes the circle appear, and when](research/04-learning-the-circle.md) | It does, in three of three seeds, and the score of the loop rises very early. Between 47% and 89% of the contrast between cylinder and square is already present in the embedding of the last symbol. The registered hypothesis that the circle appears only after the network begins to use the history was rejected. |
| 5 | [Whether the circle depends on the past](research/05-memory-and-order.md) | In the original world the past matters too little to tell. In three worlds where the exact filter depends on it more, the angle of the loop also depends on observations older than the last four, in nine of nine networks. A fourth such world gave no outcome. |

The last two ask whether the predictions use the circle, and what it represents.

| | Question | Where it stands |
| --- | --- | --- |
| 6 | [Whether the prediction uses the circle](research/06-what-the-prediction-uses.md) | In three small networks on the original world, a shift of the history changes the prediction, and exchanging six coordinates tied to the circle carries 85% of this change. |
| 7 | [Whether the circle represents certainty as well as direction](research/07-belief-forecast-uncertainty.md) | A theorem counts the coordinates of the belief that each target determines. The evidence from networks is partial, and one registered result is void. |

[How the questions connect](research/README.md) brings the answers together and says where a link is missing.

## Selected results

The circle of the world can be twice a generator. Average the forecast over all histories that end in the same column, and the twelve columns give twelve points in cyclic order. When every point of this closed profile is close to its neighbours and also to the points almost opposite it, and these two bands are not too wide, the first homology of its Vietoris–Rips complex is $\mathbb Z$, and the circuit that the world runs through is twice a generator. Networks trained on a forecast that repeats twice per turn show this period in their full internal state. Networks trained on the same histories with a forecast that repeats once do not.

![Twelve points joined to their neighbours, to their exact opposites, and to the points almost opposite](research/figures/two_band.svg)

Exact prediction does not force a circle. For any finite set of histories whose forecasts give every symbol a positive probability, there is a representation in 37 dimensions that gives every forecast exactly and whose persistence bars in degree one are as short as we like. The presence of a circle in a trained network therefore does not follow from the accuracy of its predictions. The proof is in the note on [loop certificates](research/proofs/loop-certificates.md).

The order of events matters exactly when the holonomy is nontrivial. Consider a punctured torus with three sheets above it, where crossing one of two marked lines, the seams, may carry the walker from one sheet to another, and the sheet is shown only at one place. This is a flat $`S_3`$ local system. Counting how often each seam was crossed in each direction, since the sheet was last seen, is enough for optimal prediction if and only if the holonomy around the puncture is trivial. When it is nontrivial, no window of seven symbols contains any information about the order that bears on the next symbol, and a window of eight does. The theorems are in the note on [holonomy](research/proofs/holonomy.md).

![Crossing the two seams in different orders leads to different sheets](research/figures/order.svg)

The angle of the loop depends on old observations in three worlds. We measure this by a covariance that vanishes for every function of the last four observations. Nine networks in three worlds exceed the margin fixed in advance, and reach 87–96% of the covariance of the exact filter.

![Dependence of the loop on old observations in five worlds](research/figures/memory.svg)

A target determines only part of the belief. Of the 11 coordinates of a belief about the column, the forecast of the next symbol determines 5, the forecasts of all single future symbols determine 9, and the joint forecast of two consecutive symbols determines all 11. This is a [theorem](research/order-study/internal/JOINT_FORECAST_THEOREM.md) with a general form. It does not bound what can be read from a trained state, as [page 7](research/07-belief-forecast-uncertainty.md) shows.

About half of the registered questions about trained networks were answered in the negative or not at all. Each statement in the repository carries its standing, from *proved* to *void*, in the [register of claims](research/claims.md). The studies that failed, and the one result that was withdrawn, have [a page of their own](research/failed-and-void.md).

## Papers

*You Spin Me Round (Twice): The Topology of Prediction* treats questions 1 and 4 ([PDF](papers/topology-of-prediction/You-Spin-Me-Round-Twice.pdf), [source](papers/topology-of-prediction/source/)). *Learning the Circle, Representing Uncertainty* treats questions 4 to 7 ([PDF](research/order-study/paper/Topo-Pilot-Article-v4.1-EN.pdf), [data and replay](research/order-study/README.md)), and a [follow-up on joint targets](papers/circle-and-uncertainty-followup/Learning-the-Circle-Followup.pdf) continues question 7. The results on certificates, and those on orientation, gluing and holonomy, have not appeared in a paper. [Earlier versions](papers/README.md) are kept, with a note on what each contains that the final ones do not.

## Reading and using the repository

A reader with a background in topology may begin with [the circle in a forecast](research/01-circle-in-a-forecast.md), and continue to the notes on [certificates](research/proofs/loop-certificates.md), on [orientation and gluing](research/proofs/orientation-and-gluing.md) and on [holonomy](research/proofs/holonomy.md). Neural networks enter these only in the results of the experiments. A reader with a background in machine learning may begin with [learning the circle](research/04-learning-the-circle.md), and continue to [memory](research/05-memory-and-order.md) and [use](research/06-what-the-prediction-uses.md). To judge the evidence, read the [register of claims](research/claims.md) and then [reproduce](research/reproduce.md) the part that runs in a minute. What is left to do is in the [open questions](research/open-questions.md).

| Path | Contents |
| --- | --- |
| [`research/`](research/README.md) | the seven research pages and how they connect, [proofs](research/proofs/), [outcome records](research/records/README.md), figures, and the replay of the [order study](research/order-study/README.md) |
| [`papers/`](papers/README.md) | manuscripts, current and earlier |
| [`src/topo_pilot/`](src/topo_pilot/) | worlds, exact filter, networks and topology of the first experiment |
| [`tools/`](tools/) | the later studies, one directory for each, with protocols and code |
| [`reports/`](reports/), [`docs/`](docs/README.md) | reports of the first experiment, plans and protocols, and the [archive](docs/archive/README.md) of earlier versions |

A [map of the material](research/archive.md) says what each study directory and document is, and where its result is reported, and explains the short names used in the code. [Availability of materials](research/materials.md) lists the weights, data and logs of each study, and which of them are still missing here.

The code is under the [MIT licence](LICENSE), and the documentation under the terms in [LICENSE-docs](LICENSE-docs).
