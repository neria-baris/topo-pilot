# 2. Certificates for loops

[Programme](../README.md) · previous: [The circle in a forecast](01-circle-in-a-forecast.md) · next: [Beyond homology](03-beyond-homology.md)

Given a finite cloud of points, such as the internal states of a network on a thousand histories, we would like to say that it has a loop, how strong the loop is, and which circle it follows. Persistent homology answers the first two, but a bar does not say which circle the loop follows. A map to the circle does, but such a map can be defined on any cloud, whether or not it has a loop. We therefore look for a criterion that relates the map to a bar, and that a given map may fail to satisfy.

Persistent homology joins the points of a cloud whose distance is at most $r$ and lets $r$ grow. A loop is born at the scale at which a ring of points closes and dies at the scale at which the ring is filled. The interval between the two is its bar, and the ratio of death to birth says how robust the loop is.

Let $X$ be a finite metric space and $f$ any map from $X$ to the circle, for instance the direction in which a forecast points. Two numbers describe how well $f$ fits the cloud. The first, $`r^*`$, is the smallest distance between two points whose angles differ by at least $2\pi/3$, and it says when the map begins to jump. The second, $\delta$, is the largest step of a closed chain of points around which $f$ winds. We call $`\kappa=r^*/\delta`$ the certified ratio.

## What is proved

The proofs are in [Loop certificates and what they do not force](proofs/loop-certificates.md).

If $`\delta<r^*`$, the first persistent homology of $X$ contains a bar that covers the whole range from $\delta$ to $`r^*`$. The map $f$ need not be continuous, learned or optimal. The constant $2\pi/3$ cannot be improved, and the argument extends to several loops at once and to finite fields.

No map can certify a ratio above $\Pi(X)$, the largest ratio of death to birth among the bars of $X$. The ceiling is read off the barcode, with no search over maps, and so it gives a control that does not depend on the extent of a search.

Half of a certificate comes for free. In any network that ends in a linear map and a softmax, the direction of the prediction cannot jump between nearby states, with an explicit bound in terms of the output weights and of how far the prediction is from having no direction at all. If the prediction is also close to the exact forecast at every point of a chain, the two wind the same number of times along it. The other half, that the steps inside the representation are small, does not follow from accurate prediction, and would have to come from the architecture or the training procedure.

If beliefs can be read from a representation by a decoder that expands distances at most $M$ times, and the representation stretches steps at most $K$ times, then a loop of beliefs of ratio greater than $KM$ is also a loop of the representation.

## What was computed

With beliefs of the exact filter as the cloud, one map fixed in advance certifies a loop on the cylinder whose ratio exceeds the ceiling of the square at every sample size tried. No map on the square, however chosen, could have matched it.

![Certified ratio on the cylinder against the exact ceiling on the square for 500, 1,000 and 2,000 histories](figures/ceiling.svg)

| Histories | Ceiling on the square | Certified on the cylinder | Share of the cylinder's own ceiling |
| --- | --- | --- | --- |
| 500 | 1.93–2.32 | 3.08–3.22 | 0.94–0.96 |
| 1,000 | 2.24–2.33 | 4.44–4.67 | 0.93–0.99 |
| 2,000 | 2.45–2.59 | 5.24–5.67 | 0.82–0.94 |

The table also shows why the ceiling is needed. The square has no hole, yet its cloud contains genuine small loops of the sample, and a search over maps does certify ratios up to about 2.2 on it. A ratio above 1 therefore proves that the sample has a loop, but it is only weak evidence that the world has one.

The certificate counts loops as well. With 3,000 histories the rank of the winding numbers is 2 for a walk on a torus, 1 on the cylinder and 0 on the square. A rank of 0 is not a proof that there is no loop, since the method gives lower bounds only.

## Evidence

| Statement | Status | Where |
| --- | --- | --- |
| Certificate, ceiling, transfer, softmax bound | proved; elementary, not refereed, no claim of priority | [note](proofs/loop-certificates.md) |
| 92 certificates compared with directly computed barcodes, no violation | numerical check | [note](proofs/loop-certificates.md), last section |
| Cylinder above the square's ceiling | exact filter on finite samples, three per size | [`kappa_ceiling.py`](../tools/theory_exact/kappa_ceiling.py), [output](../docs/proposals/THEORY_OUTPUTS/kappa_ceiling_500_1000_2000.json) |
| Ranks 2, 1 and 0 | exact filter, one sample per world | [`theory_exact2.py`](../tools/theory_exact/theory_exact2.py), [output](../docs/proposals/THEORY_OUTPUTS/theory_exact2_results.json) |

The trained networks of the programme have not yet been scored with this certificate. Their loops were measured with persistent homology and with circular coordinates, as [page 4](04-learning-the-circle.md) describes.

## Connections and open questions

The two numbers in a certificate have different sources. The output layer bounds $`r^*`$ from below, and only the training or the architecture can make the steps $\delta$ small, so the question that [page 1](01-circle-in-a-forecast.md) and [page 4](04-learning-the-circle.md) leave open, what selects a circle, becomes in part a question about the size of steps. A certificate is a statement about homology, and the features on the [next page](03-beyond-homology.md) are outside its reach.

We conjecture that the ceiling of a world without a hole grows at most logarithmically in the number of histories, on the evidence of three sample sizes that cannot distinguish a logarithm from a small power. It is also open whether the best map always attains a fixed fraction of the ceiling. The converse construction attained 82–99% of it in our samples. Finally, one would like to know what becomes of the certificate in the limit of all histories, where the set of reachable beliefs replaces the sample.
