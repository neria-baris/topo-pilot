# What does a loop reveal about a predictor?

*Uncertainty and the value of observation order in a hidden random walk on a cylinder*

## Abstract

A network trained to predict observations from a hidden walk may represent the underlying space, a distribution over the walker's location, or a smaller state sufficient for prediction. To distinguish these explanations, we compared transformer representations, an exact Bayesian filter, and next-step predictions. In a planned comparison of a cylinder and a square, training increased loop persistence more on the cylinder in all three replicates. An angle extracted from the loop tracked position along the periodic axis. The exact one-step prediction alone nearly determines the first circular moment of that position.

In a retrospective analysis of three fixed models trained on a slow walk, we decoded the entropy of the location posterior from the internal representation. Out-of-sample R² was approximately 0.68. Distances between posteriors and distances between Bayesian predictions had a rank correlation of 0.995. Even close geometric agreement with both targets therefore leaves open which quantity the network computes.

In a separate test designed before we sampled 2,048 new histories, we compared all 24 orderings of four observations. After removing additive item-by-position contributions, the networks reduced the squared error in reconstructing a specific circular residual by 2.28% to 2.71% relative to a zero prediction. Each network benefited from distinguishing the orders compared with averaging its own predictions. All three performed worse than a Bayesian predictor with the order withheld. In a further analysis, an additive approximation fitted to the filter's predictions within each group retained 99.44% of the filter's gain from order. A predictor can therefore exploit order with very little nonadditive structure in this task.

Separate studies in the same project, each fixed before its test histories were drawn, tested the internal circular coordinate directly. In three models from the original environment, exchanging a six-dimensional code tied to the loop carried about 85% of the response of the prediction to a shifted history. In three environments, including the slow walk, the coordinate carried information from before the last four observations. In a final study of nine models in three environments, also fixed in advance, scaling the radius of the loop, the length of the representation in the plane of the loop's first harmonic, by ten percent moved the prediction by at most 4% of the change in the exact filter's reference, against a required 10%, and the registered positive outcome was not met in any of six models. The sample did not permit a conclusion on whether the radius carries the filter's certainty. Whether the order residual passes through this code remains untested.

## Research question

A cylinder, a set of distributions over a cylinder, and a set of predictions can all exhibit circular structure for different reasons. We ask what prediction data alone can identify. The exact filter lets us quantify how similar the competing explanations are and assess when a comparison can distinguish them.

> Keywords   hidden Markov model · sequence prediction · persistent homology · posterior distribution · value of information

---

# What can we learn from the shape of a representation?

## Mapping an environment from prediction

Studies of visual prediction have shown how a sequence of observations can give rise to a spatial map of the environment [1,2]. Dedieu et al. constructed maps for planning from transformer representations in partially observed environments [3]. In experiments on graphs, Park et al. described how graph structure emerged in language model representations [4]. Other work directly examined prediction of walks on a circle with the current state observable [28].

Wurgaft et al. studied walks on a square grid and a cylinder. They fitted a surface to the representations and showed that interventions along it changed the output in a manner consistent with the spatial structure [5]. Each vertex had a unique label, and the fit used known coordinates and explicit periodic closure. Brenner et al. compared learned predictors with exact prediction rules on a lattice, including a setting in which a hidden arrangement of cells determined which moves were obscured [6]. Both studies intervened directly on internal representations. In modular addition, Moisescu-Pareja et al. used topology and geometry to compare learned algorithms across architectures [16].

In a closely related experiment, an eight-state ring Markov chain influenced text generation [7]. The geometry of the representation centroids reflected the order of the states. That study permuted the ring labels when evaluating agreement. We permute the observations in the input and evaluate the output for every ordering.

## From Bayesian filtering to measurable responses

Shai et al. found structure in transformer representations consistent with the posterior distribution over states of a hidden source [8]. Piotrowski et al. derived an approximate update in which the first attention layer sums corrections that depend on the symbol and its position, with further refinement of the representation downstream [9]. Our residual measure allows each symbol a free weight at each position. A residual of zero is consistent with a broad family of additive rules.

Karydas et al. distinguished the information available in a short window, the network's response, the decodable information, and predictive performance [10]. Other studies intervened in subspaces from which posteriors could be decoded [11] or showed that task conditions affect the ability to use structure learned in context [26,27]. These findings limit what comparisons of distances alone can establish.

## What we test

We compare two functions of the same input, a network and an exact filter, over all orderings of a short segment. For each function, we compute the residual after removing position effects and the predictive gain from making a separate prediction for each ordering. We also measure the loop and decode entropy on the same sample. We then report studies, fixed in advance, that read and exchanged the internal circular coordinate itself. A causal connection between the order residual and the internal loop remains an open question.

---

# Experimental system

## Walks on a cylinder and a square

The hidden state is a cell in a 12 × 12 grid. The cylinder is periodic along the horizontal axis, and the square has closed boundaries along both axes. At each step, the walker stays in place with probability s. Otherwise, it chooses one of four directions uniformly. An attempted move across a closed boundary leaves the walker in place. The initial distribution is uniform and stationary. In the baseline experiment s = 0.2, and in the slow walk s = 5/6.

