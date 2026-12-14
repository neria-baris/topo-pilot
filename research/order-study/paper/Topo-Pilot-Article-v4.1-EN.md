# Learning the Circle, Representing Uncertainty

*Geometry and causal use in predictive transformers*

## Abstract

A network trained to predict observations from a hidden walk on a cylinder could represent the walker's direction and the certainty of that direction as an exact Bayesian filter does. Or it could represent only what the next prediction needs. We ask which aspects of the Bayesian belief state are geometrically represented and which are functionally used. We first show what prediction targets identify of the belief along the periodic axis. The next observation fixes five of its eleven coordinates. Single future observations at all horizons fix nine. The joint forecast of the next two observations fixes all eleven, exactly and with poor conditioning. The five coordinates fixed by the next observation give the first circular moment with an absolute error of at most 0.005. Finding it in a representation is therefore not by itself evidence of a belief state. We then separate four hypotheses about one plane of the representation, a topological match, a geometric match to that moment, the availability of uncertainty and its functional use. These four do not form a ladder of implications.

For direction the evidence is consistent and comes mostly from plans fixed in advance. The links were tested in separate analyses, some of which reused the same trained models on different histories. Training produced a loop on the cylinder beyond the change on a square in three of three replicates. In three environments the loop's coordinate depended on observations older than the last four. Exchanging a six-dimensional code tied to the loop carried 0.85 of the prediction's response to a shifted history (0.84 to 0.94 across the registered variants of the code). In an exploratory analysis of nine models from three further environments, rotating the loop moved the prediction in the direction of the filter's response to a rotated moment (direction agreement 0.92 to 0.95). The response was 1.1 to 1.3 times the filter's.

Uncertainty is handled differently. In a post hoc analysis the entropy of the posterior can be decoded from the state (R² 0.66 to 0.68). In the exploratory intervention analysis, scaling the loop's radius moved the prediction in the direction of the filter's response to a changed certainty (agreement 0.73 to 0.87). The response was about half the filter's. A plain change of temperature agrees with that reference equally well. The radial response differs from a temperature change, however, and the part of it that a temperature cannot produce still agrees with the filter (0.68 to 0.86). The radius thus acts as a gain on the circular part of the prediction. Both results recurred on fresh histories for the same trained models, within 0.006. The natural variation of the radius is largely shared with the norm of the state. The plan permits no registered conclusion on the remainder, and the response is uncalibrated history by history. The one registered statistic for the radial response was computed with mismatched symbol orders. We report the defect and the corrected values, whose point estimates meet the registered thresholds in five of six models.

A study of observation order found a small nonadditive component that agrees with the filter. In that task an additive use of order retains 99.44% of its value. On the histories examined, distances between posteriors and distances between forecasts have a rank correlation of 0.995, so comparing distances did not separate a belief from a prediction.

## Appendices and package

Appendix A documents the order study, B the loop measurement, C the final study and its defect, D the exploratory intervention analysis, and E the mathematics. The replication package is the folder research/order-study of the project repository.

> Keywords   hidden Markov model · belief state · circular statistics · activation patching · persistent homology · identifiability

---

# Background and question

## Maps, beliefs and predictions

Studies of visual prediction have shown how a sequence of observations can give rise to a spatial map of the environment [1,2]. Dedieu et al. constructed maps for planning from transformer representations in partially observed environments [3]. Park et al. described how a graph given in context emerges in language-model representations [4]. Wurgaft et al. studied walks on a square grid and a cylinder, fitted a surface to the representations and showed that interventions along it changed the output in a manner consistent with the spatial structure [5]. Brenner et al. analysed an exactly solvable grid-walker task and showed that the learned spatial map is causally used [6]. Other work examined walks on a circle with the current state observable [28], a ring-shaped latent variable planted in text [7], and the topology of modular-addition representations [16].

When the state is hidden, the natural reference is the Bayesian filter. Shai et al. found structure in transformer representations that is linearly related to the posterior over the states of a hidden source [8]. Piotrowski et al. showed that constrained belief updates in the first attention layer, refined by later layers, explain part of this geometry [9]. Karydas et al. separated the information available in a window, the network's response, the decodable information and predictive performance [10]. Other studies intervened in subspaces from which posteriors could be decoded [11]. Others showed that models can carry structure learned in context without using it [26], or showed that the use depends on how the task is posed [27]. A model that predicts well need not hold a coherent model of its world [29]. Circular features have been verified by intervention in language models [34]. Interchange interventions test whether a network implements a variable [32], and patching a subspace can mislead when it activates directions that the natural computation leaves dormant [31].

## The question

A posterior over a circular variable has a direction and a degree of certainty. A network that predicts well could represent both in the way the filter's first circular moment does. It could represent the direction faithfully and the uncertainty in some other form. It could also represent only what the next prediction needs. We therefore ask which aspects of the Bayesian belief state are geometrically represented, and which are functionally used, by a transformer trained only to predict the next observation of a hidden walk on a cylinder.

Our working hypothesis is that the network learns the cyclic symmetry of its world faithfully. Its representation of uncertainty may be distributed or may differ from the filter's natural parameterisation. We separate four hypotheses about one two-dimensional plane of the representation. The hypotheses are not logically nested, and for each we report the strongest evidence we have and its status. Most confirmatory evidence comes from studies whose plans were fixed before their test histories were drawn. One analysis in this article is exploratory and is marked as such where it is introduced and in every table.

## Contributions

The article makes three contributions. The first is a result on identification. It states which coordinates of the Bayesian belief along the periodic axis can be recovered from the next observation, from single future observations, and from the joint forecast of two observations. The second concerns geometry and functional use. Registered evidence shows that a loop emerges, that its coordinate depends on the history beyond the last four observations, and that the prediction uses a linear code tied to it. The third is the difference between direction and uncertainty. An exploratory comparison rotates and scales the loop in the same models, at the same site and on the same histories, against Bayesian references of one family. The response to rotation is strong, and the response to scaling is partial. We also report a defect in one registered statistic and what survives it. A study of observation order is summarised in one section and documented in Appendix A.

---

# Circular moments of a belief and of its prediction

## Belief and moments

The hidden position along the periodic axis is a cell X in {0, …, 11} with angle θ<sub>x</sub> = 2πx/12. After a history h<sub>t</sub> the exact filter holds a posterior b<sub>t</sub> over the 144 cells. Its marginal along the periodic axis is β<sub>t</sub>(x) = P(X<sub>t</sub> = x | h<sub>t</sub>), and its circular moments are

<div dir="ltr" align="center">M<sub>k</sub>(b<sub>t</sub>) = ∑<sub>x</sub> β<sub>t</sub>(x) e<sup>ikθ<sub>x</sub></sup> &nbsp;&nbsp;&nbsp;&nbsp; M<sub>1</sub> = r<sub>B</sub> e<sup>iφ<sub>B</sub></sup> .</div>

The moments M₁ to M₆ are the discrete Fourier transform of β and determine it. The angle φ<sub>B</sub> is the filter's direction. The length r<sub>B</sub>, the mean resultant length of directional statistics [33], is its certainty about direction. It equals one only for a point mass and is zero for the uniform distribution.

## What the first moment leaves open

M₁ fixes two of the eleven real degrees of freedom of β. Among all distributions with a given first moment, the entropy is largest for the exponential tilt β(x) ∝ exp(η·u(θ<sub>x</sub>)) with u = (cos, sin), the discrete analogue of the von Mises distribution. This largest value falls as r<sub>B</sub> grows in a fixed direction [30,33]. The bound from below is weak: the largest cell has mass at most (1 + r<sub>B</sub>)/2, so the entropy is at least that of a coin with this bias, which two opposite cells attain. At M₁ = 0.5 the entropy can be anything between 0.56 and 2.22 nats (Appendix E gives two examples).

A representation that carried M₁ exactly would therefore confine the entropy of the direction to a wide interval without determining it. Certainty about direction and entropy are different functionals, and each needs its own test.

## What prediction targets determine

The forecast q = bTE is linear in the belief. Along the periodic axis the six symbol columns lie two cells apart, so the forecast has six column probabilities where β has twelve cells. A shift by two cells permutes the columns. Hence the Fourier coefficient Z<sub>j</sub> of the column forecast, taken at the angles of the columns, mixes exactly the moments j and j + 6. For the first harmonic,

<div dir="ltr" align="center">Z₁ = α₁M₁ + iα₇M₇ &nbsp;&nbsp;&nbsp;&nbsp; with real α₁ and α₇ .</div>

The ratio α₇/α₁ bounds the absolute error of Z₁/α₁ as an estimate of the complex moment M₁. It is 0.0016 in the original environment and at most 0.005 in all five (Appendix E). The bound is absolute, so it leaves the angle loose near M₁ = 0. This is a special case of representing state by predictions [12]. To this accuracy the complex moment, and with it the certainty r<sub>B</sub>, is a function of the exact forecast. A network that predicts well must make M₁ available at its output, up to this bound and its own prediction error. Finding M₁ in a representation is therefore not by itself evidence of a belief state.

The targets differ in what else they fix. β has eleven free coordinates. The next observation fixes five of them. Single future observations, at all horizons together, fix nine: they never show M₆ or one combination of the third moment. The joint forecast of the next two observations fixes all eleven, as Appendix E.3 proves for the five environments. The whole belief along the axis is thus a function of how two observations are predicted together, although no collection of single-time forecasts determines it. The identification is exact and badly conditioned, since the hidden coordinates enter the joint forecast with weights of 10⁻³ to 10⁻⁵. It covers only the marginal along the periodic axis; the 144-cell belief is outside it.

## Four hypotheses about one plane

Let a<sub>t</sub> be the representation at the last position. Let a fixed plane P with centre μ give the coordinates z<sub>t</sub> = P(a<sub>t</sub> − μ) = r<sub>N</sub> e<sup>iφ<sub>N</sub></sup>. **Topological match.** φ<sub>N</sub> is a circular coordinate of the hidden axis: up to noise it is a continuous function of θ<sub>X</sub> that winds once around the circle. **Geometric match to the first Bayesian moment.** A fixed linear map Ω gives Ωz<sub>t</sub> ≈ M₁(b<sub>t</sub>). When Ω is a rotation with one scale, the angle follows φ<sub>B</sub> rigidly and the radius is proportional to r<sub>B</sub>. **Availability of uncertainty.** Some function of a<sub>t</sub> predicts an uncertainty functional of b<sub>t</sub>, the certainty r<sub>B</sub> or the entropy, beyond what the direction and simple statistics of the history predict. **Functional use.** Changing a coordinate changes the prediction as the matching change of the belief changes the filter's forecast. We state it separately for the angle and for the radius.

---

# How the four hypotheses relate

![hypotheses](hypotheses.svg)

> Figure 1. The four hypotheses and the strongest evidence for each, for the direction and for the uncertainty of the belief. Filled marks are outcomes of plans fixed in advance. Open marks are descriptive or exploratory results. Grey marks are statistics reported without a conclusion. Numbers are ranges across models; sources are given in the sections that follow.

## The hypotheses are not nested

Although the four read like a ladder, the cases below show that no rung follows automatically from the one before. (a) A geometric match gives a loop only on histories whose r<sub>B</sub> stays away from zero and whose directions cover the circle. If Ωz = M₁, the cloud of z contains the origin whenever a belief can be uniform. The two targets also differ, the true position for the first hypothesis and the filter's direction for the second. (b) A topological match does not imply a geometric one: z = e<sup>iφ<sub>B</sub></sup> has a perfect coordinate and a constant radius. (c) A geometric match makes the certainty r<sub>B</sub> readable from the plane and, by the bounds above, leaves the entropy open. Availability does not imply a geometric match: the state (cos φ<sub>B</sub>, sin φ<sub>B</sub>, r<sub>B</sub>) carries the certainty outside a plane of constant radius. Likewise, a state that stores the tilt parameter η instead of the moment is a nonlinear function of M₁. (d) Availability and causal effect are independent. A coordinate that copies r<sub>B</sub> and is ignored by the readout is decodable and unused. A gain c that is constant across histories in p = softmax(c·ℓ(φ)) carries nothing, yet scaling it sharpens the forecast as a more certain belief would.

(e) Functional use implies a geometric match under four conditions (Appendix E). First, the prediction is accurate on natural histories. Second, the forecast depends on the state only through z for the harmonic concerned. Third, that harmonic of the forecast is an invertible function of M₁ alone. Fourth, the response matches the filter's through one fixed invertible Ω over a connected range of states. In this task the third condition holds only approximately, because of the alias term, and we claim no approximate version of the implication. If the plane mediates only part of the response, its radius can be a causally potent gain while the certainty is carried elsewhere. The data below are read against this possibility.

---

# Experimental system and evidence

## Walks on a cylinder and a square

The hidden state is a cell in a 12 × 12 grid. The cylinder is periodic along the horizontal axis, and the square has closed boundaries along both axes. At each step the walker stays in place with probability s and otherwise chooses one of four directions uniformly. An attempted move across a closed boundary leaves the walker in place. Each of the 36 symbols has a fixed centre, and its weight falls with the distance of the hidden cell from that centre.

<div dir="ltr" align="center">c<sub>ab</sub> = (½ + 2a, ½ + 2b) &nbsp;&nbsp;&nbsp; E(u, ab) ∝ exp[−dist(u, c<sub>ab</sub>)² / (2σ²)]</div>

