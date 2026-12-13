# What we learned about the hidden world

*Response to the original questions following the reviews and additional analyses*

## Which topology is recovered?

The strongest positive result is local. The increase in the leading loop's persistence from initialization to the end of training was larger on the cylinder than on the square under smooth emissions. Its angle tracks the cyclic axis much more closely than the vertical axis. Even in groups with several concurrent cycles, we verified the association between the representative used to measure the loop and the circular coordinate.

These analyses validate one property at a particular radius. They do not recover the total number of holes, the boundaries of the environment, or its full metric structure. A substantial contrast is already present in the embedding of the final observation. Moving from a cylinder to a square also changes the meaning of proximity in the emission mechanism. It is therefore difficult to attribute the loop to a single factor.

## Does the network represent uncertainty?

There is evidence for accessible information about uncertainty. This is a stronger result than direction detection. Using the internal representations of the slow-walk networks, we can explain about 68% of the variance in posterior entropy over the 144 cells with a decoder evaluated outside the fitting sample. We could not predict it in the same way from the Bayesian angle alone. In the same decoder family, the filter's own next-step prediction explains about 95% at the same regularization level.

A single entropy value cannot reveal whether two distant regions are plausible or one region is broad. A successful decoder also does not prove that the network stores a table of 144 probabilities or uses one for prediction.

## Which geometry fits the representation?

One of the project's strongest findings is the degree of similarity between the two targets we hoped to distinguish. The rank correlation between distances among the ideal predictions and distances among the posterior distributions is 0.9948 in the slow walk. Representation distances correlate well with both. Under these conditions, fit to the posterior and fit to the predictions are largely the same evidence.

The project identified a periodic coordinate and found partial evidence for the representation of uncertainty. Whether the network learns a minimal sufficient predictive state remains open. These possibilities are not mutually exclusive. One layer may preserve rich information while another uses only part of it.

---

# Three independent reviews

*Edited summary of critical reviews by AI agents*

## Topology and geometry

The central criticism concerned the move from persistence in one class to a claim about the world's structure. In 19 of the 24 original experimental clouds, there were several loops at the tested radius, and three had two connected components. The paper should therefore state how the loop was selected, why the angle belongs to it, and what remains arbitrary. One control is especially informative. Given the symbol-center map, the output alone yields a more accurate angle than the internal loop.

The revision added controls on the same histories, the distance comparison, uncertainty decoding, and caveats about joint changes to transitions and emissions. An experiment that controls the two factors independently remains necessary.

## Statistical inference

The recommendation was major revision. The sign rule across eight groups is a research decision rule with no formal error rate. Resampling histories suits the ordering design, but three models selected from one environment do not support generalization across new training runs. A confidence interval crossing zero is also not an equivalence test.

The revision separates sources of uncertainty, planned tests from post hoc analyses, and the average network predictions from the shared reference predictor. Paired intervals were added for the comparisons. A claim about a general phenomenon requires repeating the experiment with training seeds and environments excluded from selection.

## Machine learning and mechanism

For a major machine learning conference, the reviewer leaned toward rejection of the first draft. The title implied a mechanistic bridge between the loop and order, which were not measured on the same sample. Reconstruction error and predictive value had different weights, and the accuracy gap relative to the shared predictor was absent from the abstract. The broad novelty claim also has precedents.

The revision measured the loop in the order-test models and compared predictions using matched weights and loss. Loadable weights and the calculation from weights to results were included. The intervention in the order test changes the output logits only. A second revision adds studies from the same project, fixed in advance, that exchanged and read the internal circle code. They used other models or measured other quantities than the order residual, so an internal mechanism for the order residual remains untested.

> The reviewers received the first draft separately. Two Sol agents and one Luna agent produced advisory critiques. This exercise involved no formal peer review.

---

# Does the learned angle turn once or twice?

## Why counting loops is insufficient

Imagine two devices. The first reports the direction of an arrow. The second reports the axis of a needle with no head or tail. During one full rotation of the arrow, the first device returns to the same answer once. The axis device returns to it twice. Both answer spaces are circular. The distinction is how many times the learned angle travels around the circle as locations are traversed in their natural order.

The goal is to hold fixed the world, the researcher's posterior distribution, and the histories given to the model. We will vary only which property of the distribution is needed for prediction. This differs from the original cylinder-and-square experiment and from the previous research proposal involving a cylinder and a Möbius strip.

## Constructing distributions that can actually be reached

We begin with a uniform location on a circle of 24 cells. A sensor gives a noisy cue to the location and two independent reliability symbols, each taking values 0.08, 0.16, or 0.22. After 16 random moves observed as symbols and a fixed separator, the transported cue center is j. With angles measured in multiples of 2π/24, the posterior is

<div dir="ltr" align="center">B(x | j,a,b) = [1 + 2a cos(x−j) + 2b cos(2x−2j)] / 24 .</div>