Each of the 36 symbols has a fixed center. In the smooth condition the weight of a symbol decreases with distance from its center. For a symbol indexed by a,b in the range 0 to 5 and a hidden location u, we defined

<div dir="ltr" align="center">c<sub>ab</sub> = (½ + 2a, ½ + 2b) &nbsp;&nbsp;&nbsp; E(u, ab) ∝ exp[−dist(u, c<sub>ab</sub>)² / (2σ²)] .</div>

We use Euclidean distance with horizontal wraparound on the cylinder. For each cell, we normalize across symbols. The baseline emission width is σ = 1.25. Symbol labels were permuted before training. Only the investigator has access to the generative law, the location, and the map of symbol centers. A symbol alone leaves uncertainty about the cell that emitted it.

## Reference prediction and networks

Let T be the transition matrix and bᵢ the row vector of state probabilities after observation i. We first multiply the uniform prior by the likelihood of the first symbol and normalize. For a history of 32 symbols, subsequent updates and the prediction are given by

<div dir="ltr" align="center">b<sub>i</sub> ∝ (b<sub>i−1</sub> T) ⊙ E(:, w<sub>i</sub>) &nbsp;&nbsp;&nbsp;&nbsp; q<sub>32</sub> = b<sub>32</sub> T E .</div>

The forecast gives the full distribution of the next symbol, allowing us to compute expected loss without sampling a target symbol. The network is a causal transformer with four layers, four attention heads per layer, a model width of 128, and feed-forward layers of width 512. Each training run used 131,072 sequences of 33 observations and 5,000 steps with batches of 128. We took the primary representation measurement at observation position 32, after the last block and before the final normalization.

## Sets of evidence

|Status|Design|Quantity of interest|
| --- | --- | --- |
|Original design|Cylinder and square, 3 replicates, 8 groups of 512|Change in loop persistence with training|
|Retrospective analysis|4 environments, 3 models each, 3,072 sequences per environment|Value of past observations and cost of truncating the context|
|Prespecified new test|Slow walk, 3 existing models, 2,048 new sequences|Value of order and residual reconstruction|
|Prespecified internal studies|Original models and 12 new models in four environments, 3,072 or 4,096 new sequences per model|Use of the circle code by the prediction and dependence of the coordinate on older observations|
|Prespecified final study|Three environments, 9 existing models, 8,192 new sequences per environment|Response of the prediction to the radius of the loop, and certainty carried by that radius|

> Models in the same condition share the sequence groups. The new test uses previously trained models. Follow-up analyses on the same sequences include entropy decoding, loop measurement, and the full additive approximation. These analyses are descriptive and followed the order test.

---

# The loop and the information in the prediction

## The comparison specified in the original experiment

For each cloud of 512 representations, we built a Vietoris–Rips filtration from Euclidean distances. The loop score L is the length of the longest finite interval in one-dimensional persistent homology over the two-element field, divided by the 95th percentile of positive distances. For each group, we computed the difference between the training-induced change on the cylinder and the corresponding change on the square.

<div dir="ltr" align="center">D = (L<sub>cyl, final</sub> − L<sub>cyl, init</sub>) − (L<sub>sq, final</sub> − L<sub>sq, init</sub>) .</div>

|Training seed|Median D|Variability threshold|Positive groups|Median angular agreement|
| --- | --- | --- | --- | --- |
|1729|0.158|0.097|8 of 8|0.891|
|2718|0.176|0.084|8 of 8|0.892|
|3141|0.173|0.084|8 of 8|0.884|

> Each replicate required at least seven groups with positive D and a median above the threshold. For each combination of environment and training stage, we took the 95th percentile of the absolute differences between pairs of groups. The threshold is the largest of these four percentiles. Agreement between angle and position is measured up to rotation and reflection.

All three replicates met the descriptive rule. To extract an angle [14,15], we took the leading cocycle modulo 47 at mid-lifetime, lifted its coefficients to integers in [−23, 23], and verified zero sum around each triangle. In all 24 clouds its reduction modulo 2 differed from the leading modulo-2 representative by a coboundary, verified on every edge. This check is particularly important because 19 of the clouds had more than one loop at the same radius. Three clouds had two connected components, allowing an independent angular offset for each. The equivalence holds at the tested radius.

## Why the prediction itself reveals the direction

Let θ = 2π/12 and let g(w) be the complex unit vector at the angle of the symbol's horizontal center. Let Mⱼ denote the posterior expectation of exp(ijθX), where X is the current horizontal position. Shifting by two cells rotates Eg by 2θ. Hence only modes 1 and 7 of the 12 Fourier modes can occur. Reflection about the half-cell fixes the phases of the coefficients. Denote the coefficients after the transition by A and iB, with A and B real.

<div dir="ltr" align="center">λ<sub>j</sub> = 1 − (1 − s)(1 − cos(jθ))/2 &nbsp;&nbsp;&nbsp; z₁ = q<sub>32</sub> g = A M₁ + i B M₇ .</div>

In the original environment, A ≈ 0.76394 and |B| ≈ 0.001192. The vector error in reconstructing M₁ with z₁/A is therefore bounded by 0.00156. If we also know z₂, the corresponding moment of the marginal forecast two steps ahead, we can eliminate M₇ exactly and obtain

