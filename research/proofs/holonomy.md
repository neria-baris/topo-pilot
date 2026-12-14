# Holonomy and the order of events

This note gives the definitions, theorems and proofs behind the third world of [Beyond homology](../03-beyond-homology.md). They concern the process and its exact filter. The results about trained networks are on that page.

## The process

Take the torus $`\mathbb Z_4^2`$ as a square complex with 16 vertices, 32 edges and 16 faces, and call the vertex $`a_\star=(2,2)`$ the *anchor*. Removing the face $`f_\star`$ at the corner where the two seams meet gives a punctured torus $T^\circ$ with Betti numbers $(1,2,0)$. A walker stays put or moves to one of its four neighbours, each with probability $\frac15$, and at every step it emits the name of the vertex it stands on. The base position is therefore fully visible.

Above each vertex lie three sheets $`\{0,1,2\}`$, and the walker carries a hidden sheet. An edge acts on the sheet by a permutation in $`S_3`$. Every interior edge acts by the identity, the edges that cross the $x$ seam act by $`g_x`$ and those that cross the $y$ seam by $`g_y`$, with the inverse in the opposite direction. After each step, independently, the sheet is also redrawn uniformly with probability $\eta=\frac1{50}$. Only at the anchor is the sheet visible, where the walker emits a *cue* that names it.

We compare four choices of labels, with $`a=(0\,1)`$ and $`b=(1\,2)`$, so that $c=a\circ b$ is a 3-cycle.

| Labels $`(g_x,g_y)`$ | Product of labels around $`f_\star`$ | Betti numbers of the three-sheeted cover | Covering surface |
| --- | --- | --- | --- |
| $(a,b)$, non-abelian | 3-cycle | $(1,4,0)$ | connected, genus 2, one boundary circle |
| $(c,c)$ | identity | $(1,4,0)$ | connected, genus 1, three boundary circles |
| $(a,a)$ | identity | $(2,5,0)$ | two components |
| $(e,e)$ | identity | $(3,6,0)$ | three components |

The labels form a flat $`S_3`$ local system on $T^\circ$, since their product around each of the 15 remaining faces is the identity. The covers of the first two rows have the same Betti numbers, and homology cannot distinguish them.

For a history whose last cue, with value $y$, was seen $n$ steps ago, let $\gamma$ be the path since that cue and $`\rho(\gamma)=g_{e_n}\circ\dots\circ g_{e_1}`$ its holonomy. The *counts* of $\gamma$ are the four numbers of crossings of each seam in each direction.

## Theorem 1 (the exact predictor)

Write $`\lambda_n=(49/50)^n`$. After a cue the posterior of the sheet is

```math
\lambda_n\,\delta_{\rho(\gamma)(y)}+(1-\lambda_n)\,\mathrm{uniform},
```

and the forecast of the next symbol depends on it only when the walker stands at the anchor or next to it, where a cue may follow.

*Proof.* Given the visible base path, the sheet is an inhomogeneous Markov chain whose step kernel is $`(1-\eta)P_g+\eta U`$, where $`P_g`$ is a permutation matrix and $U$ the uniform kernel. Since $`P_gU=UP_g=U`$, the product of $n$ such kernels is $`\lambda_nP_\rho+(1-\lambda_n)U`$. $\square$

## Theorem 2 (when counts suffice)

For labels supported on the seams, the following are equivalent.

1. $`g_xg_y=g_yg_x`$.
2. The product of labels around $`f_\star`$ is the identity.
3. Among paths with the same endpoints, the holonomy depends only on the class in $`H_1`$.
4. The signed numbers of crossings, with the last cue, its age and the current vertex, suffice for the exact forecast.
5. The counts, with the same additions, suffice for the exact forecast.

*Proof.* The product around $`f_\star`$ is the commutator $`g_y^{-1}g_x^{-1}g_yg_x`$, which gives $1\Leftrightarrow2$. If the labels commute, the letters of the holonomy can be collected and $`\rho=g_y^{m_y}g_x^{m_x}`$, which gives 3, and 4 follows from Theorem 1. The counts refine the signed numbers, so $4\Rightarrow5$. If the labels do not commute, there is an explicit pair of paths of seven steps from the anchor to one of its neighbours with the same counts and different holonomies, whose forecasts differ in total variation by $`\lambda_8/5`$ for every cue, since the two holonomies differ by a 3-cycle, and 5 fails. The same pair shows that 3 fails. $\square$

