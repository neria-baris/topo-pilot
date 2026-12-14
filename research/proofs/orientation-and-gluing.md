# Orientation and gluing

This note gives the exact statements behind the first two worlds of [Beyond homology](../03-beyond-homology.md). Both concern the process and its exact filter, and no network enters them.

## Part I. A cylinder and a Möbius strip

### Setting

The grid has four columns $`x\in\mathbb Z_4`$ and three rows $`y\in\{0,1,2\}`$. On the cylinder the seam joins $(3,y)$ to $(0,y)$, and on the Möbius strip it joins $(3,y)$ to $(0,2-y)$. Both surfaces have Euler characteristic 0 and Betti numbers $(1,1,0)$. At the start of every history one of the two worlds $`Z\in\{C,M\}`$ is drawn with probability $\frac12$ and kept. The walk starts at the cell $(1,0)$, where the first symbol is emitted. The walker moves to each neighbour with probability $a=\frac15$ and otherwise stays.

Columns 0, 2 and 3 emit their own names and say nothing about the row. Column 1 emits one of two symbols, $A$ with probability $e(y)=(\frac34,\frac12,\frac14)$ and $B$ otherwise. The row can therefore be read only in column 1, while the reversal happens only at the seam.

For a history $h$, let $\mathrm{par}(h)$ be the parity of its visible seam crossings, let $R(y)=2-y$, let $\pi(h)=P(Z=M\mid h)$, and let $`\delta_f(h)`$ be the difference between the posterior weights of rows 0 and 2 in world $f$.

### Theorem 1 (one-step blindness)

For every history that ends in column 3, the law of the next symbol is the same in the two worlds.

*Proof.* The column is a Markov chain of its own, with a law that depends neither on the world nor on the row, and columns 2, 3 and 0, the only ones reachable in one step from column 3, emit only their names. $\square$

### Theorem 2 (path coupling)

Call an observation an *odd outside reading* if it is an $A$ or a $B$ made at a time when the number of seam crossings so far is odd.

1. If $h$ contains no odd outside reading, then the two worlds give it the same probability, so $\pi(h)=\frac12$. Moreover $`b_M(h)(x,y)=b_C(h)(x,R^{\mathrm{par}(h)}y)`$, and $`\delta_M=(-1)^{\mathrm{par}(h)}\delta_C`$.
2. For every $h$, its probability on the Möbius strip equals its probability on a cylinder in which each odd outside reading is made with the reflected row.

*Proof.* The map $`(x_s,y_s)\mapsto(x_s,R^{\mathrm{par}_s}y_s)`$ is a bijection between the paths of the two walks that preserves probability and leaves every column symbol unchanged. It changes the law of an $A$ or $B$ only at times of odd parity, where it reflects the row. $\square$

In words, the orientation of the world enters the likelihood only when the walker reads the row after an odd number of crossings. Until then, the history contains no evidence about which surface produced it.

### Theorem 3 (the size of the two-step difference)

For every history that ends in column 3, let $`J_f`$ be the joint law of the next two symbols in world $f$. Then

```math
\mathrm{TV}(J_C,J_M)=\frac{a^2}2\max(|\delta_C|,|\delta_M|).
```

If two histories have the same beliefs within each world, then the forecasts of the two differ by $`|\pi(h)-\pi(h')|\,\mathrm{TV}(J_C,J_M)`$.

*Proof.* Within two steps the row is read only if the walker goes $3\to2\to1$ or $3\to0\to1$. Each route has probability $a^2$, the first symbol tells them apart, and the row does not change along them. Reading $A$ has probability $\frac12+\frac14\delta$, where $\delta$ is the difference of weights between rows 0 and 2 at the moment of reading. Along the first route the two worlds therefore differ by $`\frac14|\delta_C-\delta_M|`$ in this probability. Along the second, which crosses the seam, the rows are reflected on the Möbius strip and the difference is $`\frac14|\delta_C+\delta_M|`$. Summing over $A$ and $B$ and halving gives $`\frac{a^2}4(|\delta_C-\delta_M|+|\delta_C+\delta_M|)`$, and $|u-v|+|u+v|=2\max(|u|,|v|)$. The last statement holds because the forecast is the mixture of $`J_C`$ and $`J_M`$ with weights $1-\pi$ and $\pi$. The formula was also compared in exact arithmetic with direct enumeration up to length 8. $\square$

### Exact values

The witness pair of histories has the same one-step forecast and the same beliefs within each world, and posterior probabilities $\frac14$ and $\frac34$ for the Möbius strip. The two-step laws of the two worlds differ by $\frac1{50}$ in total variation after the witness history, which is the largest value that Theorem 3 allows. At a history that ends in column 2, next to the reading column, the one-step laws can already differ, by $\frac1{10}$ in the example that was computed. The two histories of the pair differ by $\frac1{100}$ in their two-step forecast. The check enumerated 37,190 histories with rational arithmetic.

**Evidence.** [`tools/d1_seam/`](../../tools/d1_seam/) (code and [output manifest](../../tools/d1_seam/OUTPUTS_0020.md)); [record of the exact run](../records/beyond_homology/orientation_oracle.json).

## Part II. Two tori and a Dehn twist

### Setting

The world is a disjoint union of two flat tori, each a $12\times12$ grid with both directions periodic, and the walker starts on one of them and never leaves it. The first torus has the smooth sensor of the programme, with 36 symbols. The second has the same sensor pulled back along the Dehn twist $(x,y)\mapsto(x+y,y)$. The two tori have the same topology and the same transition law. They differ in how the walk and the sensor are glued together.

### What is exact

The twist is a bijection of the grid, so the two components give every symbol the same stationary probability, and a single observation carries no information at all about the component. Let $`I_k`$ be the information, in nats, that $k$ consecutive symbols carry about it. The first values, by exact enumeration, are

| $k$ | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| $`I_k`$ | 0 | 0.00207 | 0.00744 | 0.01617 |
| accuracy of the exact filter | 0.500 | 0.524 | 0.546 | 0.567 |

For longer histories we use a sample of $2^{20}$ histories, scored by the exact filter.

| $k$ | 8 | 16 | 24 | 32 |
| --- | --- | --- | --- | --- |
| $`I_k`$ | 0.0676 | 0.1705 | 0.2552 | 0.3252 |

Accuracy reaches 0.639 after 8 symbols and 0.830 after 32. A comparator that multiplies the likelihood ratios of four separate blocks of eight symbols reaches 0.774, and the full history beats it by 0.057 (99% interval 0.056–0.057). Evidence about the gluing therefore accumulates across the history, and a product over these blocks loses part of it. Another way of combining short windows might recover the difference, and this has not been excluded.

A persistence computation on the beliefs given each component finds two loops in 8 of 8 samples. The mixture beliefs, which a predictor would hold, do not separate into two clusters.

**Evidence.** [`tools/x2a_stage0/`](../../tools/x2a_stage0/) (code and [output manifest](../../tools/x2a_stage0/OUTPUTS_0025.md)); [record of the run](../records/beyond_homology/dehn_twist_oracle.json).