<div dir="ltr" align="center">M₁ = (z₂ − λ₇ z₁) / [A(λ₁ − λ₇)] .</div>

> This is a special case of using predictions to represent state [12]. The bound applies to a vector computed from the probabilities of the exact predictor. Its angle may be unstable near zero. Below, we use a different quantity, the harmonic of the log probabilities.

---

# How specific is the loop to the internal representation?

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

---

# When do older observations improve prediction?

## A retrospective analysis of four environments

Motivated by results on prediction with short memory [13], we compared each network with a Bayesian predictor that sees only the last eight symbols and starts from the stationary distribution. Let q₈ be its prediction and p the network's prediction. The mean loss difference is

<div dir="ltr" align="center">Δ₈ = 𝔼[ KL(q₃₂ ∥ q₈) − KL(q₃₂ ∥ p) ] .</div>

A positive difference means the network outperforms a predictor that knows the exact generative law and sees only the last eight symbols. Even a network that uses older observations beneficially can yield a negative difference if it makes other errors.

![history](history.svg)

> Figure 1. Predictive gain for each network relative to the eight-symbol filter, in thousandths of a nat per next symbol. Each point represents one model. Within a row, all three models were tested on the same 3,072 histories. The emission width and stay probability are shown beside each environment.

At emission width 1.25, slowing the walk increased the Bayesian cost of discarding older observations from 0.000253 to 0.010940 nats, approximately 43-fold. Network errors across the two conditions ranged from 0.00396 to 0.00436 nats. All three slow-walk networks outperformed the short-context filter. In the original environment, all three performed worse than the filter. Overall, six of the 12 networks outperformed it. The comparison uses separately trained models. We selected the window length retrospectively.

## Why a single memory measure can mislead

Let mₖ be the first circular moment after the last k observations. For any unit direction u based only on the last four observations, the expected contrast is C₄ = E[u·(m₃₂ − m₄)] = 0. Maximizing the measure aligns u with the difference between the moments. Minimizing directional error relative to the true location aligns it with m₃₂.

In the original environment, averaging the directions of the last eight symbols regardless of order and normalizing yielded a C₄ of 0.0273, compared with 0.00854 for the full Bayesian direction. Angular accuracy reversed the ranking, with expected cosines of 0.860 and 0.919, respectively. The reversal occurred in all four environments. The control uses the true map of symbol centers. A ratio of memory scores therefore does not estimate the corresponding ratio of angular accuracies.

---

# Testing order on new histories

## Permuting an internal segment while preserving its contents

We chose the slow walk after an earlier analysis of the exact filter in four environments. Its residual was relatively large and spread over more histories. After fixing the experimental conditions and before generating the new sample, we saved the plan, the code, and their hashes. We estimated measurement precision in advance using 256 older sequences. Checks against the available training, development, and test data and against a collection of 9,674,610 hashes found no overlap with any ordered sequence in the new sample. All three models received exactly the same new histories.

![design](design.svg)

> Figure 2. In each history, observations at positions 1–24 and 29–32 remain fixed. The example shows three of the 24 permutations of positions 25–28. Letters denote the four original observations. Two observations can contain the same symbol.

Permuting context is an established approach in language model evaluation [20,21]. Here we also have a ground-truth distribution for each ordering. For each model, we retained all 49,152 labeled permutations, comprising 24,976 distinct sequences. Within a group, each distinct sequence appears equally often. The unit of inference is the history. All four symbols were identical in 50 histories, and only 414 histories contained four distinct symbols.

## Removing symbol and position effects

For each permutation π, we computed a complex Fourier coefficient z of the log joint probabilities of the 36 symbols. Logits give the same coefficient because the values of g sum to zero. We built a matrix with 24 rows and 16 columns, each column indicating whether a given item occupies a given position.

<div dir="ltr" align="center">z<sub>π</sub> = (1/36) ∑<sub>w</sub> g(w) log p<sub>π</sub>(w) &nbsp;&nbsp;&nbsp; D<sub>π,(j,k)</sub> = 1{π(j) = k} .</div>

The row and column sums of each permutation matrix are fixed. The column space therefore has dimension 10, comprising a constant and nine independent contrasts. Removing the projection leaves 14 possible dimensions [17,18]. Within each group, we obtained residuals r for the network and t for the exact filter. The superscript ⁺ denotes the pseudoinverse. The projection weights every labeled permutation equally, including in histories where repeated symbols reduce the number of distinct orders.

<div dir="ltr" align="center">R = I₂₄ − DD<sup>+</sup> &nbsp;&nbsp;&nbsp; r = Rz<sub>model</sub> &nbsp;&nbsp;&nbsp; t = Rz<sub>Bayes</sub> .</div>

Free position weights can capture nonuniform memory decay. The residual captures any departure from this model, including effects of the relative order of two items [19]. A fourth-order interaction is unnecessary. A nonlinear readout of a simple sum can also produce a residual.

---

# Recovering the circular residual

## Primary decision statistic

For each history h, we defined a reference energy e and an improvement d over predicting a zero residual. We averaged the squared error uniformly over the 24 orders. For reporting, we divided the mean improvement by the mean energy. This avoids dividing by a potentially tiny energy for each history.