This is a positive distribution. The same expression, describing the likelihood of a given cue for an initial cell before the moves, is also normalized over cues. Thus all 216 distributions arise from a shared generative process. The first moment determines direction and strength. The second determines axis and strength.

<div dir="ltr" align="center">M₁ = a exp(ij) &nbsp;&nbsp;&nbsp;&nbsp; M₂ = b exp(2ij) .</div>

## Two prediction tasks

After the separator, a random sign u with value plus or minus one and a sensor location y are observed, after which the world is reset independently of the past. In the first arm k = 1 and in the second k = 2. The joint law of the two symbols is

<div dir="ltr" align="center">P<sub>k</sub>(u,y | x) = [1 + 0.9 u cos(y−kx)] / 48 .</div>

Each symbol alone is uniform. Information resides only in their association. Predicting both jointly requires the first moment in the first arm and the second in the second arm. The optimal expected loss is equal in both arms. Neither the next symbol alone nor the marginal prediction two steps ahead solves the task.

---

# What can be checked before training?

## Exact calculation results

We enumerated all 216 possible distributions and checked the prediction laws in both arms. Total variation distance is half the sum of absolute probability differences. The table reports distances between pairs that differ only in the specified property. The reference posterior has center j = 0 with both strengths at 0.22.

|Pairwise change|Distance between posteriors|Distance between first-arm predictions|Distance between second-arm predictions|
| --- | --- | --- | --- |
|Move to the antipodal location|0.27851|0.12533|0|
|Reduce a to 0.08|0.08862|0.03988|0|
|Reduce b to 0.08|0.08708|0|0.03988|

> The zeros follow from a mathematical identity, with numerical error below 10⁻¹⁵ in the calculation. Entropy changes in both pairs that vary reliability. Moving to the antipodal location preserves it. Networks have not yet been trained on this task.

The maximum gain over a uniform prediction is 0.005448 nats in each arm. This is a small signal, so we should first check whether the task can be learned from sampled symbols. There are 72 distinct prediction laws versus 36. Equal expected loss does not guarantee equal difficulty. Randomly pairing the 24 centers into 12 classes offers a control for compression without preserving cyclic adjacency. Optimization difficulty may still differ.

## What we will measure

First, we will train paired networks with the same initialization on the same histories. The prediction head will receive only the final representation at the separator and predict 48 possible pairs. We will add an arm that requires prediction under both sensor laws and an arm with no useful information. Calibration runs will be separated from confirmation seeds.

Second, we will extract a coordinate without physical labels and test on separate trajectories whether it completes one or two turns. We will include the closing step of each sweep and report sweeps without valid coordinates. We will try to decode the irrelevant moment while holding the prediction law exactly fixed, including in a transfer test across different encodings of reliability cues.

Finally, we will swap an internal component between prespecified pairs of histories, compare the intervention with a random change of the same rank and magnitude, and test whether the prediction moves toward the correct answer for the donor history. A selective effect only when that component is useful would support a computational role at the intervention site.

---

# How to interpret the outcomes

## Possible outcomes

|Observation|Permitted conclusion|What else must be ruled out|
| --- | --- | --- |
|One turn in both arms|Direction information is preserved even when the task requires only an axis|Simple copying of the input cue|
|Transition from one to two turns according to arm|The measured geometry is adapted to task symmetry|A second coordinate that preserves additional information|
|Decoding both moments in pairs with identical predictions|The representation is richer than the minimum needed for prediction in this family|Memorization of reliability symbols or trajectories|
|A controlled component change shifts prediction only in the arm that requires it|Support for component use at the tested site|General disruption, out-of-distribution intervention, and duplicated representations|
|The model fails to learn the weak signal|A feasibility failure in the design or training|No conclusion about the absence of a loop can be drawn in this case|

## A principled limit on the question of world recovery

One can construct a world that is a connected circle of 48 cells and a second world consisting of two separate circles of 24 cells. In both, we expose only the cell number modulo 24. We use the same moves, with sensors and emissions that depend only on the remainder. If the two walks begin at the same remainder, they produce the same remainder after every step. All observations can also be coupled so that they coincide trajectory by trajectory.

Thus even sequences of unlimited length cannot distinguish these worlds. This is an identifiability limit of the data-generating law. It does not concern the equivalence of the cylinder and square tested originally. The more productive questions are which distinctions in the world are identifiable from observations, which suffice for prediction, and which are actually preserved in the representation.

## Readiness for publication

The revision is suitable for circulation as a focused research draft on identifiability and the order test. A claim about an internal mechanism requires direct intervention. The second revision reports such interventions on the internal circle code with their registered limits. None of them concerns the order residual. To extend the new finding about entropy and additive approximation, these should be prespecified and tested in new environments and with new training seeds. No further expansion of the historical parameter sweep is needed.

> The technical plan and sources for the follow-up proposal are in NEXT_EXPERIMENT.md in the repository. The exact calculation is included in oracle_design.py. No training experiment is preregistered here.