<div dir="ltr" align="center">b<sub>i</sub> ∝ (b<sub>i−1</sub> T) ⊙ E(:, w<sub>i</sub>) &nbsp;&nbsp;&nbsp; q<sub>32</sub> = b<sub>32</sub> T E .</div>

The original environment has σ = 1.25 and s = 0.2. Other environments widen the emission (σ up to 2.5) or slow the walk (s up to 5/6). Symbol labels were permuted separately for every model before training, so each network sees its own naming of the 36 symbols. Only the investigator has the generative law, the location and the map of symbol centres. The network is a causal transformer with four layers, four heads per layer, width 128 and feed-forward width 512, trained for 5,000 steps on 131,072 sequences of 33 observations. The representation is read at position 32 after the last block and before the final normalisation, unless stated otherwise.

## Sets of evidence

|Status|Design|Quantity of interest|
| --- | --- | --- |
|Original design|Cylinder and square, 3 replicates, 8 groups of 512|Change in loop persistence with training|
|Retrospective analyses|4 environments, 3 models each, 3,072 sequences per environment; slow-walk models on 2,048 sequences|Value of past observations; entropy decoding; competing geometries|
|Plan fixed in advance: order study|Slow walk, 3 existing models, 2,048 new sequences|Value of observation order and recovery of a nonadditive residual|
|Plans fixed in advance: history studies and exchange study|Original models and 12 new models in four environments, 3,072 or 4,096 new sequences per model|Use of the circular code by the prediction; dependence of the coordinate on older observations|
|Plan fixed in advance: final study|Three environments, 9 existing models, 8,192 new sequences per environment|Radius of the loop: response of the prediction and certainty carried|
|Exploratory intervention analysis|The 9 models, the site and the 8,192 histories of the final study|Response to rotating and to scaling the loop, against Bayesian references of one family|

> Each plan fixed its code, thresholds and decision rule before its test histories were drawn, kept a validation sample sealed until its outcome was recorded, and ran once. The plans were registered locally with hashes and have no external timestamp. The exploratory intervention analysis was written after the outcomes of the final study were read. Its protocol was fixed before its first run and amended twice, as described in Appendix D.

---

# A loop emerges and follows the periodic axis

## The planned comparison

For each cloud of 512 representations we built a Vietoris–Rips filtration from Euclidean distances. The loop score L is the length of the longest finite interval in one-dimensional persistent homology over the two-element field, divided by the 95th percentile of positive distances. For each group we computed the difference between the change with training on the cylinder and the change on the square.

<div dir="ltr" align="center">D = (L<sub>cyl, final</sub> − L<sub>cyl, init</sub>) − (L<sub>sq, final</sub> − L<sub>sq, init</sub>) .</div>

|Training seed|Median D|Variability threshold|Positive groups|Median angular agreement|
| --- | --- | --- | --- | --- |
|1729|0.158|0.097|8 of 8|0.891|
|2718|0.176|0.084|8 of 8|0.892|
|3141|0.173|0.084|8 of 8|0.884|

> Each replicate required at least seven groups with positive D and a median above the threshold, the largest 95th percentile of absolute differences between pairs of groups over the four combinations of environment and training stage. Agreement between the extracted angle and the true horizontal position is measured up to rotation and reflection.

All three replicates met the rule. The angle comes from the leading cocycle by the method of circular coordinates [14]; Appendix B gives the construction and its checks. The agreement of 0.88 to 0.89 with the true position compares with 0.097 for the vertical axis. This is the evidence for the topological match in the original environment. The rule is descriptive and its error rate is not calibrated.

## What the comparison does not show

A finite cloud's hole count does not estimate the environment's hole count: the edge graphs of the cylinder and the square alone have 133 and 121 independent cycles. Switching between the two environments changes the transition matrix and the emission distances together, so their contributions remain confounded. The output distribution separates the two environments as well (median D 0.30 to 0.32), as the theory above requires. A loop also appears in directions that leave the logits unchanged (median D 0.12 to 0.16), which no next-step prediction requires. When emissions were reassigned to cells while keeping the cloud of emission distributions, the rule failed. The exact posteriors then also failed to separate the environments, so this control is one-sided. The whole internal space was not shown to be a cylinder.

## The same loop in the slow walk

On the 2,048 histories of the order study, in four groups of 512, the three slow-walk models gave loop scores of 0.40 to 0.42. Here the reference is the direction of the filter's moment and no square arm exists, so these numbers are descriptive.

|Model|Persistence L|Internal angle vs. filter direction|Output angle vs. filter direction|Correlation with posterior distances|Correlation with forecast distances|
| --- | --- | --- | --- | --- | --- |
|620611|0.412|0.974|0.9992|0.969|0.963|
|620612|0.404|0.974|0.9991|0.970|0.965|
|620613|0.419|0.976|0.9991|0.967|0.961|

> Medians over four groups. The direction of the last symbol alone scored 0.839. Correlations are Spearman correlations between representation distances and Hellinger distances.

---

# The plane of the loop and the first Bayesian moment

## Angle

A geometric match asks for more than a loop: a plane whose coordinates are the filter's first moment. For the angle the evidence is consistent across the project. The internal angle agrees with the true position at 0.88 to 0.89 in the original environment and with the filter's direction at 0.974 to 0.976 in the slow walk. The studies below read the same coordinate on fresh histories in five environments. In the calibration data of the exploratory intervention analysis, the fitted linear map from the plane to M₁ has two singular values that differ by 4% to 15% in the six models of the wider and noisier environments. It is therefore close to a rotation with a single scale.

## Radius

For the radius the evidence comes from the final study, whose plan permitted no registered conclusion from these statistics, because a sealed validation sample showed that 8,192 histories would not give them the registered precision. One fixed linear map from the plane reproduced the filter's first moment with an error of 3% to 9% of its variance in all nine models. The radius explains 0.29 to 0.35 of the variance of the filter's certainty beyond the phase in the wider environment and 0.47 to 0.55 in the noisier one. In the slow walk it explains 0.03 to 0.04.

|Environment|Models|Certainty variance added by the radius beyond the phase|Added beyond all registered alternatives|Share of the radius predicted by activation norms|
| --- | --- | --- | --- | --- |
|Wider|620301–620303|0.29 to 0.35|0.06 to 0.10|0.92 to 0.94|
|Slow walk|620611–620613|0.03 to 0.04|0.00 to 0.01|0.93 to 0.97|
|Noisier|620621–620623|0.47 to 0.55|0.04 to 0.08|0.90 to 0.93|

> Ranges of point estimates across the three models; the plan licenses no conclusion from them. The registered alternatives are the phase, the identity of the last symbol, symbol frequencies and recencies, four norms of the activation, and the time since the observed symbols last crossed the seam of the periodic axis. All predictors were fitted on separate calibration histories. In five of the six models from the wider and noisier environments the simultaneous lower bound of the fourth column is above the margin of 0.01; in the sixth it is 0.0099.

Most of this association is shared with the overall size of the activation: the radius is 90% to 97% predictable from four norms of the activation. A small part remains beyond the norms and every other registered alternative. It is 0.04 to 0.10 in the six models of the wider and noisier environments and none in the slow walk. A variant of the statistic that controls only for the norm outside the plane gives 0.18 to 0.20 in the slow walk, where the registered statistic is about zero. In a simulation where only the overall size of the activation carried the target, that variant still reported a finding. These numbers therefore leave both readings open: a radius that carries certainty in its own right, and a radius that is only a by-product of activation size.

## Reading

For the angle, the geometric match is supported descriptively, and one linear map reproduces 91% to 97% of the variance of the whole moment. What stays open is narrower: whether the radius carries certainty in its own right or mostly through the norm of the activation. The theory says why observation alone is weak here. The exact forecast gives M₁ to an absolute accuracy of 0.005, so a matching plane is expected of any good predictor. The radius of a plane inside a normalised state is tied to that state's norm.

---

# The coordinate depends on the history

## The same question in five environments

A circular coordinate could be a function of the last few symbols, which already locate the walker roughly. Three registered studies, covering five environments between them, asked whether the coordinate is a function of the last four observations alone. They measured it at position 32 after the last block. On new histories, each study estimated the covariance between the coordinate and the part of the exact filter's direction that the last four observations leave unexplained. The rule required a one-sided lower bound above a margin of 0.01 in every model of an environment.

|Environment (emission width, stay probability)|Models|Registered outcome|Share of the exact filter's value|
| --- | --- | --- | --- |
|Original (1.25, 0.20)|1729, 2718, 3141|Below the margin in 3 of 3|0.83 to 0.95|
|Wider (1.75, 0.20)|620301–620303|Above the margin in 3 of 3|0.89 to 0.93|
|Slow walk (1.25, 0.83)|620611–620613|Above the margin in 3 of 3|mean 0.95|
|Noisier (2.00, 0.20)|620621–620623|Above the margin in 3 of 3|mean 0.91|
|Noisiest (2.50, 0.50)|620631–620633|No outcome|Coordinate unavailable for one model|

> Each model was tested on 3,072 new histories. The models in the last four rows were newly trained for these studies. In the original environment the exact filter's own value is 0.00854, below the margin, so the outcome there reflects the small size of the quantity. In the noisiest environment all three models learned the task, but the registered construction gave no valid coordinate for one of them. Neither case shows that the information is absent.

In three environments the coordinate carries information from before the last four observations, aligned with what the exact filter retains. In the slow-walk and noisier environments, registered one-sided bounds show that each model captured at least half of the filter's value. In these environments the coordinate therefore behaves as a filtered quantity. A recoding of recent symbols would ignore the older observations. These studies read the coordinate and did not intervene on it. The plan licensed no claim across environments.

## Why one memory score is not enough

A retrospective analysis shows that memory scores and accuracy can disagree. In the original environment, averaging the directions of the last eight symbols regardless of order gave a larger covariance with the unexplained part of the filter's direction (0.0273) than the full Bayesian direction itself (0.00854), while its angular accuracy was lower (expected cosine 0.860 against 0.919). The reversal occurred in all four environments examined. A ratio of memory scores therefore does not estimate a ratio of accuracies, which is why the registered rule compares each model with the filter's own value. Appendix B reports the comparison of each network with a filter limited to eight observations.

---

# The prediction uses the circular code

## Exchanging the code between two histories

The exchange study used the three models of the original environment. For each history it built a second history in which observations 1 to 31 are shifted by two cells along the periodic axis. The last observation is kept. The circular code is a six-dimensional linear code fitted to harmonics 1 to 3 of the circular coordinate in the output of the final normalisation at position 32. Nuisance directions are excluded. The study set these six coordinates to their values under the second history and held every other coordinate fixed, an interchange intervention [32].

|Model|Share carried by the registered code|Lower bound of the code's response minus half the whole response (nats)|First harmonic only|Two harmonics|Three harmonics, Euclidean complement|Visible part and null-space part|
| --- | --- | --- | --- | --- | --- | --- |
|1729|0.851|0.354|0.938|0.844|0.907|1.036 and −0.185|
|2718|0.854|0.363|0.941|0.850|0.923|1.048 and −0.195|
|3141|0.856|0.363|0.943|0.842|0.927|0.958 and −0.102|

> The response is the change in the prediction between the two histories, measured along the change in the exact filter's prediction. The share is the mean response after exchanging only the code, divided by the mean response after exchanging the whole state. The rule required a one-sided lower bound above one half in at least two models, on 4,096 new histories per model. A random six-dimensional subspace has an expected share of 6/127; sampled random subspaces gave 0.03 to 0.12. Columns four to six are registered variants of the code, reported without a decision rule; the registered code takes its complement in a covariance-weighted metric. The last column is the registered decomposition of the share.

All three models met the rule, and a placebo that shifts the history along the non-periodic axis passed. The registered outcome is that the code is used: more than half of the response to a shifted history passes through six coordinates tied to the loop. The models' whole response was 0.95 to 0.96 of the exact filter's. A code fitted to the filter's own direction gave 0.87 to 0.88, and a secondary exchange one block earlier gave 0.84 to 0.85 of the effect of exchanging the whole state there.

## Why one harmonic carries more than three

The share is a signed ratio of two linear functionals of a projected displacement, ψ = E[κ·MPΔy]/E[κ·MΔy]. Here M is the readout, P the projector of the code, Δy the difference between the states of the two histories, and κ the change of the filter's forecast. Unlike a fraction of variance, it is linear in the projector P and depends on the kernel of P as well as on its range. Enlarging the code adds a term that can have either sign, so the share need not grow with the number of harmonics. Here the first-harmonic code explains less of the displacement (partial R² 0.48 to 0.50 against 0.67) and carries more of the response. Changing only the metric that defines the complement of the same six-dimensional code moves the share from 0.85 to 0.91–0.93. The registered decomposition locates the loss: the part of the exchanged displacement that the readout can see carries 0.96 to 1.05 of the response. The part that the readout cannot see, which the oblique projector converts into visible code coordinates, contributes −0.10 to −0.19. This is the patching artefact described by Makelov et al. [31]. The robust statement is that the share lies between 0.84 and 0.94 for every registered projector; the number 0.85 depends on the projector chosen.

## Rotating the code