<div dir="ltr" align="center">e<sub>h</sub> = mean<sub>π</sub> |t<sub>hπ</sub>|² &nbsp;&nbsp;&nbsp; d<sub>h</sub> = e<sub>h</sub> − mean<sub>π</sub> |r<sub>hπ</sub> − t<sub>hπ</sub>|² &nbsp;&nbsp;&nbsp; S = d̄ / ē .</div>

A value of S = 1 indicates perfect agreement. Additive logits score zero. Doubling the reference residual also scores zero because the squared error from the amplitude mismatch equals the reference energy. Control checks reproduced these values. The decision required a positive one-sided lower bound on mean d for each model.

![skill](skill.svg)

> Figure 3. Fractional reduction in residual squared error. Lines show descriptive 95% percentile confidence intervals. The decision rule used one-sided bounds for mean d, with a tail probability of 0.05/3 per model.

We sampled 2,048 histories with replacement in each of 20,000 bootstrap replicates, using the same indices for all models. Mean d was 2.345, 1.988, and 2.361 in units of 10⁻⁷, in the model order shown in the figure. The corresponding lower bounds were 1.603, 1.324, and 1.570. All three were positive. The uncertainty applies to new histories conditional on the fixed models.

## Sensitivity checks and effect size

The 21 histories with the highest reference energy accounted for 15.75% of the total energy. Excluding them yielded S values of 2.60%, 2.17%, and 2.89%. All estimates remained positive when the logits were divided by temperatures of 0.8 and 1.25. In a further descriptive check, the residual accounted for 0.611% of the variation in the harmonic across orders for the filter and just 0.0089% to 0.0111% for the networks.

Amplitude rescaling alone offers limited improvement. Let ρ = ‖r‖/‖t‖ be the ratio of the norms over all histories and orders, and let c be the cosine of the angle between r and t under the real inner product. For any single real multiplier a,

<div dir="ltr" align="center">S(a) = 2aρc − a²ρ² = c² − (aρ − c)² .</div>

Even the best multiplier chosen on these data would achieve only 3.07% to 3.64%. This post hoc ceiling applies only to calibration by one scalar per model.

---

# The predictive benefit of order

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

# The value of order depends on the baseline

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

# What changes when the component is removed?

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

Removing the exact filter's own residual from its output cost an average of 0.00000491 nats in direct log score, about 1.24% of the ceiling. The change in order gain itself was 0.00000488 nats. For the networks, the mean KL(p ∥ b) between the original and edited outputs was just 2.35 to 3.22 in units of 10⁻⁸ nats. The removal experiment probes a very small perturbation. The ratio to the ceiling serves solely as a scale reference and leaves any decomposition of information into independent components unresolved. This edit acts on the output. Exchanges of an internal code are reported in a later section.

---

# How much order gain requires nonadditivity?

## Comparing forecasts in the same space under the same loss

S measures error in a harmonic of the joint symbol logits under uniform weights. G uses the horizontal distribution and the natural order probabilities. To determine how much of the value of order depends on departures from additivity, we added a post-review analysis in the same units as G. This analysis uses all of the filter's responses.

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

# The loop and uncertainty in the same histories

## Joint measurements after the order test

We returned to the three slow-walk models and the original histories in their naturally sampled order. We split the histories into four groups of 512 in sampling order and applied the same loop and angle extraction method to the final representation. The representatives over the two fields agreed at the measurement radius in all 12 point clouds. We used the same models and sequences as in the order test. Replicating the original contrast would require a square arm and a measurement at initialization.

|Model|Persistence L|Internal angle vs. Bayesian direction|Output angle vs. Bayesian direction|Correlation with posterior distances|Correlation with exact forecast distances|
| --- | --- | --- | --- | --- | --- |
|620611|0.412|0.974|0.9992|0.969|0.963|
|620612|0.404|0.974|0.9991|0.970|0.965|
|620613|0.419|0.976|0.9991|0.967|0.961|

> Medians over four groups. Here the reference is the direction of the filter's moment. The baseline experiment used the realized position. The direction of the last symbol scored 0.839. Correlations are Spearman correlations between representation distances and Hellinger distances. The pairwise distances are statistically dependent.

The median rank correlation between the two competing geometries, measured from posterior distances and exact forecast distances, was 0.9948. Under these conditions, the small difference between the correlation columns alone leaves the quantity computed by the network unidentified.

## Decoding uncertainty beyond direction

To probe a feature beyond angle, we computed the Shannon entropy of the posterior over 144 states for each history. The mean was 1.655 nats and the standard deviation was 0.155. We predicted entropy using Gaussian kernel ridge regression. In each round we fitted the decoder on three groups and predicted the fourth. We computed a pooled R² over all held-out predictions.

|Decoder input|Penalty 0.0001|Penalty 0.001|Penalty 0.01|
| --- | --- | --- | --- |
|Exact moment direction|−0.009|−0.006|−0.003|
|Last symbol|0.099|0.099|0.099|
|Network output distribution|0.618–0.623|0.592–0.600|0.531–0.546|
|Internal representation|0.665–0.667|0.679–0.684|0.657–0.664|
|Network output and representation|0.661–0.665|0.673–0.677|0.632–0.641|
|Exact Bayesian forecast|0.975|0.955|0.828|
|Bayesian forecast and representation|0.979–0.980|0.949–0.952|0.785–0.791|

