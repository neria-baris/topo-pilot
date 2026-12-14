# Open questions

[Programme](../README.md) · [Register of claims](claims.md)

The research pages end with the questions that belong to them. Here we gather the ones that connect several pages, in the order in which we would take them up.

## Mathematics

**The population limit of a certificate.** Every loop we certify lives in a finite sample. Let $B$ be the closure of the set of beliefs that the exact filter on the cylinder can reach, with the Hellinger metric. The question is whether $B$ carries a class in $`H_1`$ over a definite interval of scales, and whether the corresponding interval for the square is empty above some ratio. A positive answer would replace sample sizes by a statement about the world. See [certificates](02-certificates-for-loops.md).

**Noise loops.** We conjecture that the largest ratio of death to birth on $n$ beliefs of a world without a hole grows at most like $\log n$. For uniform samples in a cube the rate is known, and beliefs are neither uniform nor independent of the geometry of the filter.

**The criterion through the fundamental group.** On a punctured torus with labels on the seams, the order of events matters for prediction exactly when the holonomy at the puncture is nontrivial. One expects the general statement to be that a local system $`\pi_1\to G`$ is visible to counts exactly when it factors through $`H_1`$. It needs a proof on a general cell complex with a general sensor. See [holonomy](proofs/holonomy.md).

**The rate at which the filter forgets.** The exact filter on the cylinder forgets within about eight observations, far faster than the walk mixes. We have computed this numerically but have not proved a bound.

**Periods in higher rank.** For a world with several circles the period of a circuit becomes a lattice of periods. The two-band theorem should have an analogue for products of circles, where the forecast may fold some directions and leave others.

## Networks

**What selects the circle.** Exact prediction is compatible with a representation without loops, and the trained networks have one. One possible explanation is that gradient descent or the architecture favours small steps between nearby histories. The certificate turns this into a measurable quantity, the size of the steps $\delta$, and it has not been measured on the trained networks. See [page 1](01-circle-in-a-forecast.md) and [page 2](02-certificates-for-loops.md).

**The switch between one turn and two.** The theorem gives a threshold at $B^2=A^2/\sqrt3$ for the ideal forecast. Networks were trained only at the two ends. A family of mixed targets would show whether the period of the network switches at the same place.

**Features that homology cannot see.** For orientation, gluing and holonomy we know what an exact filter gains and from which history lengths. We do not know of a training setting in which a network reliably acquires any of them. See [page 3](03-beyond-homology.md).

**Certainty of the belief against certainty of the forecast.** On the usual task the two are nearly proportional along the first harmonic, so they cannot be separated. A task in which they move in opposite directions would decide what the radius of the loop stands for. One such task was [designed, and its exact part computed](order-study/NEXT_EXPERIMENT.md).

**Whether the past acts through the circle.** The angle depends on old observations, and the prediction uses the angle. That the old observations reach the prediction through the angle is the natural conclusion, and it has not been tested in one experiment.

## Scale

All networks here are small, and all worlds have at most a few hundred states. Nothing on these pages has been tested on a large language model, and we make no claim about one.