An arm of the same study, reported without a decision rule, rotated the code by one cell and by two cells. The response along the filter's change was 1.33 to 1.35 and 1.18 to 1.20 times the filter's own. The code therefore carries more than the response to a natural change of history. Moving it along the loop moves the prediction along the corresponding Bayesian change, with some overshoot. The outcome concerns one linear code at one position in the original environment; it leaves open other encodings, whether the code is necessary, and other positions.

---

# Rotating and scaling the loop in the same models

## An exploratory comparison under one rule

The exchange study tested the code in the original environment, and the final study scaled the radius in other models. Neither compared the two coordinates of the plane under one rule. The exploratory intervention analysis does so in the nine models, at the site and on the 8,192 test histories per environment of the final study. It was written after the outcomes of the final study were read, and its protocol was fixed before its first run. The plane is the final study's, the first-harmonic loadings of the residual stream at position 32 after the last block, fitted on 8,192 calibration histories. Two interventions of the same size d = 0.1 act on the plane coordinates and leave the rest of the state unchanged.

<div dir="ltr" align="center">T<sub>r</sub>(z) = (1 ± d) r<sub>N</sub> e<sup>iφ<sub>N</sub></sup> &nbsp;&nbsp;&nbsp; T<sub>φ</sub>(z) = r<sub>N</sub> e<sup>i(φ<sub>N</sub> ± δ)</sup> &nbsp;&nbsp;&nbsp; 2 sin(δ/2) = d .</div>

The Bayesian references of the two arms belong to one family. Each is the posterior b′ with the smallest divergence KL(b′‖b) from the filter's posterior b whose first circular moment equals a target, (1 ± d)M₁ for the radius and e<sup>±iδ</sup>M₁ for the angle. The marginal along the other axis is kept [30]. The radius reference is the one registered in the final study. The orientation that relates a rotation of the plane to a rotation of the moment was fixed on calibration histories. With Δp = p⁺ − p⁻ for the network and Δq = q⁺ − q⁻ for the reference, summed over histories i,

<div dir="ltr" align="center">A = ∑⟨Δp<sub>i</sub>, Δq<sub>i</sub>⟩ / ∑‖Δq<sub>i</sub>‖² &nbsp;&nbsp;&nbsp;&nbsp; G = √(∑‖Δp<sub>i</sub>‖² / ∑‖Δq<sub>i</sub>‖²)</div>

<div dir="ltr" align="center">C = ∑⟨Δp<sub>i</sub>, Δq<sub>i</sub>⟩ / √(∑‖Δp<sub>i</sub>‖² ∑‖Δq<sub>i</sub>‖²) .</div>

A is the response registered in the final study and equals C·G. C is the cosine between the responses of all histories stacked together and measures direction alone. G is the ratio of their lengths and measures size alone. The histories are those eligible in the final study. This condition is fixed by the filter alone: 78.4% of histories in the wider environment and 99.0% in the noisier one. No slow-walk history is eligible, so for those models we report the angle arm on every history that has a reference, 8,191 of 8,192.

![bridge](bridge.svg)

> Figure 2. Exploratory, size d = 0.1. Direction agreement C with the Bayesian reference for a rotation (green) and a scaling (brown) of the loop plane, and the range of C over the 32 random planes registered in the final study, moved by the same Euclidean distance, in both arms (grey). On the right, the response A for the angle and the radius. Slow-walk rows use all histories and have no radius arm. Appendix D gives the values with their intervals.

---

# The prediction follows a rotation and a scaling of the loop

## Result

In the six models with eligible histories (Figure 2), rotating the loop moved the prediction in the direction of the filter's response to a rotated moment, C = 0.92 to 0.95, and overshot it. The response was A = 1.20 to 1.27 times the filter's. Scaling the radius moved the prediction in the direction of the filter's response to a changed certainty, C = 0.73 to 0.87. The response was A = 0.47 to 0.56, about half the filter's. Appendix D gives the size ratio G for both arms. No random plane came near either value: the largest |C| among the rotation controls was 0.23. Every scaling control was negative or near zero (C from −0.41 to −0.01). In the slow-walk models the rotation gave C = 0.94 to 0.95 and A = 1.11 to 1.12, against at most 0.52 for a random plane. The protocol's reading rule, fixed before the first run, allows the rotation response to be called Bayes-like in direction when C exceeds 0.5 in every model with eligible histories and exceeds every random plane. The rotation meets it in all six models, and the scaling, for which the protocol set no rule, meets the same criterion.

## Checks

The patched states had the same tail fraction as natural states. Halving the size changed C by at most 0.003, and doubling it left the rotation unchanged. The radius reference could then be computed for few histories. With the normalisation scale frozen at its natural value the radius arm gave C = 0.86 to 0.95 and A = 0.70 to 0.81, and the rotation was unchanged, so the normalisation removes about a third of the radial response. On 8,192 fresh histories per environment, for the same trained models, every A and C was within 0.006 of the value reported here. Appendix D gives the values.

## A defect in the registered statistic

The final study registered the response A of the radius arm and required a simultaneous lower bound above 0.10. Its code compared the network's prediction, indexed by each model's own naming of the symbols, with the filter's prediction, indexed by the canonical naming. The two orders differ for every model. The KL divergence from the filter's forecast to the network's natural prediction is 1.4 to 5.9 nats in the order that was used and 0.0035 to 0.0046 nats in the matching order. The registered responses, between −0.009 and 0.038, therefore do not measure agreement with the filter. We found the defect when the first model of the exploratory analysis showed a rotation response of full size with no agreement in direction.

The registered record is not changed. Its outcome, that the required response was not shown, stands as a record of what that code computed. It is void as a statement about the networks. The entropy ordering, the retention of the most likely symbol, the eligibility of histories and every representation statistic of the final study do not depend on the order of symbols and are unaffected. The exploratory analysis reproduces the six registered responses to 10⁻⁹ in the registered order and reports the corrected values beside them (Appendix C). With the corrected values, the point estimates and their per-model intervals meet the four registered thresholds in five of the six models. This is not a registered outcome.

---

# Why a radial change sharpens the prediction

## Sharpening follows from the plane's own logits

In the registered data, scaling the radius up lowered the entropy of the prediction in more than 99.9% of eligible histories in every model. For logits ℓ and a small change dℓ the entropy changes by dH = −Cov<sub>p</sub>(ℓ, dℓ). Scaling the plane component by 1 + ε changes the logits by ε(v − ρℓ<sub>c</sub>), where v is the logit contribution of that component, ℓ<sub>c</sub> the contribution of the whole state before the readout's offset, and ρ the relative change of the normalisation scale per unit of ε. Hence

<div dir="ltr" align="center">dH/dε = −Var<sub>p</sub>(v) − Cov<sub>p</sub>(ℓ − v, v) + ρ Cov<sub>p</sub>(ℓ, ℓ<sub>c</sub>) .</div>

Averaged over eligible histories, the first term, from the variance of the plane's own logits, was −0.57 to −0.41, the second +0.05 to +0.12 and the third, from the normalisation, +0.21 to +0.26. Their sum was −0.19 to −0.14. The first-order sign matched the realised sign in all eligible histories, and the realised change was 0.997 to 0.999 of the first-order value. A radial increase therefore sharpens the prediction whenever the plane's own contribution to the logits varies across symbols by more than the rest of the state and the normalisation oppose it. This requires no agreement with the filter, which is why the entropy ordering could hold in every history under the defective comparison. The effect still depends on the plane chosen. Scaling the state's component in a random plane by the same distance gave the registered entropy ordering in 36 to 47% of histories. The change of prediction opposed the filter's, because a longer state is divided by a larger normalisation scale.

## More than a temperature

A change of temperature, multiplying all logits by 1 ± d, agrees in direction with the filter's radial reference as well as the radius arm does (0.82 to 0.83 against 0.73 to 0.87). The reason is that the reference is itself largely a sharpening of the forecast. Agreement in direction alone would therefore fail to distinguish the radius from any sharpening. The radius arm nevertheless differs from a temperature change: the cosine between the two changes of prediction is 0.47 to 0.57. Removing the network's temperature response from both the radius response and the reference leaves a partial agreement of 0.68 to 0.86 (Appendix D gives the formula). The part of the radial response that a temperature cannot produce agrees with the filter as well.

## What the radius does not do

The response A is about half the filter's, and the size ratio G is 0.57 to 0.72. The mean change of the prediction's entropy is 25 to 29% of the filter's. Across histories, the size of the network's entropy change does not track the size of the filter's (correlation −0.04 to 0.02): the filter sharpens more where a change of certainty matters more, and the network does not. Together with the previous sections this is the pattern that the theory allows under partial mediation. The radius of the loop is functionally a gain on the circular part of the prediction, with the sign and the direction of the filter's certainty and about half its response. Its natural variation is largely shared with the norm of the state.

---

# Is uncertainty represented?

## Entropy can be decoded from the state

For the three slow-walk models and the 2,048 histories of the order study, we computed the Shannon entropy of the posterior over the 144 states (mean 1.655 nats, standard deviation 0.155). We predicted it with Gaussian kernel ridge regression, fitted on three groups of 512 histories and evaluated on the fourth.

|Decoder input|Penalty 0.0001|Penalty 0.001|Penalty 0.01|
| --- | --- | --- | --- |
|Exact moment direction|−0.009|−0.006|−0.003|
|Last symbol|0.099|0.099|0.099|
|Network output distribution|0.618–0.623|0.592–0.600|0.531–0.546|
|Internal representation|0.665–0.667|0.679–0.684|0.657–0.664|
|Exact Bayesian forecast|0.975|0.955|0.828|

> Pooled out-of-sample R² over held-out predictions; ranges are across models. Euclidean distance on representations and on square roots of probabilities. This analysis was added after the order study and is descriptive.

In these data the direction alone predicts none of the entropy. The theory allows this without requiring it: the first moment's angle leaves the entropy unidentified, which is weaker than statistical independence. The state predicts about two thirds of the variance of the entropy, more than the network's own output distribution does within this decoder family. The exact forecast predicts nearly all of it, so most of the entropy is in principle available to any good predictor, and the result does not show a belief state beyond what prediction needs. It supports availability: information about the spread of the posterior is accessible in the state.

## Where it is carried

The final study tested one candidate carrier, the radius of the loop. Most of its association with the filter's certainty is shared with the norm of the state, and a small part remains beyond it in two environments. In the slow-walk models the registered statistic puts almost none of the filter's certainty in the radius once the norms are included (0.00 to 0.01). The activation outside the plane adds 0.03 to 0.05. In the noisier environment the plan permitted a conclusion on the shape of the belief beyond its first moment. Beyond a strong baseline built from the first moment, the activation outside the plane added 0.006 to 0.010 of the variance of the belief's third harmonic. The plane itself added less than 0.001. The increment outside the plane is positive in all three models. Its simultaneous interval lies below the margin of 0.01 in one model (0.0041 to 0.0081) and contains the margin in the other two (0.0057 to 0.0111 and 0.0070 to 0.0127), where its size against the margin is undecided. These analyses differ in target, sample and decoder. They show a small amount of information about the belief's shape outside the plane of the loop. The plane's own increment was too small for this decoder to measure, which leaves open what the plane holds. We have not located the carrier of uncertainty.

---

# Observation order: a small and nearly additive signal

## Design and outcome

The order study, fixed before its 2,048 new slow-walk histories were sampled, asked whether the networks use the order of observations as the filter does. In each history it permuted the observations at positions 25 to 28 in all 24 ways. It computed a circular harmonic of the log probabilities for each order. It then removed every additive item-by-position contribution. What remains is a 14-dimensional residual that only a nonadditive use of order can produce. Appendix A gives the design, the statistics and all tables.

|Quantity|Result|Status|
| --- | --- | --- |
|Residual recovered by the networks, S|2.28% to 2.71% of the filter's residual energy; all three lower bounds positive|Registered rule met|
|Gain from knowing the order|82% to 84% of the filter's ceiling of 0.000396 nats|Registered secondary measure|
|Comparison with a filter blind to order|Networks worse by 1,981 to 2,124 millionths of a nat|Post hoc|
|Removing the residual from the output|Six intervals contain zero|Equivalence untested|
|Additive approximation of the filter|Retains 99.44% of the filter's gain from order|Post hoc|

The networks track a nonadditive component of the filter's response to order, and its recovered share is small. Each network gained from distinguishing the orders relative to its own mixture. Each remained worse than an exact filter from which the order had been withheld, because its ordinary approximation error is six times the whole value of order.

## What the additive approximation proves

For each history an additive predictor f = softmax(DB), with D the 24 × 16 assignment matrix, was fitted to the filter's 24 forecasts by weighted KL divergence. At the optimum the fitted and exact mixtures over orders coincide. This gives the identity G(q) − G(f) = J(f): the gain lost by imposing additivity equals the fitting loss. The loss was 0.0000022 nats of a ceiling of 0.000396. The statement proved is about the task: within these groups, the filter's dependence on order lies within 0.56% of an additive family with 50 free coefficients per history. A first-order expansion in the rate of movement suggests why. For a walker that never moves, the posterior is a product of likelihoods and does not depend on order; one movement between observations adds a sum over the places where it can occur (Appendix E).

What it leaves unidentified is the network. The coefficients are fitted to the filter's forecasts within each group and are free across groups. No generalisation across groups was measured, and no claim follows about how the networks compute. A network with additive memory and a nonlinear readout can produce a residual, and the recovered share S is small. The order study therefore bounds how much nonadditive computation this task can reward. It does not connect to the circular code: the exchange study did not measure the order residual, and no mechanistic link between the two was found.