> Ranges are across models. We used Euclidean distance on representations and square roots of probabilities for output distributions. To construct the kernel, we divided each squared distance by its median in the fitting data, averaged over inputs, and exponentiated minus one-half of the result. We added the penalty coefficients to the kernel matrix diagonal. Adding the representation to the network output improves decoding within this decoder family. The sign of the change from adding the representation to the exact forecast depends on the regularization.

---

# Does the prediction use the internal circle code?

## Studies fixed before their test histories were drawn

The analyses above use outputs, distances and decoders. Further studies in the same project tested the internal circular coordinate directly. Each fixed its plan, code, thresholds and decision rule before its test histories were drawn, kept a validation sample sealed until its outcome was recorded, and ran once. They are separate from the order test. We report their registered outcomes together with their registered limits. In these studies the circular coordinate is constructed from the loop of a reference cloud of 512 representations by a frozen rule and is then extended to new histories.

## Exchanging the circle code

The first study used three models trained in the original cylinder environment with seeds 1729, 2718 and 3141. For each history, it built a second history in which observations 1 to 31 are shifted by two cells along the periodic axis and the last observation is kept. The circle code is a six-dimensional linear code fitted to harmonics 1 to 3 of the circular coordinate, in the output of the final normalization at position 32, with nuisance directions excluded. The study set these six coordinates to their values under the second history and held every other coordinate fixed.

|Model|Share of the response carried by the code|Lower bound for the margin over one half (nats)|Response relative to the exact filter|
| --- | --- | --- | --- |
|1729|0.851|0.354|0.947|
|2718|0.854|0.363|0.959|
|3141|0.856|0.363|0.956|

> The response is the change in the prediction between the two histories, measured along the change in the exact filter's prediction. The share is the mean response after exchanging only the code, divided by the mean response after exchanging the whole state. The rule required a one-sided lower bound above one half in at least two models. The test used 4,096 new histories per model. A random six-dimensional subspace has an expected share of 6/127. Sampled random subspaces gave 0.03 to 0.12.

All three models met the rule, and a placebo that shifts the history along the non-periodic axis passed. The registered outcome is that the code is used. More than half of the response to a shifted history passes through six coordinates tied to the loop. A code fitted to the exact filter's own direction gave shares of 0.87 to 0.88. A secondary exchange one block earlier gave 0.84 to 0.85 of the effect of exchanging the whole state at that site, where the residual connection carries part of every effect.

## Limits of this outcome

The final normalization feeds the linear readout directly, and the plan stated this outcome as its expectation. The outcome concerns one linear code at position 32 in the original environment. It leaves open the use of circular information in other directions and encodings, whether the code is necessary, and other positions. The study did not include the slow-walk models of the order test, and it did not measure the order residual.

---

# Does the circular coordinate carry older observations?

## The same question in five environments

Three studies asked whether the circular coordinate is a function of the last four observations alone. They measured it at the site used throughout this article, position 32 after the last block. On new histories, each study estimated the covariance between the coordinate and the part of the exact filter's direction that the last four observations leave unexplained. The rule required a one-sided lower bound above a margin of 0.01 in every model of an environment.

|Environment (emission width, stay probability)|Models|Registered outcome|Share of the exact filter's value|
| --- | --- | --- | --- |
|Original (1.25, 0.20)|1729, 2718, 3141|Below the margin in 3 of 3|0.83 to 0.95|
|Wider (1.75, 0.20)|620301–620303|Above the margin in 3 of 3|0.89 to 0.93|
|Slow walk (1.25, 0.83)|620611–620613|Above the margin in 3 of 3|mean 0.95|
|Noisier (2.00, 0.20)|620621–620623|Above the margin in 3 of 3|mean 0.91|
|Noisiest (2.50, 0.50)|620631–620633|No outcome|Coordinate unavailable for one model|

> Each model was tested on 3,072 new histories. The models in the last four rows were newly trained for these studies. The three slow-walk models are the ones used in the order test. In the original environment the exact filter's own value is 0.00854, below the margin, so the outcome there reflects the small size of the quantity. In the noisiest environment all three models learned the task, but the frozen construction gave no valid coordinate for one of them. Neither case shows that the information is absent.

## What these outcomes support

In three environments the coordinate carries information from before the last four observations, aligned with what the exact filter retains. In the slow-walk and noisier environments, registered one-sided bounds show that each model captured at least half of the filter's value. The slow-walk result concerns the same three models and the same site as the order test and the entropy decoding above.

These studies read the coordinate and did not intervene on it. The plan licensed no claim across environments, because that claim required an outcome in every environment tested. The outcomes leave open other positions and layers, other encodings, and the two environments without a positive outcome.

---

# Does the radius of the loop change the prediction?

## A final study fixed in advance

The last study in the project used nine of the models above, three each from the wider, slow-walk and noisier environments, and 8,192 new histories per environment. It fitted a two-dimensional plane to the first harmonic of the circular coordinate at position 32 after the last block. The angle of a representation in this plane is its phase, and its length in the plane is the radius under test. The plane is fitted at a different site from the six-dimensional code of the exchange study. The reference for certainty is the length of the exact filter's first circular moment along the periodic axis, |M₁|.

