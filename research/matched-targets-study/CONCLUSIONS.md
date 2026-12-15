# When does the network learn the shape of the forecast, and when the shape of the world?

Progress relative to commit [bf83311](https://github.com/neria-baris/topo-pilot/tree/bf83311308960d8c5824611f1737832c3f8c308e), 15 December 2026. This is an English translation of the summary that came with the package, which was written in Hebrew. The Hebrew original is listed in `SHA256SUMS.txt` and is not part of this repository. The research question was left as it was defined: when does prediction from partial observations preserve or distort the topology of the hidden world, and when does the measured structure come only from the observations or from the target of prediction?

## Short conclusions

The forecast can fold twice without the full representation folding twice. Once the strength of the signal was matched, the forecasts moved consistently to period 2, but the geometry of the full representation did not. This narrows the scope of the earlier finding and does not contradict the earlier run.

Winding is not enough to show that a distortion is small. Every chain chosen in advance by the angle of the exact filter still went around once by the angle of the network, but none was short enough for a certificate. The exact filter did not pass this test either.

Sometimes the world cannot be identified even from optimal prediction. Two connected worlds, a torus and a Klein bottle, can induce the same process of observations. In the model built here one can quantify how the distinguishing information returns when the missing coordinate is revealed from time to time.

Even a joint bound on the representation and the decoder does not force a loop. For a Lipschitz path of forecasts, the new proof gives exact prediction and a uniformly bounded decoder with no Rips loops at any scale. When the path of forecasts goes around a circle, the encoding uses a discontinuity at the seam. This is why one has to check directly what happens between neighbouring points on the two sides of the seam.

## A. New experiment: frequency against the strength of the signal

Twenty-four small causal transformers were trained from scratch. Within each seed the arms on the cylinder received the same histories, the same initialization and the same order of batches. The mixture of harmonics in the target was varied, and the amplitude was calibrated on a separate sample so that the achievable gain over a uniform prediction was 0.015 or 0.030 nats. In the end series the values obtained were about 0.014989 to 0.015016 and 0.029978 to 0.030032. The calibration matches the mean achievable KL, not the difficulty of learning or the shape of the error on each history.

For each model two test panels were drawn, of 96 histories for each of the 12 columns. Period 2 means that the marked circuit of the world is twice a generator in the representation over the range of scales in question. The period was computed over the integers by Smith normal form on the 12 vectors of conditional means, and not by eye or by counting unmarked holes. W₂ is the width of the period 2 intervals relative to the diameter of the profile.

| Folded target | Share of the achievable gain reached by the network, median | W₂, exact filter | W₂, network forecast | W₂, full representation |
| --- | ---: | ---: | ---: | ---: |
| calibrated gain of 0.015 nats | 0.558 | 0.257 | 0.175 | 0.045 |
| calibrated gain of 0.030 nats | 0.626 | 0.257 | 0.189 | 0.097 |

All 12 forecasts of the folded targets showed a positive W₂, between 0.108 and 0.231. In the full representations the rule fixed in advance passed in 4 of the 12 comparisons of seed, panel and strength. The condition on fit, at least 50% of the gain over a uniform prediction, held in every end case; the failure was at the topological threshold of the full representation. For the period 1 target the median width W₁ was 0.493 and 0.513 respectively. None of the 24 measurements at the ends passed the test of a gain over all four controls, the exact forecast included. The square control, which artificially closes an arc that does not exist in the world, gave a median W₁ of 0.191 in the full representation. The three seeds are the training replicates, not 12 independent comparisons.

The intermediate mixtures show a state that is worth explaining. When three quarters of the amplitude of the target belong to the second harmonic, the median W₁ was 0.220 in the representation against 0.011 in the exact filter. This is not a move to period 2, and it is not evidence of further knowledge of the world: the output of the model also kept W₁ = 0.147, some of the controls already have a circle, and the use of the missing information was not tested. No continuous threshold was located with five mixtures. In some arms the topology of the means is not the same as the topology of the whole sample.

The architecture here is shallower, the signal weaker and the training shorter than in the original study. The run does not isolate which of these differences is responsible for the absence of the full fold. Matching the KL does not remove the difference in capacity between solving the first and the second harmonic: even the filter that uses only the last symbol reached about 0.77 of the gain for the first target and only about 0.35 for the second. This is a result on the scope of the finding, not a claim that no fold exists in other representations.

## B. The same chain before and after the representation

On the three public networks the 2,048 existing histories were used, in four panels. In each panel 12 histories were chosen by how close the angle of the exact forecast is to equally spaced angles, and the indices were saved before any activation was read. The largest step δ along this chain was then compared with the threshold r* of an angular jump of 120°.

| Space in which distance is measured | Winding 1 | r*/δ | Certified chains |
| --- | ---: | ---: | ---: |
| exact forecast | 4/4 | 0.763–0.793 | 0/4 |
| network forecast | 12/12 | 0.749–0.781 | 0/12 |
| representation after LayerNorm | 12/12 | 0.608–0.667 | 0/12 |

The earlier check, which allowed a chain to be searched for within the representation, found a certificate in 12 of 12. This is not a contradiction. That a short path exists does not mean that a path fixed by a physical variable or by a given quantity stays short. Here the histories were chosen by angle alone, so their forecasts may differ a great deal in other components, for example along the vertical axis. Since the exact filter also fails, the check cannot diagnose a distortion created by the network in particular. It must not be read as showing that the loop disappeared.

## C. Two new mathematical results

A torus and a Klein bottle that cannot be told apart from the observations. Two connected worlds were built that differ in how the seam is glued, with a similar walk on both. When only the horizontal coordinate is seen and the second coordinate is never seen, the laws of the observations are equal at every length. The integral homology differs: ℤ² for the torus and ℤ ⊕ ℤ/2 for the Klein bottle. Pairs of revelations on the two sides of an odd number of crossings of the seam are the condition under which the laws can separate.

If the hidden coordinate is revealed with probability p at each observation, then for a history of length L the total variation distance between the worlds is bounded above by the chance of two revelations with an odd number of crossings between them. For a single step, on a grid of side m, the distance is exactly 2(1 − gcd(m,2)/m)p²/(5m). For a window of fixed length L ≥ 2 the order in p is therefore quadratic and sharp. The checks used exact rational computation of the laws and a separate computation of the bound for 32 cases. For example, with m = 4, p = ½ and three steps the distance is 0.046, so even an optimal classifier identifies the world of a single history only 52.3% of the time in a balanced test. This is a statement about what is present in the data, not an experiment in which a network learned non-orientability.

A uniform bound on the decoder is not enough. Let ℓ(t) be a Lipschitz path of centred logits with constant L, and let s ≥ L be positive. Encode t and ℓ(t) together as (st, ℓ(t)) and then normalize by a factor common to the whole path. The farther apart two points are in the order of t, the larger their distance, in the following sense: in every ordered triple, the distance between the ends is larger than the other two distances. Hence in every Rips complex of a finite sample, removing the first vertex is a retraction if it has a neighbour, or it is an isolated component. This gives exact prediction without a loop, and compensating for the normalization in the output layer gives a uniform bound on the norm of the decoder. If the start and end of the path should be close in the world, as on a circle, the encoding breaks this closeness at the seam. The result does not claim that such an encoding exists for every world or that a given network learned it.

## What could be developed from here

The first next experiment would fix, through the exact filter, a short chain in the distance of the whole forecast rather than of the angle alone, and use the same chain at every point of training and across architectures with similar prediction errors. In parallel it would check the crossing of the seam explicitly and measure a decomposition of the path of the representation into the subspace read by the output layer and its complement. Such an experiment could tell a fold present only in the output from a fold also present outside the directions the output uses.

An independent direction would use the Klein bottle and the torus to test the power of discrimination, by keeping the law of the walk and the topology fixed and varying the revelations. One would fix in advance a regime with enough pairs of revelations across the seam, and then test an intervention that changes only the rule of reflection in the internal state and measure its contribution to prediction on the next winding. A positive or a negative result could then be interpreted relative to the information available in the experiment, and not only relative to the shape of an observed cloud.

`THEORY.md` contains the proofs and the relation to earlier work. `PROTOCOL.md` contains the criteria fixed before the runs; this is a local commitment and not an external registration. `fits/` and `report/` contain the weights, the metrics and the reproduced profile data. Nothing was written to the repository or uploaded elsewhere when the package was made, and there is no claim of priority or conclusion about language models.