---

# Limits of identification, and what can be reproduced

## Belief geometry and prediction geometry

In the slow-walk histories, Hellinger distances between posteriors and Hellinger distances between exact forecasts have a median rank correlation of 0.9948. Representation distances correlate with the two at 0.967 to 0.970 and 0.961 to 0.965. On these histories a comparison of distances therefore did not tell which of the two organises the representation. A state whose distances match the forecasts to this tolerance matches the posteriors as well. The correlation is an empirical property of the histories examined. A structural reason makes it plausible. The forecast is a linear image of the belief, q = bTE, and most of the variation of the belief lies in the low moments that the forecast keeps.

The theory says where the two differ. Along the periodic axis the next-step forecast leaves six coordinates of the belief open, and the joint forecast of two observations closes all of them. Along this axis the difference between a belief and a prediction is therefore a matter of the prediction target. By the chain rule, exact next-symbol prediction at two successive positions gives the joint forecast, so the training objective does constrain the whole belief along the axis, through weights of 10⁻³ to 10⁻⁵. For the 144-cell belief, 36 symbol probabilities leave 108 or more dimensions open, and we derived no corresponding result. A test of a belief representation beyond prediction must use targets in these directions, for example pairs of reachable histories with equal next-step forecasts and different posteriors. The entropy decoding and the third-harmonic statistic do not meet this requirement, since both targets are largely functions of the exact forecast. No such test was run, and the small weights imply that it would need a very accurate predictor.

## Observation and intervention

Reading a coordinate cannot establish use, and the radius shows that an intervention cannot establish representation. An intervention shows that the plane is a lever. Whether the lever is the natural carrier of the variable needs the conditions of the theory. They do not all hold here: the radius response is about half the reference's, and scaling changes the normalisation scale as a side effect. Which condition fails, mediation or calibration, was not identified. The Bayesian reference is also a convention. We used the minimum-divergence posterior for a changed first moment; other references for "more certain" would give other values of A and C.

## Scope

All networks share one architecture, one training recipe and one family of environments on a 12 × 12 grid. Environments are few, and the intervention evidence for the radius comes from two of them. Statistical units are histories conditional on fixed trained models, three per environment. The exploratory analysis reused the test histories of the final study. The one change to its analysis, the correction of the symbol order, was made after seeing one model's output; it is justified by the divergence between natural predictions, a criterion independent of the result it produced. A repetition on fresh histories, added to the protocol before the results were assembled, changed no A or C by more than 0.006 (Appendix D). It used the same trained models, so it tests the sample of histories and leaves the sample of models as it was. A registered replication on new models has not been run.

## What can be reproduced

The companion package contains the sources of this article and three kinds of material. For the order study it holds synthetic histories, symbol mappings, three sets of weights, forecasts, an independent implementation of the filter and the decision code. One command replays the planned analysis and the post hoc comparisons from the stored records. An extended command recomputes all 147,456 forecasts from the weights. For the exploratory intervention analysis it holds the protocol with its amendments, the analysis script, the result tables and per-history terms for all nine models, on the original and on the fresh histories. The same command recomputes every reported A, C and G, their intervals and the entropy ordering from the per-history terms, checks that the registered responses are reproduced, and runs numerical checks of the mathematical statements. Running the analysis script itself needs the project's internal code and the nine checkpoints, which are outside the package. For the registered internal studies the package holds result tables transcribed from the accepted records and a script that derives the projector variants of the exchange study from the stored report. Their code, histories and records are outside the package. Appendices C and D list the definitions and protocols.

---

# Claims and conclusion

## Established, with the level of evidence

|Claim|Evidence|Level|
| --- | --- | --- |
|A loop emerges with training on the cylinder and its angle follows the periodic axis|Contrast with the square in 3 of 3 replicates; agreement 0.88 to 0.89|Planned comparison, descriptive rule|
|The circular coordinate depends on observations older than the last four|Above the margin in 3 of 3 models in each of three environments|Registered|
|Of the belief's 11 coordinates along the periodic axis, the next observation fixes 5, single future observations 9, two observations jointly 11|Proof for five environments (Appendix E.3)|Mathematical|
|The prediction uses a linear code tied to the loop|Exchange carries 0.85 of the response (0.84 to 0.94 over registered projectors), original environment|Registered|
|Scaling the loop's radius orders the entropy of the prediction|More than 99.9% of eligible histories in six models|Registered, unaffected by the defect|
|Rotating the loop moves the prediction in the direction of the filter's rotated moment, with overshoot|C = 0.92 to 0.95, A = 1.11 to 1.27 in nine models; random planes at most 0.52; recurs on fresh histories|Exploratory|
|Scaling the radius moves the prediction in the direction of a changed certainty, with about half the filter's response|C = 0.73 to 0.87, A = 0.47 to 0.56 in six models; random planes negative; 0.68 to 0.86 after removing the temperature response; recurs on fresh histories|Exploratory|
|Entropy of the posterior is decodable from the state|R² 0.66 to 0.68 in three slow-walk models|Post hoc|
|The value of order in this task is almost entirely additive|99.44% of the filter's gain, fitted within groups|Post hoc, a property of the task|

## Open

Whether the radius carries the filter's certainty in its own right, apart from the norm of the state. A registered test of the radial response on new models. Whether the state holds a belief beyond what the next-step forecast determines. Where uncertainty is carried. Whether the code is necessary for the prediction, and whether the order residual passes through it. Whether any of this holds for other architectures, sizes and worlds.

## Not established, and not to be read into the results

That the internal space is a cylinder. That the network computes the Bayesian posterior. That the radius is the network's representation of uncertainty. That the registered final study showed the absence of a radial response.

## Conclusion

The networks learned the circle. Studies with plans fixed in advance show that a loop emerges, that its coordinate integrates the history, and that the prediction reads a linear code tied to it. In an exploratory analysis, rotating the loop moves the prediction in the direction of a rotated Bayesian moment. Uncertainty gives a different picture. A post hoc analysis finds the spread of the posterior accessible in the state. In the same exploratory analysis, scaling the radius moves the prediction in the direction of the filter's response to a changed certainty, with about half the filter's response. Three limits remain. The natural variation of the radius is largely shared with the norm of the state. The response is not calibrated history by history. The corrected values are exploratory and await a registered test. A next-step forecast fixes five of the eleven coordinates of the belief along the axis, and a joint forecast of two observations fixes all of them. What a predictor must carry of a belief therefore depends on its prediction target. In these experiments a predictive transformer learned a faithful representation of direction and a functional control over the sharpness of its prediction, while the representation of uncertainty itself remains unresolved.

---

# Appendix A.1 Testing order on new histories

## Permuting an internal segment while preserving its contents

We chose the slow walk after an earlier analysis of the exact filter in four environments. Its residual was relatively large and spread over more histories. After fixing the experimental conditions and before generating the new sample, we saved the plan, the code, and their hashes. We estimated measurement precision in advance using 256 older sequences. Checks against the available training, development, and test data and against a collection of 9,674,610 hashes found no overlap with any ordered sequence in the new sample. All three models received exactly the same new histories.

![design](design.svg)

> Figure A1. In each history, observations at positions 1–24 and 29–32 remain fixed. The example shows three of the 24 permutations of positions 25–28. Letters denote the four original observations. Two observations can contain the same symbol.

Permuting context is an established approach in language model evaluation [20,21]. Here we also have a ground-truth distribution for each ordering. For each model, we retained all 49,152 labeled permutations, comprising 24,976 distinct sequences. Within a group, each distinct sequence appears equally often. The unit of inference is the history. All four symbols were identical in 50 histories, and only 414 histories contained four distinct symbols.

## Removing symbol and position effects

For each permutation π, we computed a complex Fourier coefficient z of the log joint probabilities of the 36 symbols. Logits give the same coefficient because the values of g sum to zero. We built a matrix with 24 rows and 16 columns, each column indicating whether a given item occupies a given position.

<div dir="ltr" align="center">z<sub>π</sub> = (1/36) ∑<sub>w</sub> g(w) log p<sub>π</sub>(w) &nbsp;&nbsp;&nbsp; D<sub>π,(j,k)</sub> = 1{π(j) = k} .</div>

The row and column sums of each permutation matrix are fixed. The column space therefore has dimension 10, comprising a constant and nine independent contrasts. Removing the projection leaves 14 possible dimensions [17,18]. Within each group, we obtained residuals r for the network and t for the exact filter. The superscript ⁺ denotes the pseudoinverse. The projection weights every labeled permutation equally, including in histories where repeated symbols reduce the number of distinct orders.

<div dir="ltr" align="center">R = I₂₄ − DD<sup>+</sup> &nbsp;&nbsp;&nbsp; r = Rz<sub>model</sub> &nbsp;&nbsp;&nbsp; t = Rz<sub>Bayes</sub> .</div>

Free position weights can capture nonuniform memory decay. The residual captures any departure from this model, including effects of the relative order of two items [19]. A fourth-order interaction is unnecessary. A nonlinear readout of a simple sum can also produce a residual.

---

# Appendix A.2 Recovering the circular residual

## Primary decision statistic

For each history h, we defined a reference energy e and an improvement d over predicting a zero residual. We averaged the squared error uniformly over the 24 orders. For reporting, we divided the mean improvement by the mean energy. This avoids dividing by a potentially tiny energy for each history.

<div dir="ltr" align="center">e<sub>h</sub> = mean<sub>π</sub> |t<sub>hπ</sub>|² &nbsp;&nbsp;&nbsp; d<sub>h</sub> = e<sub>h</sub> − mean<sub>π</sub> |r<sub>hπ</sub> − t<sub>hπ</sub>|² &nbsp;&nbsp;&nbsp; S = d̄ / ē .</div>

A value of S = 1 indicates perfect agreement. Additive logits score zero. Doubling the reference residual also scores zero because the squared error from the amplitude mismatch equals the reference energy. Control checks reproduced these values. The decision required a positive one-sided lower bound on mean d for each model.

![skill](skill.svg)

> Figure A2. Fractional reduction in residual squared error. Lines show descriptive 95% percentile confidence intervals. The decision rule used one-sided bounds for mean d, with a tail probability of 0.05/3 per model.

We sampled 2,048 histories with replacement in each of 20,000 bootstrap replicates, using the same indices for all models. Mean d was 2.345, 1.988, and 2.361 in units of 10⁻⁷, in the model order shown in the figure. The corresponding lower bounds were 1.603, 1.324, and 1.570. All three were positive. The uncertainty applies to new histories conditional on the fixed models.

## Sensitivity checks and effect size

The 21 histories with the highest reference energy accounted for 15.75% of the total energy. Excluding them yielded S values of 2.60%, 2.17%, and 2.89%. All estimates remained positive when the logits were divided by temperatures of 0.8 and 1.25. In a further descriptive check, the residual accounted for 0.611% of the variation in the harmonic across orders for the filter and just 0.0089% to 0.0111% for the networks.

Amplitude rescaling alone offers limited improvement. Let ρ = ‖r‖/‖t‖ be the ratio of the norms over all histories and orders, and let c be the cosine of the angle between r and t under the real inner product. For any single real multiplier a,

<div dir="ltr" align="center">S(a) = 2aρc − a²ρ² = c² − (aρ − c)² .</div>

Even the best multiplier chosen on these data would achieve only 3.07% to 3.64%. This post hoc ceiling applies only to calibration by one scalar per model.

---

# Appendix A.3 The predictive benefit of order

## Comparison with a forecast that ignores order

The second test concerns the next symbol's column, which has six possible values. For each order i, let qᵢ and pᵢ be the horizontal marginal distributions obtained by summing over the vertical axis. Conditional on the observations outside the segment and the multiset of symbols inside it, the orders can have different probabilities. The weight aᵢ for order i is proportional to the likelihood of the full history under the filter, including the four observations after the segment.

<div dir="ltr" align="center">p̄ = ∑<sub>i</sub> a<sub>i</sub> p<sub>i</sub> &nbsp;&nbsp;&nbsp; G(p) = ∑<sub>i,y</sub> a<sub>i</sub> q<sub>i</sub>(y) log [p<sub>i</sub>(y) / p̄(y)] .</div>

This is the improvement in the model's expected log score over the mixture of its own forecasts [23]. For the exact filter, G(q) is the conditional mutual information between the order and the next column. The ceiling I is the mean of this quantity across histories. In this sample, it was 0.00039625 nats. To express the bound, we use the distribution over orders conditional on the predicted column, P(i|y) = aᵢ pᵢ(y)/p̄(y), with Q defined analogously.

<div dir="ltr" align="center">G(q) − G(p) = ∑<sub>y</sub> q̄(y) KL[Q(·|y) ∥ P(·|y)] ≥ 0 .</div>

Substituting the definitions gives this identity for each group [24]. The ratio of means Eₕ[G(p)]/I can be negative if distinguishing the orders worsens prediction. The table also reports overall error relative to the exact filter and the residual recovery score.

|Predictor|Order gain (nats)|G/I|Horizontal KL error|Residual recovery S|
| --- | --- | --- | --- | --- |
|Exact filter|0.0003963|100%|0|100%|
|Order-blind Bayes|0|0%|0.0003963|0%|
|Recency rule|0.0003140|79.24%|0.02933|−0.29%|
|620611|0.0003282|82.82%|0.00238|2.69%|
|620612|0.0003324|83.88%|0.00249|2.28%|
|620613|0.0003251|82.04%|0.00252|2.71%|