The plan fixed the margins, simultaneous 95% intervals over all 252 statistics from 20,000 bootstrap draws, and a rule on statistical power. The rule was applied to a sealed validation sample before the test histories were drawn. It permitted conclusions for two families of statistics only: the intervention on the radius in the wider and noisier environments, and third-harmonic content in the noisier environment. The other statistics are reported with their intervals and without a conclusion. The study ran once, as fixed.

## Scaling the radius

The intervention multiplied the two plane coordinates by 1.1 and by 0.9, with the phase and every other coordinate held fixed. The reference was computed from the exact filter alone. Its posterior was changed as little as possible so that its first circular moment was scaled by the same factors, and the changed posteriors were carried to predictions. The response is the difference between the model's two predictions, measured along the difference between the two reference predictions, as a fraction of the size of that reference difference.

|Model|Environment|Response|Simultaneous interval|Largest of 32 random planes|Most likely symbol retained|
| --- | --- | --- | --- | --- | --- |
|620301|Wider|−0.009|−0.013 to −0.005|0.017|0.93|
|620302|Wider|0.028|0.024 to 0.032|0.012|0.95|
|620303|Wider|0.038|0.035 to 0.042|0.014|0.94|
|620621|Noisier|0.021|0.014 to 0.028|0.036|0.90|
|620622|Noisier|0.021|0.016 to 0.025|0.026|0.93|
|620623|Noisier|0.001|−0.004 to 0.005|0.010|0.95|

> A response of 1 would equal the reference change. The rule required a lower bound above 0.10, a response above every one of 32 random planes scaled by the same amount, the registered ordering of prediction entropies in more than half of the histories, and the most likely symbol retained in more than 0.90 of them. The entropy ordering held in more than 99.9% of histories in every model, including the model with a negative response. The plan had noted that scaling a plane aligned with the readout can sharpen predictions mechanically.

The registered positive outcome was not met in any of the six models. Four responses are positive and small, one is negative, and one cannot be distinguished from zero. In four models the largest random plane exceeds the lower bound of the response. The plan registered no outcome of absence, so the result is that the required response was not shown. These statements apply only to histories that met eligibility conditions fixed by the exact filter, 78.4% of histories in the wider environment and 99.0% in the noisier one. No effect is established on excluded histories. In the slow-walk environment no history was eligible, so the three models of the order test have no intervention result.

---

# Does the radius of the loop carry certainty?

## Numbers reported without a conclusion

The primary statistic asks how much of the variance of the filter's certainty the radius explains beyond a set of alternatives fixed in advance: the phase, the identity of the last symbol, symbol frequencies and recencies, four norms of the activation, and the time since the observed symbols last crossed the seam of the periodic axis. All predictors were fitted on separate calibration histories.

|Environment|Models|Certainty variance added by the radius beyond the phase|Added beyond all registered alternatives|Share of the radius predicted by activation norms|
| --- | --- | --- | --- | --- |
|Wider|620301–620303|0.29 to 0.35|0.06 to 0.10|0.92 to 0.94|
|Slow walk|620611–620613|0.03 to 0.04|0.00 to 0.01|0.93 to 0.97|
|Noisier|620621–620623|0.47 to 0.55|0.04 to 0.08|0.90 to 0.93|

> Ranges of point estimates across the three models. The validation sample showed in advance that 8,192 histories would not give these statistics the registered precision. The plan therefore permits no conclusion from them in any environment, in either direction. In five of the six models from the wider and noisier environments the simultaneous lower bound of the fourth column is above the margin of 0.01. In the sixth it is 0.0099.

The radius is itself 90% to 97% predictable from four norms of the activation. In the slow walk, a variant of the statistic that controls only for the norm outside the plane gives 0.18 to 0.20, while the registered statistic is about zero. On planted targets that variant reported a finding when only the overall size of the activation carried the target, so it cannot separate the radius from overall size. These numbers do not show that the radius carries no certainty information, and they do not show that it is only a by-product of activation size.

One fixed linear map from the plane reproduced the filter's first circular moment with an error of 3% to 9% of its variance in all nine models. This is also reported without a conclusion.

## Third harmonic and the entropy decoding

In the noisier environment the plan permitted a conclusion on third-harmonic content. Beyond a strong baseline built from the first moment, the activation outside the plane added 0.006 to 0.010 of the variance of the belief's third harmonic. The increments are positive in all three models and do not reach the margin of 0.01. In two models the interval extends above the margin, so their size is unresolved. The plane itself added less than 0.001.

For the three slow-walk models, the entropy decoding above showed that the representation as a whole makes uncertainty accessible. In the same models the point estimates of the final study put very little of the filter's certainty in the radius once activation norms are included, and the activation outside the plane adds 0.03 to 0.05 beyond it. The two analyses differ in target, sample and decoder, and neither supports a conclusion about where uncertainty is stored.

---

# What the results establish and what remains open

## Spatial structure

In the baseline condition, training increased the persistence contrast between the cylinder and the square, and the extracted angle tracked the periodic axis. In the slow-walk condition, an internal direction also aligned with the filter's direction on the histories used in the order test. Whether the full internal space is topologically equivalent to a cylinder remains open. Switching between the cylinder and the square changes both the transition matrix and emission distances, leaving their individual contributions unresolved.