That is, on this family of worlds the order of events matters for prediction exactly when the local system has nontrivial flux through the puncture. Counting how many times each seam was crossed in each direction is enough in the abelian worlds and insufficient in the non-abelian one. The smallest instance is in the figure below.

![Crossing a then b moves sheet 0 to sheet 2, crossing b then a moves it to sheet 1](../figures/order.svg)

The restoring noise $\eta$ must be less than 1. With $\eta=1$ the sheet is forgotten at every step, and the order no longer matters although the flux is still there.

## Theorem 3 (short windows are exactly blind)

1. If the initial sheet is uniform, a window that contains no cue leaves it uniformly distributed.
2. Two paths from the anchor with the same endpoint, equal counts and different holonomies have length at least 4.
3. Information about order that affects the next symbol requires a window of at least 8 symbols, and 8 suffice.

*Proof.* (1) The uniform law is preserved by every step kernel. (2) Different holonomies with equal counts require crossings of both seams, and from the anchor the first crossing of either seam takes two steps, so a path that crosses both has at least 4 steps. (3) For the sheet to matter, the path must also end at a neighbour of the anchor. By (2) and the distance back from the corner, this takes at least 7 steps after the cue, hence 8 symbols, and the witness of Theorem 2 attains it. $\square$

## Corollary 4 (local statistics)

The stationary laws of $k$ consecutive symbols are the same in all four worlds for $k\le4$, and differ for $k=5$.

*Proof.* A cue can reveal a nontrivial holonomy only when the walk returns to the anchor after going around a seam, which takes at least 4 steps, hence 5 symbols. At 5 symbols the loops around the two seams separate the four worlds. The statement was also checked by exact enumeration. $\square$

## Theorem 5 (change of gauge)

Let $h$ assign a permutation to every vertex, with $`h(a_\star)=e`$. Renaming the sheets by $h$ replaces every label $g$ on an edge $u\to v$ by $`h(v)\,g\,h(u)^{-1}`$ and leaves the law of the observations unchanged.

*Proof.* The renaming is a bijection of hidden states that commutes with the uniform redraw and fixes the cues at the anchor. $\square$

Labels that do not commute are therefore not in themselves a source of order dependence, since a change of gauge can create them from trivial ones. What the observer can feel is the holonomy around loops.

## Theorem 6 (matched histories)

There are families of histories with the same probability and the same cue, length, endpoint, counts and last symbols, whose members have different holonomies. In two of these families the multisets of symbols and of ordered pairs of consecutive symbols also agree. Every predictor that depends only on these statistics is constant on a family, while the exact forecasts of two members with different holonomy that end at a neighbour of the anchor differ in total variation by $`\lambda_{n+1}/5`$.

These families are what made a test on networks possible, since on them any response to holonomy is a response to order.

## Sizes

At length 32 the advantage of the exact filter over the best predictor that uses the counts is $2.636\times10^{-3}$ nats for the next symbol, averaged over histories (a certified enclosure by dynamic programming). The advantage is small, because most histories are not ambiguous given their counts, and a network has correspondingly little incentive to learn it.

## Open questions

- A direct proof that the information carried by windows of every length is the same in all four worlds. It is observed numerically, and should follow from the fact that the posterior is always a permutation of the same vector.
- A closed form or generating function for the number of lazy walks on $`\mathbb Z_4^2`$ that avoid the anchor, which governs all the exact laws. The first values are 4, 16, 76, 352, 1684, 7984.
- A reading of Theorem 2 through $`\pi_1(T^\circ)\cong F_2`$, in which the local system is a homomorphism $`F_2\to S_3`$ and the order of events is visible exactly when it does not factor through $\mathbb Z^2$. The correspondence is standard, but a written proof on this cell complex is missing.

**Evidence.** [`tools/x6_stage0/`](../../tools/x6_stage0/) (exact computation), [protocol draft](../../docs/proposals/X6_NONABELIAN_HOLONOMY_PROTOCOL_DRAFT.md), [extract of the run](../records/beyond_homology/holonomy_oracle.json). The statements in Hebrew are in section 6 of the [mathematical topics](../../docs/proposals/THEORY_TOPICS_HE.md).