> We computed the horizontal error column post hoc as the mean KL(qᵢ ∥ pᵢ) under the natural order weights. S measures agreement between residuals of the joint symbol logits under uniform weights. The columns use different scales.

## Similar order gains can accompany different errors

The recency rule sums the symbol center vectors with weights that decay by a factor of 0.75 at each step back in time and normalizes the sum to a unit direction u. The logit for a symbol is twice the inner product of u with its center direction. The rule receives the symbol map in advance. Its order gain approaches that of the networks, even though its horizontal prediction error is 11.6 to 12.3 times as large. We examined the differences between predictors post hoc.

---

# Appendix A.4 The value of order depends on the baseline

## Interpreting the ratio of 82 to 84 percent

Let L denote a predictor's horizontal approximation loss, the average KL divergence from the filter's forecast to the predictor's forecast for the same order. The Bayes-optimal forecast given the observations outside the segment and the multiset of symbols inside it is the mixture of the filter's forecasts under the natural order weights. Its loss is exactly the order-gain ceiling I.

<div dir="ltr" align="center">L(p) = E<sub>h</sub> ∑<sub>i</sub> a<sub>i</sub> KL(q<sub>i</sub> ∥ p<sub>i</sub>) &nbsp;&nbsp;&nbsp; L(q̄) = I .</div>

Adding and subtracting the log probability of the mixture gives a simple decomposition. The gap between the filter's gain and the predictor's gain is the overall approximation error minus the error of the mixture forecast.

<div dir="ltr" align="center">I − E<sub>h</sub> G(p) = L(p) − E<sub>h</sub> KL(q̄ ∥ p̄) .</div>

Thus, error common to different orders can be large even when the ratio to the ceiling is high. We can now compare all three networks with the same order-blind forecast alongside their respective comparisons with their own mixtures.

|Model|Gain over own mixture|Gain over order-blind Bayes|Gain over own mixture minus recency rule's gain|
| --- | --- | --- | --- |
|620611|328.2 [309.9, 346.7]|−1981 [−2156, −1827]|14.2 [10.6, 18.1]|
|620612|332.4 [313.9, 351.1]|−2090 [−2284, −1913]|18.4 [15.1, 21.8]|
|620613|325.1 [306.0, 344.4]|−2124 [−2338, −1938]|11.1 [7.0, 15.4]|

> All values are in millionths of a nat, with descriptive paired 95% confidence intervals across histories. The last two comparison columns were added post hoc. A positive value favors the network in the stated comparison.

Distinguishing orders improves the networks' forecasts relative to their own mixtures. For the filter, giving up order costs only 396.3 millionths of a nat. The networks' column prediction errors range from 2,378 to 2,520 millionths of a nat, or 6.0 to 6.4 times that cost. If overall horizontal accuracy were the criterion, we would therefore prefer the filter that knows the generative law, even with the segment order withheld.

## A possible explanation for the gap

The filter has access to the generative model, whereas the networks learned from a sample. The shared comparison quantifies the overall cost of approximation error relative to the value of a specific piece of information. The expected loss from training the same network on order-blind inputs remains outside the scope of this comparison.

---

# Appendix A.5 What changes when the component is removed?

## Intervention on the output

Following work that removed Fourier components from logits [22], we subtracted only the real-valued contribution of the residual r from each logit. The adjustment is the same for all six symbols in a given horizontal column. Renormalization yields an edited horizontal distribution b from the original p.

<div dir="ltr" align="center">δ(y) = 2 Re[r · g(y)<sup>*</sup>] &nbsp;&nbsp;&nbsp; b(y) = p(y) exp[−δ(y)] / E<sub>p</sub>[exp(−δ)] .</div>

We compared the gain from knowing the order before and after removal. We also compared the original and edited log scores directly under the true distribution. A positive difference favors retaining the component. Both comparisons used the same groups and weights.

|Model|Difference in order gain|Difference in direct log score|
| --- | --- | --- |
|620611|1.10 [−2.48, 4.61]|4.80 [−1.68, 11.43]|
|620612|−0.54 [−3.98, 2.82]|−0.11 [−11.52, 9.66]|
|620613|1.30 [−2.75, 5.17]|2.08 [−9.98, 12.03]|

> Differences are the original score minus the edited score, in units of 10⁻⁸ nats. Brackets enclose paired 95% confidence intervals. All six intervals contain zero. A conclusion of negligible effect would require a prespecified equivalence margin.

## Magnitude of the intervention

In an analysis added after the test, we used the exact filter to calibrate the size of the edit. If the original forecast were exactly correct, the expected cost of the edit would be KL(p ∥ b). The normalization formula and Hoeffding's bound [25] give the following inequality.

<div dir="ltr" align="center">KL(p ∥ b) = E<sub>p</sub> δ + log E<sub>p</sub> exp(−δ) ≤ (max δ − min δ)²/8 ≤ 2|r|² .</div>

The absolute perturbation is bounded by twice the magnitude of the residual. When the network's forecast is imperfect, the direct score difference includes a term that can reverse its sign.

<div dir="ltr" align="center">E<sub>q</sub> log(p/b) = KL(p ∥ b) + ∑<sub>y</sub> [q(y) − p(y)] δ(y) .</div>

Removing the exact filter's own residual from its output cost an average of 0.00000491 nats in direct log score, about 1.24% of the ceiling. The change in order gain itself was 0.00000488 nats. For the networks, the mean KL(p ∥ b) between the original and edited outputs was just 2.35 to 3.22 in units of 10⁻⁸ nats. The removal experiment probes a very small perturbation. The ratio to the ceiling serves solely as a scale reference and leaves any decomposition of information into independent components unresolved. This edit acts on the output. Exchanges of an internal code are reported in the main text.

---

# Appendix A.6 How much order gain requires nonadditivity?

## Comparing forecasts in the same space under the same loss

S measures error in a harmonic of the joint symbol logits under uniform weights. G uses the horizontal distribution and the natural order probabilities. To determine how much of the value of order depends on departures from additivity, we added a later analysis in the same units as G. This analysis uses all of the filter's responses.

For each history separately, we fitted logits for the six columns using only additive item-by-position contributions. We chose the additive approximation f that minimizes weighted log loss relative to the filter. Using the assignment matrix D defined above, the fit is given by

<div dir="ltr" align="center">f<sub>i</sub> = softmax[(D B)<sub>i</sub>] &nbsp;&nbsp;&nbsp; J(f) = ∑<sub>i</sub> a<sub>i</sub> KL(q<sub>i</sub> ∥ f<sub>i</sub>) .</div>

A full-rank basis with the sixth output column as reference gives 50 free coefficients. The gradient is a difference of weighted moments [30]. The space includes an intercept, so the fitted predictor and the filter have the same mixture over orders at the minimum. This gives an exact relation between the cost of imposing additivity and the gain from order.

<div dir="ltr" align="center">D<sup>T</sup> diag(a)(f − q) = 0 &nbsp;&nbsp;&nbsp; ⇒ &nbsp; f̄ = q̄ &nbsp;&nbsp;&nbsp; ⇒ &nbsp; G(q) − G(f) = J(f) .</div>

## Result

The mean approximation loss was 0.000002217 nats. Of the original ceiling of 0.000396254 nats, the approximation retained a gain of 0.000394037 nats, or 99.44% of the ceiling. The descriptive confidence interval across histories was 99.40% to 99.48%. We checked the Newton solution against iterative proportional fitting in 58 groups, including extreme cases. The maximum probability difference was below 2 × 10⁻¹².

The fit uses all 24 ground-truth forecasts in each group, and coefficients can vary freely across groups. The result therefore quantifies the structure of the prediction problem within these groups. Measuring generalization across groups would require fitting and evaluating on separate groups.

## Approximating the networks

In a separate analysis, we fitted the same family to each network's forecasts, using only those forecasts for fitting. The original gain minus the gain after approximation was slightly negative for all three models. In units of 10⁻⁸ nats, the differences were −2.67, −2.40, and −2.45. The results file gives the descriptive confidence intervals. This projection changes all horizontal logits, while the earlier removal targeted a single harmonic. We examined these results post hoc and without correction for multiple comparisons.

---

# Appendix B.1 How specific is the loop to the internal representation?

## Three compatible explanations

Filling in the elementary grid squares gives first Betti number one on the cylinder and zero on the square. Their edge graphs alone have 133 and 121 independent cycles, respectively. Comparing the environment with the activation cloud therefore requires specifying how cells are filled and at what scale. A finite cloud's hole count does not directly estimate the environment's hole count.

We tested the spatial explanation using the true horizontal position. We tested the probabilistic explanation using Hellinger distances between distributions over the 144 cells. We tested the predictive explanation using Hellinger distances between predictions over the 36 symbols. All three measures can agree with a single representation even when they require different information.

## Controls from the baseline experiment

Let Δ be the graph Laplacian and α the antisymmetric matrix of lifted edge coefficients. We solved Δf = −α1 by least squares, with 1 the all-ones vector, then mapped vertices to exp(2πif). For unit complex coordinates u and targets v, agreement is the larger of |mean(uv)| and |mean(u v*)|. The output angle is the phase of the predicted mean of the known symbol-center directions.

|Measurement in the original environment|Result|Interpretation|
| --- | --- | --- |
|Last-symbol embedding contrast|47% to 89% of the primary contrast|Some structure is already available at the symbol level|
|Output distribution contrast|Median D from 0.299 to 0.315|The output also distinguishes the two environments|
|Contrast in the readout null space|Median D from 0.120 to 0.160|A loop can also appear in directions that leave logits directly unaffected|
|Agreement of the internal angle with position|Medians from 0.884 to 0.892|Higher than the vertical-axis control of 0.097|
|Agreement of the network output angle with position|Medians from 0.9147 to 0.9148|Higher in all 24 comparisons. The output decoder uses the map of symbol centers|

> These controls are descriptive. The measures use different metrics. Ratios of persistence scores do not provide a causal decomposition of the signal.

## Can we decode the full distribution?

In 48 of 48 combinations of model and test group, representation distances were more strongly associated with distances between full posteriors than with distances between single-symbol posteriors. Agreement with the full posterior persisted for pairs sharing the same last symbol. For linear decoding of the distribution, the median R² across the six cylinder and square models was 0.829 from the representation, 0.421 from the last symbol, and 0.838 from the one-step Bayesian forecast.

When emissions were reassigned to cells, the representation yielded 0.378 and the exact forecast yielded 0.382. Partial decoding alone thus leaves open whether the network represents the probabilistic state or uses a representation that serves next-step prediction.

## Extracting the angle

To extract an angle by the method of circular coordinates [14], we took the leading cocycle modulo 47 at mid-lifetime, lifted its coefficients to integers in [−23, 23], and verified zero sum around each triangle. In all 24 clouds its reduction modulo 2 differed from the leading modulo-2 representative by a coboundary, verified on every edge. This check is particularly important because 19 of the clouds had more than one loop at the same radius. Three clouds had two connected components, allowing an independent angular offset for each. The equivalence holds at the tested radius. Persistent cohomology has been applied in a related way to neural population activity [15].

---

# Appendix B.2 When do older observations improve prediction?

## A retrospective analysis of four environments

Motivated by results on prediction with short memory [13], we compared each network with a Bayesian predictor that sees only the last eight symbols and starts from the stationary distribution. Let q₈ be its prediction and p the network's prediction. The mean loss difference is

<div dir="ltr" align="center">Δ₈ = 𝔼[ KL(q₃₂ ∥ q₈) − KL(q₃₂ ∥ p) ] .</div>

A positive difference means the network outperforms a predictor that knows the exact generative law and sees only the last eight symbols. Even a network that uses older observations beneficially can yield a negative difference if it makes other errors.

![history](history.svg)

> Figure B1. Predictive gain for each network relative to the eight-symbol filter, in thousandths of a nat per next symbol. Each point represents one model. Within a row, all three models were tested on the same 3,072 histories. The emission width and stay probability are shown beside each environment.

At emission width 1.25, slowing the walk increased the Bayesian cost of discarding older observations from 0.000253 to 0.010940 nats, approximately 43-fold. Network errors across the two conditions ranged from 0.00396 to 0.00436 nats. All three slow-walk networks outperformed the short-context filter. In the original environment, all three performed worse than the filter. Overall, six of the 12 networks outperformed it. The comparison uses separately trained models. We selected the window length retrospectively.

## Why a single memory measure can mislead

Let mₖ be the first circular moment after the last k observations. For any unit direction u based only on the last four observations, the expected contrast is C₄ = E[u·(m₃₂ − m₄)] = 0. Maximizing the measure aligns u with the difference between the moments. Minimizing directional error relative to the true location aligns it with m₃₂.

In the original environment, averaging the directions of the last eight symbols regardless of order and normalizing yielded a C₄ of 0.0273, compared with 0.00854 for the full Bayesian direction. Angular accuracy reversed the ranking, with expected cosines of 0.860 and 0.919, respectively. The reversal occurred in all four environments. The control uses the true map of symbol centers. A ratio of memory scores therefore does not estimate the corresponding ratio of angular accuracies.

---