In a control condition that reassigned emissions to cells while preserving the cloud of emission distributions, the decision criterion failed. Even the exact posteriors then failed to reliably distinguish the environments. The control therefore provides only a one-sided test. A separate analysis rejected the original timing hypothesis. The raw loop score had already risen at step 50, before the history-use threshold was crossed at step 100.

## Representation of uncertainty

In the slow-walk condition, a decoder that predicted position entropy from the representation outperformed decoders based on the moment direction alone or on the network output. The representation thus makes information about the spread of the distribution accessible. Entropy captures only one aspect of the distribution's shape, and an advantage for a particular decoder may also reflect differences in coordinates. The final study tested one candidate carrier of uncertainty, the radius of the loop. Scaling the radius did not produce the registered response in any of six models, and the sample permitted no conclusion on whether the radius carries certainty. Whether the network uses an estimate of uncertainty to make its forecast remains open.

## What suffices for prediction

A network can benefit from distinguishing orders relative to its own mixture and still perform worse than a stronger predictor that ignores order. The additive fit shows that optimal prediction depends on order in a nearly additive way within the groups examined. A network with additive memory and a nonlinear readout can nevertheless produce a residual. Even squaring a sum produces products of its terms. The residual test identifies agreement in the output response and leaves the internal updating mechanism unresolved. The exchange study shows that the prediction uses a linear code tied to the loop in the original environment. It did not measure the order residual, so the two findings are not yet connected.

To determine what the network retains beyond what it needs for prediction, we need pairs of realizable histories that yield identical forecasts and different posteriors. Ideally, the distinction required by the prediction task would be varied under controlled conditions to see whether the internal coordinate changes as well. Distinctions based on possible continuations have been studied in other settings [6,29]. Such a test should distinguish information that can be decoded from information that changes the output under intervention. The studies of the circular coordinate make this distinction for one code. The test with matched forecasts has not been run.

---

# Validity and reproducibility

## Levels of evidence

|Component|Prespecified elements|Scope of inference|
| --- | --- | --- |
|Cylinder–square comparison|Sign rule and envelope for between-group variability|Consistency across three replicates, with a descriptive decision rule and uncalibrated error rate|
|Residual score in the order experiment|Environment, sample size, window, score definition, and decision rule, all set before generating the histories|Inference on new histories in the same environment for the three fixed models|
|Order gain and harmonic removal|Secondary measures in the same plan|Output intervention only, with equivalence untested|
|Loop measurement on the same sample, entropy decoding, and full log-loss projection|Analyses added after the results were available|Diagnosis on a reused sample, requiring independent confirmation|
|Exchange of the circle code|Plan, code, thresholds and decision rule fixed before the test histories were drawn|Three fixed models in the original environment, one linear code at one position|
|Dependence of the coordinate on older observations|Same, with one fixed construction of the coordinate in every environment|Each environment separately, with no claim across environments|
|Radius of the loop|Same, with margins, simultaneous intervals and a power rule applied to a sealed validation sample|Intervention on eligible histories in two environments and third harmonic in one. The other statistics carry no conclusion|

The order experiment was registered through a local commitment with hashes of the code and plan. The record has local provenance only and lacks an external timestamp. The slow walk was selected after checks on earlier data. A noisier condition in a previous study failed to validate the coordinate, leaving its validity across environments unestablished. The comparison with an eight-symbol window and the calculation at two forecast horizons were also post hoc. The internal studies were registered in the same local way. Their test histories were checked against a registry of earlier histories, and their plans fixed in advance what each outcome would and would not establish.

---

# Reproduction and conclusion

## What can be reproduced

The companion package includes synthetic histories, symbol mappings, three sets of numerical weights, forecasts, an independent implementation of the filter, and checks of two algorithms for computing the projection. It supports reproduction from the weights of all 147,456 forecasts and the analyses on the same models, including the loop test and entropy decoding. Our CPU check reproduced the stored logits exactly.

This reproduction starts from existing weights. Some historical comparisons require the original experiment archives. All 307 shared artifacts matched in the historical reproduction attempt, but a missing timing record caused it to fail the formal reproduction criterion. The original verdict stands. The files and replay instructions accompany this manuscript in the research/order-study directory. The internal studies are reported from the project's accepted records. Their code, histories and records are outside this package.

## Conclusion

This system provides evidence of a spatially aligned loop and accessible information about uncertainty. The close agreement between forecast and posterior geometries makes it difficult to determine which geometry organizes the representation. Even when an order residual that agrees with the filter is isolated, its direct contribution to prediction remains unresolved. The internal studies add two findings with fixed rules. In the original environment the prediction uses a linear code tied to the loop. In three environments the loop's coordinate depends on observations older than the last four. Scaling the radius of the loop by ten percent did not produce the registered response, and whether the radius carries certainty is unresolved.

# References

<p dir="ltr">[1] Gornet, J. &amp; Thomson, M. (2024). <a href="https://doi.org/10.1038/s42256-024-00863-1">Automated construction of cognitive maps with visual predictive coding</a>. Nature Machine Intelligence.</p>

<p dir="ltr">[2] Gornet, J. A. (2026). <a href="https://thesis.caltech.edu/18870/">Predictive Coding for Cognitive Mapping</a>. Caltech doctoral thesis, chs. 1–2.</p>

