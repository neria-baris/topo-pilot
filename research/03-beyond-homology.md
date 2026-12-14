# 3. Beyond homology

[Programme](../README.md) · previous: [Certificates for loops](02-certificates-for-loops.md) · next: [Learning the circle](04-learning-the-circle.md)

## The question

It is natural to look first for the homology of the hidden surface in a representation. However, different worlds may have the same homology. A cylinder and a Möbius strip are one example. Another is a pair of copies of the same torus whose sensors are glued to them differently. We ask whether such differences leave a trace in the observations, how much history is needed to see it, and whether a network that only predicts the next symbol picks it up.

![The five hidden worlds, drawn as squares with their edges identified](figures/worlds.svg)

The three worlds on this page are small enough for the first question to be answered exactly. The second half of the page describes what trained networks did, where the answers are much less clear.

## Orientation

On a cylinder a walker who goes around returns to the row it left. On a Möbius strip it returns to the mirrored row. We put both worlds behind the same sensor, which reveals the row only in one column, far from the seam, and draw one of them at random for every history.

The orientation then enters the probability of a history only through readings of the row made after an odd number of crossings. Before the first such reading the two worlds give every history the same probability. Moreover, in the part of the grid where a decision is needed, the forecast of the next symbol is identical in the two worlds, and the forecast of the next two symbols is different. The size of the difference has a closed formula. One pair of histories has the same next-step forecast and the same beliefs within each world, yet assigns to the Möbius strip the probabilities $\frac14$ and $\frac34$.

Orientability is thus something that a predictor of one step can ignore at these histories and a predictor of two steps cannot. [Statements and proofs](proofs/orientation-and-gluing.md).

## Gluing

Take two identical tori, and look at the second through a sensor that has been sheared by a Dehn twist, $(x,y)\mapsto(x+y,y)$. The walker stays on the same torus throughout. Every symbol is equally likely on both, so one observation says nothing about which torus it is. The evidence is in the way consecutive observations fit together, and it accumulates slowly.

The unit of information is the nat, with natural logarithms.

| Symbols observed | 1 | 2 | 4 | 8 | 16 | 32 |
| --- | --- | --- | --- | --- | --- | --- |
| Information about the component, nats | 0 | 0.0021 | 0.0162 | 0.0676 | 0.1705 | 0.3252 |
| Accuracy of the exact filter | 0.500 | 0.524 | 0.567 | 0.639 | 0.730 | 0.830 |

The full history does better than the product of the evidence in four separate blocks of eight symbols, by 0.057 in accuracy, so multiplying the evidence of separate blocks loses part of it. [Details](proofs/orientation-and-gluing.md).

## Holonomy

In the third world the walker's position on a punctured torus is visible, and what is hidden is which of three sheets above the torus it stands on. Crossing one seam exchanges two sheets by a permutation $a$, crossing the other exchanges two sheets by $b$, and $a$ and $b$ do not commute. The sheet is shown only at one vertex.

![Crossing a then b ends on sheet 2, crossing b then a ends on sheet 1](figures/order.svg)

This is a flat $`S_3`$ local system, and prediction in it has an exact algebraic description. The following are equivalent for labels supported on the seams.

- The two labels commute.
- The local system has trivial holonomy around the puncture.
- The number of times each seam was crossed, in each direction, suffices for optimal prediction.

When the labels do not commute, the order of the crossings matters, and the effect has a sharp threshold. Call the last $k$ symbols a window of length $k$. No window of 7 symbols or fewer contains any information about order that bears on the next symbol, and a window of 8 does. Labels that fail to commute are not enough in themselves, since a change of gauge creates them from trivial ones. What counts is the holonomy around the missing face. One of the abelian comparison worlds has a cover with exactly the same Betti numbers as the non-abelian one, so homology of the cover does not detect the difference either. [Theorems and proofs](proofs/holonomy.md).

## What trained networks did

**Orientation was not learned.** Two networks trained on the first world, on losses that included two and three steps ahead, did not pass the criterion of learning that had been fixed. The criterion asked for a response of at least 0.30, with a lower bound of 0.15, at one kind of history, and for several further conditions. One network reached 0.39 and met this part, the other reached 0.26, and both failed further conditions. The study stopped there. The result concerns one training recipe, and a larger study of learnability was designed and not run.

**The use of order was weak, and one control network also responded.** Twelve networks were trained on the third world and its abelian controls, four seeds each. All four non-abelian networks responded to the order of crossings on natural histories, with a mean response of 0.061 on a scale where the exact filter scores 1 and a predictor that only counts scores 0. The study had asked for 0.25, and the responses of the control networks to the same histories were below 0.01. On histories designed so that only the order differs, one network trained on an abelian world also responded, with 0.209, although nothing in its world depends on order. The registered outcome is therefore inconclusive.

Two more networks of the same abelian world responded on a second family of designed histories, at −0.13 and −0.22, in the direction opposite to the non-abelian filter. The members of that family also differ in one visited vertex, so this need not be a response to order.

A second study asked why the first of these networks responded. Its response replicated at 0.207, and it did not change sign when the holonomy was reversed, as a response to holonomy should. It matched neither the non-abelian filter nor a simple error of counting, and remains unexplained. We take from it that a test on matched histories needs trained controls, and that the abelian networks cannot be assumed to behave like abelian filters.

## Evidence

| Statement | Status | Where |
| --- | --- | --- |
| Orientation enters through odd readings; formula for two steps | proved, and checked on all 37,190 histories up to length 8 | [note](proofs/orientation-and-gluing.md), [`tools/d1_seam/`](../tools/d1_seam/), [record](records/beyond_homology/orientation_oracle.json) |
| Information about the twist | exact for up to 4 symbols, sampled beyond | [`tools/x2a_stage0/`](../tools/x2a_stage0/), [record](records/beyond_homology/dehn_twist_oracle.json) |
| Order matters exactly when the holonomy is nontrivial; windows of 7 are blind | proved | [note](proofs/holonomy.md), [`tools/x6_stage0/`](../tools/x6_stage0/), [record](records/beyond_homology/holonomy_oracle.json) |
| Orientation not learned by one recipe | registered, stopped at the learning criterion | [`tools/d2a/`](../tools/d2a/), [record](records/learning/learnability.json) |
| Use of order by twelve networks | registered, inconclusive | [protocol](../tools/x6_stage1/PROTOCOL_X6S1_v1.md), [record](records/beyond_homology/holonomy_trained.json) |
| The responding control network | registered, unexplained | [protocol](../tools/x6zc/PROTOCOL_X6ZC_v1.md), [record](records/beyond_homology/holonomy_placebo_check.json) |

## Open questions

- Whether a network trained on the two tori represents the component, the twist, or neither. Only the exact filter was studied.
- Which training budget, loss or architecture makes orientation learnable. The design of that study is in the [diagnostic note](../docs/proposals/D2_LEARNABILITY_DIAGNOSTIC_V1.md).
- What the abelian network was responding to.
- The same questions on a Klein bottle, a projective plane, surfaces of higher genus and three-dimensional worlds, which were [planned](../docs/EXTENSIONS.md) and not run.