# Appendix C.1 The final study of the radius and the corrected responses

## Registered design

The final study used nine models, three each from the wider, slow-walk and noisier environments, and 8,192 new histories per environment. It fitted a two-dimensional plane to the first harmonic of the circular coordinate at position 32 after the last block, on 8,192 separate calibration histories. The angle of a state in this plane is its phase and its length in the plane is the radius. The reference for certainty is the length of the exact filter's first circular moment, r<sub>B</sub>. The plan fixed the margins, simultaneous 95% intervals over all 252 statistics from 20,000 bootstrap draws, and a rule on statistical power that was applied to a sealed validation sample before the test histories were drawn. That rule permitted conclusions for two families of statistics only: the intervention on the radius in the wider and noisier environments, and third-harmonic content in the noisier environment. The study ran once, as fixed.

The intervention multiplied the two plane coordinates by 1.1 and by 0.9 with every other coordinate held fixed. The reference posterior was changed as little as possible in KL divergence so that its first circular moment was scaled by the same factors, and the changed posteriors were carried to predictions. Histories were eligible when the reference exists, the three reference entropies are ordered, the most likely symbol of the reference is unique and unchanged, and r<sub>B</sub> is positive. The rule required a simultaneous lower bound of the response A above 0.10, a response above each of 32 random planes scaled by the same distance, the registered ordering of prediction entropies in more than half of the eligible histories, and the most likely symbol retained in more than 0.90 of them. The plan registered no outcome of absence.

---

# Appendix C.2 Registered and corrected responses of the radius arm

## Registered values and corrected values

|Model|Environment|Registered response|Registered interval|Corrected response|Largest random plane, registered|Largest random plane, corrected|Entropy order|Symbol retained|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|620301|Wider|−0.009|−0.013 to −0.005|0.476 [0.473, 0.479]|0.017|−0.006|0.9997|0.932|
|620302|Wider|0.028|0.024 to 0.032|0.474 [0.472, 0.477]|0.012|−0.005|1.0000|0.948|
|620303|Wider|0.038|0.035 to 0.042|0.470 [0.468, 0.473]|0.014|−0.006|0.9998|0.945|
|620621|Noisier|0.021|0.014 to 0.028|0.529 [0.526, 0.533]|0.036|−0.002|0.9993|0.895|
|620622|Noisier|0.020|0.016 to 0.025|0.552 [0.549, 0.554]|0.026|−0.009|0.9998|0.929|
|620623|Noisier|0.001|−0.004 to 0.005|0.557 [0.555, 0.558]|0.010|−0.011|0.9998|0.951|

> The registered response compared the network's prediction in each model's own order of symbols with the reference in canonical order. The corrected response puts both in canonical order and is exploratory; its brackets are 95% percentile intervals per model, not simultaneous. The exploratory intervention analysis reproduces every registered response and every registered largest random plane to 10⁻⁹ when it uses the registered order. Entropy ordering and retention do not depend on the order of symbols.

The registered outcome was that the required response was not shown in any of the six models, with four small positive responses, one negative and one indistinguishable from zero. All six descriptions are artefacts of the mismatch. In the matching order every response is between 0.47 and 0.56, every random plane is below −0.002, and the entropy ordering holds in more than 99.9% of eligible histories. The registered retention of the most likely symbol is 0.895 to 0.951; it is at or below the required 0.90 in model 620621. Mean KL divergence from the filter's forecast to the network's natural prediction on the test histories: 0.0035 to 0.0046 nats in the matching order, 1.4 to 5.9 nats in the registered order. No history of the slow-walk environment was eligible, so its three models have no radius result in either version.

## How the defect arose and what it touches

Symbol labels were permuted separately for every model before training. The project's evaluation code converts model outputs to canonical order before comparing them with the filter, and the final study's check that each model had learned its task did so. The intervention path of the final study took the logits of a patched forward pass and compared their softmax with the reference directly. Its technical checks compared patched logits with a closed form of the readout, both in the model's order, and passed. Statistics that use the prediction alone (entropy, most likely symbol), the filter alone (eligibility, coverage) or the representation and the filter's belief (every certainty and harmonic statistic) are unaffected. The power rule was applied to validation data with the same defect, and it permitted the intervention family in any case. The exchange study works in each model's own order with the filter's contrast converted to that order, and its positive control, a whole-state response of 0.95 to 0.96 of the filter's, confirms the match. The history studies do not use model outputs. Their outcomes are unaffected.

---

# Appendix D.1 Protocol and results of the exploratory intervention analysis

## Protocol

The protocol was written and committed before the first run. It fixed the models, the site, the plane and its fit, the 8,192 test histories, the two arms and their sizes, the two references, the statistics A, C and G, the two populations, the intervals, the controls, the checks and a reading rule for the rotation: its response is called Bayes-like in direction only if C on eligible histories exceeds 0.5 in every model that has eligible histories and exceeds every random plane. One amendment followed the first model's output and preceded every full run: the model's predictions are put in canonical symbol order for every statistic, and the registered-order response is computed beside them as a reproduction check. Nothing else in the planned analysis was changed. Two descriptive statistics were added after the protocol: the correlation across histories between the network's and the filter's entropy changes, and the partial agreement (C − ab)/√((1 − a²)(1 − b²)), where a is the cosine between the radius response and the network's temperature response and b the cosine between that temperature response and the radius reference. The analysis used no training and about one hour of computing in all, including the repetition on fresh histories and two single-model trial runs.

Random-plane controls use the 32 planes registered in the final study, orthogonal to the loop plane. The radius control scales the state's component in the random plane, with the shift rescaled to the Euclidean length of the real shift, as registered. The angle control rotates that component inside the random plane, with the shift rescaled in the same way. Each control is compared with the reference of its own arm.

## Results at d = 0.1

|Model|Angle: A|Angle: C|Angle: G|Radius: A|Radius: C|Radius: G|Random planes: C|
| --- | --- | --- | --- | --- | --- | --- | --- |
|620301 Wider|1.25 [1.25, 1.26]|0.94 [0.94, 0.94]|1.33|0.48 [0.47, 0.48]|0.79 [0.79, 0.79]|0.60|−0.41 to 0.17|
|620302 Wider|1.25 [1.25, 1.26]|0.95 [0.95, 0.95]|1.32|0.47 [0.47, 0.48]|0.83 [0.83, 0.83]|0.57|−0.29 to 0.11|
|620303 Wider|1.27 [1.26, 1.27]|0.94 [0.94, 0.94]|1.34|0.47 [0.47, 0.47]|0.81 [0.81, 0.81]|0.58|−0.30 to 0.23|
|620611 Slow walk|1.12 [1.11, 1.13]|0.95 [0.95, 0.96]|1.17|–|–|–|−0.21 to 0.36|
|620612 Slow walk|1.11 [1.10, 1.12]|0.94 [0.93, 0.94]|1.18|–|–|–|−0.17 to 0.52|
|620613 Slow walk|1.11 [1.10, 1.12]|0.95 [0.95, 0.95]|1.17|–|–|–|−0.22 to 0.14|
|620621 Noisier|1.20 [1.19, 1.20]|0.92 [0.92, 0.92]|1.30|0.53 [0.53, 0.53]|0.73 [0.73, 0.73]|0.72|−0.26 to 0.10|
|620622 Noisier|1.22 [1.21, 1.22]|0.94 [0.94, 0.94]|1.29|0.55 [0.55, 0.55]|0.83 [0.83, 0.83]|0.66|−0.32 to 0.05|
|620623 Noisier|1.23 [1.23, 1.23]|0.94 [0.94, 0.95]|1.30|0.56 [0.56, 0.56]|0.87 [0.87, 0.87]|0.64|−0.32 to 0.09|

> Exploratory. Brackets enclose 95% percentile intervals from 2,000 resamples of histories, per model and not simultaneous. The last column gives the range of C over the 32 random planes and both arms. Slow-walk rows use all histories and have no radius arm.

---

# Appendix D.2 Controls, checks and replication

## Checks in detail

The patched states had the same tail fraction as natural states: the fraction of patched states beyond the natural 99th-percentile distance was 0.010 to 0.018, against 0.010 to 0.017 for unpatched states. At d = 0.05 every C was within 0.003 of its value at d = 0.1. At d = 0.2 the angle arm was unchanged (C 0.92 to 0.95), while the radius reference could be computed for only 3 to 9% of histories, where C was 0.71 to 0.85. A rotation changes the normalisation scale of the state by 0.22 to 0.55%; a scaling of the radius by 10% changes it by 2.9 to 3.3%. With the scale frozen at its natural value the radius arm gave C = 0.86 to 0.95 and A = 0.70 to 0.81, and the angle arm was unchanged, so the normalisation removes about a third of the radial response. The closed form of the readout used here agreed with patched forward passes to 2e-15.

## Controls and checks at d = 0.1

|Model|Support: natural|Support: angle arm|Support: radius arm|Scale: angle|Scale: radius|Entropy order: radius|Entropy order: random planes|Radius with scale frozen: A and C|
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|620301|0.015|0.015|0.015|0.39%|3.24%|0.9997|0.36 (0.15 to 0.57)|0.70 and 0.90|
|620302|0.013|0.013|0.013|0.22%|3.26%|1.0000|0.42 (0.23 to 0.68)|0.70 and 0.92|
|620303|0.017|0.017|0.018|0.38%|3.35%|0.9998|0.39 (0.12 to 0.80)|0.71 and 0.92|
|620621|0.012|0.013|0.013|0.55%|3.07%|0.9993|0.46 (0.18 to 0.84)|0.79 and 0.86|
|620622|0.010|0.010|0.010|0.33%|2.95%|0.9998|0.47 (0.10 to 0.73)|0.80 and 0.92|
|620623|0.012|0.012|0.012|0.40%|2.95%|0.9998|0.46 (0.20 to 0.85)|0.81 and 0.95|

> Support is the fraction of states beyond the natural 99th-percentile distance from the mean of natural states with the same last symbol, for natural states and for the two patched states of each arm. Scale is the mean relative change of the normalisation scale between the two patched states. Entropy order is the fraction of eligible histories with H(p⁺) < H(p) < H(p⁻).

## Replication on fresh histories

The second amendment of the protocol, written while the main run was in progress and before its results were assembled, repeated the analysis on 8,192 histories per environment that had never been drawn, the next block of the same test stream, with nothing else changed. The repetition used the same trained models. A program error stopped the first attempt after three models, at a model for which no history has a radius reference. The control block was made to skip an empty population, and the remaining six models were run. No statistic was changed.

|Model|Environment|Angle: A|Angle: C|Radius: A|Radius: C|
| --- | --- | --- | --- | --- | --- |
|620301|Wider|1.254 and 1.253|0.940 and 0.939|0.476 and 0.473|0.788 and 0.785|
|620302|Wider|1.251 and 1.252|0.948 and 0.948|0.474 and 0.474|0.830 and 0.829|
|620303|Wider|1.265 and 1.266|0.943 and 0.943|0.470 and 0.467|0.809 and 0.807|
|620611|Slow walk|1.118 and 1.121|0.955 and 0.955|–|–|
|620612|Slow walk|1.108 and 1.112|0.936 and 0.937|–|–|
|620613|Slow walk|1.112 and 1.115|0.949 and 0.949|–|–|
|620621|Noisier|1.199 and 1.194|0.923 and 0.923|0.529 and 0.528|0.732 and 0.732|
|620622|Noisier|1.218 and 1.215|0.943 and 0.943|0.552 and 0.552|0.831 and 0.832|
|620623|Noisier|1.230 and 1.228|0.945 and 0.945|0.557 and 0.557|0.870 and 0.870|

> Exploratory, d = 0.1. Each cell gives the value on the histories of the final study and the value on the fresh histories. Eligible histories, or all histories for the slow walk.

---

# Appendix D.3 Results of the exploratory intervention analysis by size

## All models and sizes

|Model|Size d|Histories|Angle: A|Angle: C|Radius: A|Radius: C|
| --- | --- | --- | --- | --- | --- | --- |
|620301 Wider|0.05|6,425|1.255|0.939|0.476|0.785|
|620301 Wider|0.1|6,425|1.254|0.940|0.476|0.788|
|620301 Wider|0.2|6,425 / 234|1.248|0.941|0.592|0.774|
|620302 Wider|0.05|6,425|1.252|0.947|0.474|0.827|
|620302 Wider|0.1|6,425|1.251|0.948|0.474|0.830|
|620302 Wider|0.2|6,425 / 234|1.246|0.949|0.576|0.813|
|620303 Wider|0.05|6,425|1.267|0.943|0.470|0.806|
|620303 Wider|0.1|6,425|1.265|0.943|0.470|0.809|
|620303 Wider|0.2|6,425 / 234|1.260|0.945|0.587|0.799|
|620611 Slow walk|0.05|8,192|1.121|0.954|–|–|
|620611 Slow walk|0.1|8,191|1.118|0.955|–|–|
|620611 Slow walk|0.2|7,288|1.108|0.957|–|–|
|620612 Slow walk|0.05|8,192|1.111|0.935|–|–|
|620612 Slow walk|0.1|8,191|1.108|0.936|–|–|
|620612 Slow walk|0.2|7,288|1.097|0.938|–|–|
|620613 Slow walk|0.05|8,192|1.114|0.948|–|–|
|620613 Slow walk|0.1|8,191|1.112|0.949|–|–|
|620613 Slow walk|0.2|7,288|1.101|0.951|–|–|
|620621 Noisier|0.05|8,109|1.200|0.923|0.529|0.730|
|620621 Noisier|0.1|8,109|1.199|0.923|0.529|0.732|
|620621 Noisier|0.2|8,109 / 692|1.195|0.924|0.611|0.707|
|620622 Noisier|0.05|8,109|1.219|0.943|0.551|0.829|
|620622 Noisier|0.1|8,109|1.218|0.943|0.552|0.831|
|620622 Noisier|0.2|8,109 / 692|1.214|0.944|0.628|0.818|
|620623 Noisier|0.05|8,109|1.231|0.944|0.556|0.868|
|620623 Noisier|0.1|8,109|1.230|0.945|0.557|0.870|
|620623 Noisier|0.2|8,109 / 692|1.226|0.946|0.625|0.854|