<p dir="ltr">[3] Dedieu, A. et al. (2024). <a href="https://proceedings.mlr.press/v235/dedieu24a.html">Learning Cognitive Maps from Transformer Representations for Efficient Planning in Partially Observed Environments</a>. ICML.</p>

<p dir="ltr">[4] Park, C. F. et al. (2025). <a href="https://openreview.net/forum?id=pXlmOmlHJZ">ICLR: In-Context Learning of Representations</a>. ICLR.</p>

<p dir="ltr">[5] Wurgaft, D. et al. (2026). <a href="https://proceedings.colm.cc/paper_files/paper/2026/file/93fb5bb46b21cf25bdbce670587d4dd6-Paper-Conference.pdf">Manifold Steering Reveals the Shared Geometry of Neural Network Representation and Behavior</a>. COLM, Apps. F.3 and H.2.</p>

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

<p dir="ltr">[16] Moisescu-Pareja, G. et al. (2026). <a href="https://proceedings.iclr.cc/paper_files/paper/2026/hash/011bc51517c79fe93db32623515d5049-Abstract-Conference.html">On the Geometry and Topology of Representations: the Manifolds of Modular Addition</a>. ICLR.</p>

<p dir="ltr">[17] Diaconis, P. (1989). <a href="https://www2.stat.duke.edu/~scs/Courses/Stat376/Papers/DiaconisSpectralRanked.pdf">A Generalization of Spectral Analysis with Application to Ranked Data</a>. Annals of Statistics 17(3).</p>

<p dir="ltr">[18] Yang, J. F., Sun, F. &amp; Xu, H. (2021). <a href="https://doi.org/10.1080/00401706.2020.1764394">A Component-Position Model, Analysis and Design for Order-of-Addition Experiments</a>. Technometrics 63(2), 212–224.</p>

<p dir="ltr">[19] Mee, R. W. (2020). <a href="https://www3.stat.sinica.edu.tw/statistica/oldpdf/A30n318.pdf">Order-of-Addition Modeling</a>. Statistica Sinica 30, 1543–1559.</p>

<p dir="ltr">[20] O’Connor, J. &amp; Andreas, J. (2021). <a href="https://aclanthology.org/2021.acl-long.70/">What Context Features Can Transformer Language Models Use?</a>. ACL-IJCNLP, 851–864.</p>

<p dir="ltr">[21] Lu, Y. et al. (2022). <a href="https://aclanthology.org/2022.acl-long.556/">Fantastically Ordered Prompts and Where to Find Them: Overcoming Few-Shot Prompt Order Sensitivity</a>. ACL, 8086–8098.</p>

<p dir="ltr">[22] Nanda, N. et al. (2023). <a href="https://arxiv.org/abs/2301.05217">Progress Measures for Grokking via Mechanistic Interpretability</a>. ICLR.</p>

<p dir="ltr">[23] Covert, I., Lundberg, S. M. &amp; Lee, S. I. (2020). <a href="https://papers.neurips.cc/paper_files/paper/2020/file/c7bf0b7c1a86d5eb3be2c722cf2cf746-Paper.pdf">Understanding Global Feature Contributions With Additive Importance Measures</a>. NeurIPS 33.</p>

<p dir="ltr">[24] Barber, D. &amp; Agakov, F. V. (2003). <a href="https://proceedings.neurips.cc/paper_files/paper/2003/file/a6ea8471c120fe8cc35a2954c9b9c595-Paper.pdf">The IM Algorithm: A Variational Approach to Information Maximization</a>. NeurIPS 16.</p>

<p dir="ltr">[25] Hoeffding, W. (1963). <a href="https://doi.org/10.1080/01621459.1963.10500830">Probability Inequalities for Sums of Bounded Random Variables</a>. Journal of the American Statistical Association 58, 13–30.</p>

<p dir="ltr">[26] Lepori, M. A. et al. (2026). <a href="https://aclanthology.org/2026.acl-long.676/">Language Models Struggle to Use Representations Learned In-Context</a>. ACL.</p>

<p dir="ltr">[27] Matsutani, K. et al. (2026). <a href="https://arxiv.org/abs/2609.24352v2">Few-Shot Demonstrations Elicit the Use of In-Context World Representations in LLMs</a>. Preprint, arXiv:2609.24352v2.</p>

<p dir="ltr">[28] Shi, W. &amp; Cao, Y. (2025). <a href="https://proceedings.neurips.cc/paper_files/paper/2025/hash/5fff164c04811174e1836dc3e66c0aba-Abstract-Conference.html">Towards Understanding Transformers in Learning Random Walks</a>. NeurIPS.</p>

<p dir="ltr">[29] Vafa, K. et al. (2024). <a href="https://papers.nips.cc/paper_files/paper/2024/hash/2f6a6317bada76b26a4f61bb70a7db59-Abstract-Conference.html">Evaluating the World Model Implicit in a Generative Model</a>. NeurIPS 37.</p>

<p dir="ltr">[30] Csiszár, I. (1975). <a href="https://doi.org/10.1214/aop/1176996454">I-Divergence Geometry of Probability Distributions and Minimization Problems</a>. Annals of Probability 3(1), 146–158.</p>
