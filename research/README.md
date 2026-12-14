# How the questions connect

[Programme](../README.md) · [Register of claims](claims.md) · [Open questions](open-questions.md)

Of the three structures described on the [front page](../README.md), the first is the surface on which the walker moves, together with the way its parts are glued and labelled. The second is induced by the task, since two histories with the same forecast need not be told apart, and the forecasts of all histories form a space with a shape of its own. The third is the structure that training produces in the states of the network. The programme asks how each of them constrains the next, and which part of the third the predictions use.

In the worlds studied here the first two can be computed, so the question about a network can be put as a comparison with a known answer. Pages [1](01-circle-in-a-forecast.md), [2](02-certificates-for-loops.md) and [3](03-beyond-homology.md) concern what is preserved, pages [4](04-learning-the-circle.md) and [5](05-memory-and-order.md) how the structure forms and how observations are combined, and pages [6](06-what-the-prediction-uses.md) and [7](07-belief-forecast-uncertainty.md) what the structure means for the predictions.

## What is preserved from the world to the forecast and to a representation

The forecast is obtained from the world through the sensor and the target, and on the way a feature can be kept, lost or changed. The circle of the cylinder is an example of the last case. When the target repeats after half a turn, the profile of the forecast still has first homology $\mathbb Z$, and the circuit of the world becomes twice a generator. Orientation, the gluing of two tori and the holonomy of a local system are examples of features that homology does not see and that some forecasts do. Whether they are seen depends on how much is predicted, and from how long a history. The [symmetries](proofs/symmetry.md) that the walk and the sensor share pass to the forecast.

The step from the forecast to a representation is of another kind. By a theorem on page 1, a representation may predict exactly on any finite set of histories while all its loops are as short as we like, so accuracy alone does not guarantee that a network inherits the shape of the forecast. That trained networks do inherit it, with the same period in all three seeds, is an empirical fact which we cannot yet explain.

## How the structure forms, and how observations are composed

The contrast between cylinder and square appears with training in every seed, and much of it is present already in the embedding of the last symbol. The loop score rises before the network begins to use the history, which we had predicted would come first. What makes it more than a map of the symbols is that its angle also depends on observations older than the last four, in three worlds where the exact filter depends on them enough to measure.

What a predictor must combine varies with the world.

| World | What must be combined | Where |
| --- | --- | --- |
| slow walk on a cylinder | the content of old observations, and hardly their order. A weighted sum over time keeps 99.4% of the value of order | [page 5](05-memory-and-order.md) |
| two tori that differ by a Dehn twist | consecutive observations. A single symbol carries no information about the component, and multiplying the evidence of separate blocks loses part of it | [page 3](03-beyond-homology.md) |
| punctured torus with an $`S_3`$ local system | the sequence of crossings. Counts suffice exactly when the holonomy at the puncture is trivial, and otherwise a window must have eight symbols before it contains any information about the order that bears on the next symbol | [page 3](03-beyond-homology.md) |
| belief about the column of a cylinder | to determine the belief from forecasts, two future symbols jointly. All single future symbols determine 9 coordinates of the belief, and a consecutive pair determines 11 | [page 7](07-belief-forecast-uncertainty.md) |

In the first row composition is almost additive, and the networks obtain 82–84% of the value of order. In the third row no count of separate events suffices, and the trained networks showed only a weak response, while some control networks also responded. The two were measured on different networks and scales, and we do not know why the second case was harder.

## What the structure means for the computation

On the original cylinder the prediction uses the circle, since an exchange of six coordinates tied to it carries 85% of the response. What those coordinates stand for is harder to say. In an exploratory analysis of other networks, in three other worlds, the direction of the loop acts nearly as the direction of the belief does, while its radius acts partly as certainty, at about half the size. On the usual task the certainty of the belief and that of the forecast are too nearly proportional to be told apart. The theorem on page 7 says how much of the belief each target determines. The one experiment that compared a joint target with separate ones, on a law designed for the purpose, did not show the difference we had asked for.

## What is established and what is not

| | Proved, or computed on the exact filter | Observed in trained networks | Not supported |
| --- | --- | --- | --- |
| Preservation | the period of a forecast; symmetries of the filter; certificates and their ceiling; blindness of one-step forecasts to orientation at certain histories; the criterion for order | networks have the period of their forecast | a circle wider than the task requires; orientation and order learned reliably |
| Formation and composition | that a short memory scores zero, and what the exact filter scores | the circle appears with training in every seed; its angle depends on old observations in three worlds | that the circle waits for the use of history; that a warped world is learned later |
| Meaning | which coordinates of the belief each target determines | the prediction uses the circle; rotation acts as a change of direction | the radius as a separate representation of certainty; an effect of the joint target |

The first column concerns the worlds and their exact filters and does not depend on any network. The second concerns small transformers, with a few training runs in each study. The [register](claims.md) gives the standing of each statement, and [Failed and void results](failed-and-void.md) the account behind the last column.

The links that are missing are among the [open questions](open-questions.md). The most important one, in our view, is what selects a representation with the shape of the forecast when others predict equally well.

The proofs are in separate notes, on [loop certificates](proofs/loop-certificates.md), [orientation and gluing](proofs/orientation-and-gluing.md), [holonomy](proofs/holonomy.md), [finite memory](proofs/finite-memory.md) and [symmetries](proofs/symmetry.md). Two further pages describe how to [reproduce the results](reproduce.md) and the [availability of materials](materials.md), and the [map of the material](archive.md) explains the names used in the code.