> Exploratory. Eligible histories for the wider and noisier environments, all feasible histories for the slow walk. Where two counts are given, the second is the number of histories for which the radius reference exists. In the wider environment it exists for 100.0% of histories at d = 0.05, 79.0% at d = 0.1 and 3.0% at d = 0.2, because a larger first moment can leave the set of moments that the support of the posterior allows.

---

# Appendix E.1 Mathematical notes

## Entropy and the first moment

Fix m with |m| < 1 inside the convex hull of the twelve unit roots. The set K(m) of distributions β on the twelve cells with ∑β(x)u(θ<sub>x</sub>) = m is a polytope of dimension nine. Entropy is strictly concave, so its maximum on K(m) is unique and, by Lagrange multipliers, has the form β ∝ exp(η·u) [30]. The maximal value H<sub>max</sub>(m) is concave in m with its maximum log 12 at m = 0, so it decreases along every ray from the origin. A lower bound follows from the largest cell: |m| ≥ p<sub>max</sub> − (1 − p<sub>max</sub>), so p<sub>max</sub> ≤ (1 + |m|)/2 and H ≥ h₂((1 + |m|)/2), the entropy of a coin with that bias. Two opposite cells attain the bound when m points at a cell. It equals log 2 at m = 0 and 0.56 nats at m = 0.5, where H<sub>max</sub> is 2.22. Two examples with m = 0.5: mass one half on each of the cells −2 and +2 has H = log 2 = 0.69, and an equal mixture of a point mass at cell 0 with the uniform distribution has H = 1.79. Two examples with m = 0: two opposite point masses have H = log 2 and the uniform distribution has H = log 12. All of this concerns the marginal along the periodic axis; the entropy of the whole posterior adds the conditional entropy of the other axis, at most log 12.

## Aliasing in the next-step forecast

The emission factorises over the two axes, E(u, ab) = E<sub>x</sub>(x, a)E<sub>y</sub>(y, b), and the walk along the periodic axis is a lazy symmetric walk with eigenvalues λ<sub>k</sub> = 1 − (1 − s)(1 − cos(2πk/12))/2 on the modes e<sup>ikθ<sub>x</sub></sup>. The column forecast is Q(a) = ∑<sub>x</sub> (βT<sub>x</sub>)(x) E<sub>x</sub>(x, a). Column a has its centre at cell 0.5 + 2a and the angle ϑ<sub>a</sub> = 2π(0.5 + 2a)/12, and the Fourier coefficients of the forecast are taken at these angles, Z<sub>j</sub> = ∑<sub>a</sub> Q(a)e<sup>ijϑ<sub>a</sub></sup>. Column centres are two cells apart, so E<sub>x</sub>(x + 2, a + 1) = E<sub>x</sub>(x, a). The function e<sub>j</sub>(x) = ∑<sub>a</sub> E<sub>x</sub>(x, a)e<sup>ijϑ<sub>a</sub></sup> then satisfies e<sub>j</sub>(x + 2) = e<sup>2πij/6</sup>e<sub>j</sub>(x), which places it in the span of the modes k with k ≡ j modulo 6. The emission is an even function of the angular distance θ<sub>x</sub> − ϑ<sub>a</sub>, and the half-cell offset of the columns gives e<sup>−6iϑ<sub>a</sub></sup> = −i for every column. The coefficient of e<sub>j</sub> at the mode j is therefore real and the coefficient at the mode j + 6 is imaginary. With the coefficients taken at 2πa/6 instead, every coefficient carries the phase e<sup>−ijπ/12</sup> and neither is real. Z<sub>j</sub> is thus a combination of M<sub>j</sub> and M<sub>j+6</sub> with weights that contain λ<sub>j</sub> and λ<sub>j+6</sub>, and the six column probabilities, five free values, are five real combinations of the eleven real coordinates of β. For the first harmonic the forecast moments one and two steps ahead are Z₁ = α₁M₁ + iα₇M₇ and Z₁′ = λ₁α₁M₁ + iλ₇α₇M₇, so M₁ = (Z₁′ − λ₇Z₁)/[α₁(λ₁ − λ₇)]. In the original environment α₁ = 0.76394 and α₇ = 0.001192, so Z₁/α₁ alone reconstructs M₁ with an absolute error of at most 0.00156. Appendix E.3 proves the count of coordinates that each prediction target identifies, and Appendix E.4 gives the bound for every environment.

## When a causal response implies a geometric match

Suppose (i) full mediation: p = F(z) for the harmonic concerned, on natural states and on patched ones; (ii) accuracy: F(z<sub>t</sub>) = Q(M₁(b<sub>t</sub>)) on natural histories, where Q is the filter's map from the first moment to that harmonic of the forecast; (iii) Q is a function of M₁ alone and has a differentiable inverse on its image; (iv) functional use in differential form with a fixed invertible linear Ω: dF<sub>z</sub> = dQ∘Ω, with dQ taken at Q⁻¹(F(z)), on a connected open set of plane coordinates that contains the natural ones and that F maps into the image of Q. Put Φ = Q⁻¹∘F. By (ii), Φ(z<sub>t</sub>) = M₁(b<sub>t</sub>). By (iv), dΦ = Ω on that set, so Φ(z) = Ωz + c and M₁(b<sub>t</sub>) = Ωz<sub>t</sub> + c. Since Ω is invertible, the constant is absorbed in the centre of the plane coordinates, and this is the geometric match. The statement is exact under its assumptions. In this task (iii) holds only approximately, since the harmonic also depends on M₇ through the alias term. A function can be close in value while its derivative is far off, so we state no approximate version. If (i) fails and F depends on z and on the rest w of the state, then Φ(z<sub>t</sub>, w<sub>t</sub>) = M₁(b<sub>t</sub>) and nothing forces the natural variation of r<sub>B</sub> to pass through z: ∂F/∂z can match the filter's radial response while w carries the certainty.

---

# Appendix E.2 Mathematical notes, continued

## Entropy under a change of logits

For p = softmax(ℓ) and H = −∑p log p, ∂H/∂ℓ<sub>j</sub> = −p<sub>j</sub>(log p<sub>j</sub> + H), so dH = −Cov<sub>p</sub>(log p, dℓ) = −Cov<sub>p</sub>(ℓ, dℓ). With the final normalisation, ℓ = W(γ ⊙ c(a))/σ(a) + Wb, where c centres a vector, σ is its root mean square and b is the offset of the normalisation. For a<sub>ε</sub> = a + εs, dℓ/dε = v − ρℓ<sub>c</sub> with v = W(γ ⊙ c(s))/σ, ℓ<sub>c</sub> = W(γ ⊙ c(a))/σ and ρ = d log σ/dε = ⟨c(a), c(s)⟩/(128σ²). A uniform scaling of all logits has dℓ = εℓ and dH = −ε Var<sub>p</sub>(ℓ), which is negative for ε > 0.

## The signed share of a projector

For readout matrix M, change κ of the filter's forecast and displacement Δy between the states of two histories, the share of a projector P is ψ<sub>P</sub> = E[κᵀMPΔy]/E[κᵀMΔy]. It is linear in P. For a resolution of the identity P<sub>S</sub> + P<sub>Γ</sub> + P<sub>rest</sub> = I the three shares sum to one, and any of them can be negative or exceed one. If P′ and P commute with P′P = P, then ψ<sub>P′</sub> = ψ<sub>P</sub> + ψ<sub>P′−P</sub> and the added term has no fixed sign. With J the projector onto the directions the readout cannot see, ψ<sub>P</sub> splits into a visible part from P(I − J) and a null-space part from PJ. The second vanishes when MPJ = 0, as for an orthogonal projector that commutes with J, and it can be nonzero for an oblique one.

## Order and additivity at first order

Write T = (1 − ε)I + εK and e<sub>i</sub> for the likelihood vector of observation i. At ε = 0 the posterior is proportional to π ⊙ ∏e<sub>i</sub> and does not depend on order. To first order in ε it gains the terms ∑<sub>τ</sub> [(π ⊙ ∏<sub>i≤τ</sub> e<sub>i</sub>)K] ⊙ ∏<sub>i>τ</sub> e<sub>i</sub>, one for each cut τ of the sequence, and each term depends on the order only through the set S<sub>τ</sub> of observations before the cut. Hence log q = log q⁰ + ε∑<sub>τ</sub> g<sub>τ</sub>(S<sub>τ</sub>) + O(ε²). If g<sub>τ</sub>(S) = ∑<sub>i∈S</sub> c<sub>τ</sub>(i), the sum equals ∑<sub>i</sub> ∑<sub>τ ≥ position of i</sub> c<sub>τ</sub>(i), a function of each item and its position. The additive family therefore captures the part of every cut term that is additive in set membership; its residual consists of interactions between members of a set and of terms of second order. The expansion points to a source of additivity. Whether this source dominates at the slow walk's ε = 1/6 remains unproved.

---

# Appendix E.3 What prediction targets identify

## Three prediction targets

Write O₁ = T<sub>x</sub>E<sub>x</sub>, a 12 × 6 matrix, so that the next-step column forecast is βO₁. The forecast of the single observation h steps ahead is βT<sub>x</sub><sup>h</sup>E<sub>x</sub>. The joint forecast of the columns of the next two observations is

<div dir="ltr" align="center">Q₁₂(a, a′) = P(Y<sub>t+1</sub> = a, Y<sub>t+2</sub> = a′ | h<sub>t</sub>) = ∑<sub>x,u,v</sub> β(x) T<sub>x</sub>(x,u) E<sub>x</sub>(u,a) T<sub>x</sub>(u,v) E<sub>x</sub>(v,a′) = (βO₂)(a, a′) ,</div>

with the 12 × 36 matrix O₂[x, (a, a′)] = ∑<sub>u,v</sub> T<sub>x</sub>(x,u)E<sub>x</sub>(u,a)T<sub>x</sub>(u,v)E<sub>x</sub>(v,a′). The formula needs two facts: the walk along the periodic axis is a Markov chain on its own, and the column of a symbol depends on the horizontal cell alone.

**Proposition.** Let the stay probability s lie strictly between 0 and 1, and let s and the emission width σ be algebraic numbers, as in the five environments. On differences of beliefs, a space of dimension eleven, O₁ has rank 5, the single-time forecasts of all horizons together have rank 9, and O₂ has rank 11. The joint forecast of two observations therefore determines β, and the twelve probabilities of ordered pairs of adjacent columns already suffice.

**Proof.** Put p = (1 − s)/4, so that T<sub>x</sub> = (1 − 2p)I + pA with A the adjacency matrix of the ring of twelve cells, and t = e<sup>−1/σ²</sup>. From every cell the six column centres lie at the distances r + ½ for r = 0, …, 5, each once. Hence E<sub>x</sub> = F/D, where D = ∑<sub>r</sub> t<sup>r(r+1)/2</sup> is the same for every cell and every entry of F is a power t<sup>r(r+1)/2</sup>. At t = 0, column a of F is the indicator of the cells 2a and 2a + 1 beside its centre. A minor of a matrix built from F and T<sub>x</sub> is a polynomial in t with algebraic coefficients. By the Hermite–Lindemann theorem t is transcendental, so a minor that is nonzero at t = 0 is nonzero at the actual width. T<sub>x</sub> is invertible, since its smallest eigenvalue is 1 − 4p = s. (i) One observation. F(0) has rank 6, so the matrix O₁ has rank 6, and rank 5 on differences. (ii) Single observations. The checkerboard v(x) = (−1)<sup>x</sup> and the vector w = (1, −1, −1, 1, …) of period four are odd under the reflection of the ring about any column centre. The emission is even under it, so v and w are orthogonal to every column of E<sub>x</sub>. Both are eigenvectors of T<sub>x</sub> and are therefore orthogonal to every column of T<sub>x</sub><sup>h</sup>E<sub>x</sub>, which bounds the rank by 10. Horizons one and two span the same space as [F, AF]. At t = 0 a vector u orthogonal to the columns of F has u<sub>2a</sub> = d<sub>a</sub> = −u<sub>2a+1</sub>, and its product with column a of AF is d<sub>a+1</sub> − d<sub>a−1</sub>. These products all vanish only on a space of dimension two. The rank is thus exactly 10, and 9 on differences. In moments, v reads M₆ and w reads one real combination of the two parts of M₃. (iii) Two observations. O₂ = T<sub>x</sub>B/D², where column (a, a′) of B is the entrywise product of F<sub>a</sub> and T<sub>x</sub>F<sub>a′</sub>. Take the twelve columns with a′ = a ± 1. At t = 0 the first symbol places the walker in cell 2a or 2a + 1. Only a step left from 2a reaches the cells of column a − 1, and only a step right from 2a + 1 reaches those of column a + 1. The twelve columns therefore form p times the identity matrix, whose determinant p¹² is positive. O₂ has rank 12, and rank 11 on differences. ∎

---

# Appendix E.4 What prediction targets identify: checks, conditioning and scope

The proof holds for a ring of 2m cells with m columns, m ≥ 3, where the three counts are m − 1, 2m − 1 − gcd(2, m) and 2m − 1; the replication package contains the note with this statement. The package also checks the steps of the proof and the ranks numerically in the five environments, and recovers 300 random beliefs per environment from their joint forecasts to 10⁻¹².

|Environment (emission width, stay probability)|Bound on the error of M₁ from the next observation|Coordinates identified: next observation, single future observations, joint forecast of two|Smallest singular value of O₂ on belief differences|Condition number|
| --- | --- | --- | --- | --- |
|Original (1.25, 0.20)|0.001560|5, 9 and 11 of 11|1.0 × 10⁻³|6.5 × 10²|
|Wider (1.75, 0.20)|0.000048|5, 9 and 11 of 11|1.5 × 10⁻⁵|3.3 × 10⁴|
|Slow walk (1.25, 0.83)|0.004972|5, 9 and 11 of 11|8.7 × 10⁻⁴|8.1 × 10²|
|Noisier (2.00, 0.20)|0.000147|5, 9 and 11 of 11|2.1 × 10⁻⁵|2.1 × 10⁴|
|Noisiest (2.50, 0.50)|0.001341|5, 9 and 11 of 11|8.5 × 10⁻⁵|4.1 × 10³|

> The second column is α₇/α₁, an absolute bound on |Z₁/α₁ − M₁|. It gives no uniform bound on the relative error or on the angle near M₁ = 0.

The identification is algebraic. An error δ in the joint forecast can move the reconstructed belief by up to δ divided by the smallest singular value, a factor of 10³ to 7 × 10⁴. The networks' one-step forecasts differ from the filter's by far more than these weights, so the result leaves open whether the hidden coordinates can be read from a trained network's predictions. The proposition concerns every belief on the twelve cells. The beliefs that histories can reach form a subset, on which the map stays one-to-one. It covers the marginal along the periodic axis only, and it says nothing about the 144-cell belief, the realised state or the topology of the world. That predictions of a suitable finite set of multi-step tests determine the state of a hidden Markov model is the basis of predictive state representations and observable operator models [12, 35, 36]. The difference between the single-time and the multi-time distributions of the output is treated in the reduction of hidden Markov models [37], and rank conditions on multi-step emission matrices are used in partially observable reinforcement learning [38]. Specific to this system are the exact counts and the explicit minor of adjacent pairs. We claim no priority for the general principle.

# References

<p dir="ltr">[1] Gornet, J. &amp; Thomson, M. (2024). <a href="https://doi.org/10.1038/s42256-024-00863-1">Automated construction of cognitive maps with visual predictive coding</a>. Nature Machine Intelligence.</p>

<p dir="ltr">[2] Gornet, J. A. (2026). <a href="https://thesis.caltech.edu/18870/">Predictive Coding for Cognitive Mapping</a>. Caltech doctoral thesis (degree year 2027), chs. 1–2.</p>

<p dir="ltr">[3] Dedieu, A. et al. (2024). <a href="https://proceedings.mlr.press/v235/dedieu24a.html">Learning Cognitive Maps from Transformer Representations for Efficient Planning in Partially Observed Environments</a>. ICML.</p>

<p dir="ltr">[4] Park, C. F. et al. (2025). <a href="https://openreview.net/forum?id=pXlmOmlHJZ">ICLR: In-Context Learning of Representations</a>. ICLR.</p>

<p dir="ltr">[5] Wurgaft, D. et al. (2026). <a href="https://arxiv.org/abs/2605.05115">Manifold Steering Reveals the Shared Geometry of Neural Network Representation and Behavior</a>. Preprint, arXiv:2605.05115; listed at ICML 2026.</p>

<p dir="ltr">[6] Brenner, S., Knösche, T. R. &amp; Scherf, N. (2026). <a href="https://arxiv.org/abs/2603.16689v3">Emergent World Models in Grid Walkers: An Exactly Solvable Case Study</a>. Preprint, arXiv:2603.16689v3, 8 December.</p>

<p dir="ltr">[7] Jerpelea, A. I. (2026). <a href="https://arxiv.org/abs/2608.26887">Planting a Latent Variable in Natural-Looking Text: a More Realistic Test of Belief States in LLMs and Their Link to Concept Geometry</a>. Preprint, arXiv:2608.26887.</p>

<p dir="ltr">[8] Shai, A. S. et al. (2024). <a href="https://proceedings.neurips.cc/paper_files/paper/2024/hash/8936fa1691764912d9519e1b5673ea66-Abstract-Conference.html">Transformers Represent Belief State Geometry in their Residual Stream</a>. NeurIPS.</p>

<p dir="ltr">[9] Piotrowski, M. et al. (2025). <a href="https://proceedings.mlr.press/v267/piotrowski25a.html">Constrained Belief Updates Explain Geometric Structures in Transformer Representations</a>. ICML.</p>

<p dir="ltr">[10] Karydas, D., Margaritis, D. &amp; Leligou, H. C. (2026). <a href="https://doi.org/10.3390/computers15110769">Context Sufficiency in Transformers: Information-Theoretic Limits, Native Functional Dependence, Representational Accessibility, and Predictive Readout</a>. Computers 15(11), 769.</p>

<p dir="ltr">[11] Balcells, D. et al. (2026). <a href="https://arxiv.org/abs/2609.17376v2">Large Language Models Develop Belief State Geometry In-Context</a>. Preprint, arXiv:2609.17376v2.</p>

<p dir="ltr">[12] Littman, M. L., Sutton, R. S. &amp; Singh, S. (2001). <a href="https://papers.nips.cc/paper_files/paper/2001/hash/1e4d36177d71bbb3558e43af9577d70e-Abstract.html">Predictive Representations of State</a>. NeurIPS.</p>

<p dir="ltr">[13] Sharan, V. et al. (2018). <a href="https://arxiv.org/abs/1612.02526">Prediction with a Short Memory</a>. STOC.</p>

<p dir="ltr">[14] de Silva, V., Morozov, D. &amp; Vejdemo-Johansson, M. (2011). <a href="https://doi.org/10.1007/s00454-011-9344-x">Persistent Cohomology and Circular Coordinates</a>. Discrete &amp; Computational Geometry 45, 737–759.</p>

<p dir="ltr">[15] Gardner, R. J. et al. (2022). <a href="https://doi.org/10.1038/s41586-021-04268-7">Toroidal topology of population activity in grid cells</a>. Nature 602, 123–128.</p>

<p dir="ltr">[16] Moisescu-Pareja, G. et al. (2026). <a href="https://proceedings.iclr.cc/paper_files/paper/2026/hash/011bc51517c79fe93db32623515d5049-Abstract-Conference.html">On The Geometry and Topology of Representations: the Manifolds of Modular Addition</a>. ICLR.</p>

<p dir="ltr">[17] Diaconis, P. (1989). <a href="https://www2.stat.duke.edu/~scs/Courses/Stat376/Papers/DiaconisSpectralRanked.pdf">A Generalization of Spectral Analysis with Application to Ranked Data</a>. Annals of Statistics 17(3).</p>

<p dir="ltr">[18] Yang, J. F., Sun, F. &amp; Xu, H. (2021). <a href="https://doi.org/10.1080/00401706.2020.1764394">A Component-Position Model, Analysis and Design for Order-of-Addition Experiments</a>. Technometrics 63(2), 212–224.</p>

<p dir="ltr">[19] Mee, R. W. (2020). <a href="https://www3.stat.sinica.edu.tw/statistica/oldpdf/A30n318.pdf">Order-of-Addition Modeling</a>. Statistica Sinica 30, 1543–1559.</p>

<p dir="ltr">[20] O’Connor, J. &amp; Andreas, J. (2021). <a href="https://aclanthology.org/2021.acl-long.70/">What Context Features Can Transformer Language Models Use?</a>. ACL-IJCNLP, 851–864.</p>

<p dir="ltr">[21] Lu, Y. et al. (2022). <a href="https://aclanthology.org/2022.acl-long.556/">Fantastically Ordered Prompts and Where to Find Them: Overcoming Few-Shot Prompt Order Sensitivity</a>. ACL, 8086–8098.</p>

<p dir="ltr">[22] Nanda, N. et al. (2023). <a href="https://arxiv.org/abs/2301.05217">Progress Measures for Grokking via Mechanistic Interpretability</a>. ICLR.</p>

<p dir="ltr">[23] Covert, I., Lundberg, S. M. &amp; Lee, S. I. (2020). <a href="https://papers.neurips.cc/paper_files/paper/2020/file/c7bf0b7c1a86d5eb3be2c722cf2cf746-Paper.pdf">Understanding Global Feature Contributions With Additive Importance Measures</a>. NeurIPS 33.</p>

<p dir="ltr">[24] Barber, D. &amp; Agakov, F. V. (2003). <a href="https://proceedings.neurips.cc/paper_files/paper/2003/file/a6ea8471c120fe8cc35a2954c9b9c595-Paper.pdf">The IM Algorithm: A Variational Approach to Information Maximization</a>. NeurIPS 16 (listed in the proceedings as Information Maximization in Noisy Channels: A Variational Approach).</p>

<p dir="ltr">[25] Hoeffding, W. (1963). <a href="https://doi.org/10.1080/01621459.1963.10500830">Probability Inequalities for Sums of Bounded Random Variables</a>. Journal of the American Statistical Association 58, 13–30.</p>

<p dir="ltr">[26] Lepori, M. A. et al. (2026). <a href="https://aclanthology.org/2026.acl-long.676/">Language Models Struggle to Use Representations Learned In-Context</a>. ACL.</p>

<p dir="ltr">[27] Matsutani, K. et al. (2026). <a href="https://arxiv.org/abs/2609.24352v2">Few-Shot Demonstrations Elicit the Use of In-Context World Representations in LLMs</a>. Preprint, arXiv:2609.24352v2.</p>

<p dir="ltr">[28] Shi, W. &amp; Cao, Y. (2025). <a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/5fff164c04811174e1836dc3e66c0aba-Abstract-Conference.html">Towards Understanding Transformers in Learning Random Walks</a>. NeurIPS.</p>

<p dir="ltr">[29] Vafa, K. et al. (2024). <a href="https://papers.nips.cc/paper_files/paper/2024/hash/2f6a6317bada76b26a4f61bb70a7db59-Abstract-Conference.html">Evaluating the World Model Implicit in a Generative Model</a>. NeurIPS 37.</p>

<p dir="ltr">[30] Csiszár, I. (1975). <a href="https://doi.org/10.1214/aop/1176996454">I-Divergence Geometry of Probability Distributions and Minimization Problems</a>. Annals of Probability 3(1), 146–158.</p>

<p dir="ltr">[31] Makelov, A., Lange, G., Geiger, A. &amp; Nanda, N. (2024). <a href="https://arxiv.org/abs/2311.17030">Is This the Subspace You Are Looking for? An Interpretability Illusion for Subspace Activation Patching</a>. ICLR.</p>

<p dir="ltr">[32] Geiger, A., Lu, H., Icard, T. &amp; Potts, C. (2021). <a href="https://papers.nips.cc/paper/2021/hash/4f5c422f4d49a5a807eda27434231040-Abstract.html">Causal Abstractions of Neural Networks</a>. NeurIPS 34.</p>

<p dir="ltr">[33] Mardia, K. V. &amp; Jupp, P. E. (2000). <a href="https://doi.org/10.1002/9780470316979">Directional Statistics</a>. Wiley, ISBN 978-0-471-95333-3.</p>

<p dir="ltr">[34] Engels, J. et al. (2025). <a href="https://arxiv.org/abs/2405.14860">Not All Language Model Features Are One-Dimensionally Linear</a>. ICLR.</p>

<p dir="ltr">[35] Jaeger, H. (2000). <a href="https://doi.org/10.1162/089976600300015411">Observable Operator Models for Discrete Stochastic Time Series</a>. Neural Computation 12(6), 1371–1398.</p>

<p dir="ltr">[36] Singh, S., James, M. R. &amp; Rudary, M. R. (2004). <a href="https://arxiv.org/abs/1207.4167">Predictive State Representations: A New Theory for Modeling Dynamical Systems</a>. UAI 2004.</p>

<p dir="ltr">[37] Grigoletto, T. &amp; Ticozzi, F. (2023). <a href="https://arxiv.org/abs/2208.05968">Algebraic Reduction of Hidden Markov Models</a>. IEEE Transactions on Automatic Control 68(12).</p>

<p dir="ltr">[38] Liu, Q., Chung, A., Szepesvári, C. &amp; Jin, C. (2022). <a href="https://proceedings.mlr.press/v178/liu22f.html">When Is Partially Observable Reinforcement Learning Not Scary?</a>. Proceedings of the 35th Conference on Learning Theory, PMLR 178, 5175–5220.</p>
