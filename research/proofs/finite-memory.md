# What the last few observations leave out

This note supports [Memory and order](../05-memory-and-order.md). It explains how the part of a belief that comes from older observations is defined, and why a network cannot imitate it with recent observations alone. The proofs are short and use standard properties of conditional expectation.

## Setting

The walk starts from its stationary law and emits 32 symbols. Let $`S_K`$ be the last $K$ of them. Let $`b_K`$ be the posterior that an exact filter computes from $`S_K`$ alone, starting from the stationary law, and let $`q_K`$ be its forecast of the next symbol. Let $`m_K`$ be its first circular moment, the mean of $e^{2\pi ix/12}$ under $`b_K`$, regarded as a vector in the plane. The *residual* is $`r_K=m_{32}-m_K`$.

## Lemma 1

$`b_K=\mathbb E[b_{32}\mid S_K]`$, and likewise $`m_K=\mathbb E[m_{32}\mid S_K]`$ and $`q_K=\mathbb E[q_{32}\mid S_K]`$.

*Proof.* By stationarity the position at the start of the window has the stationary law, so the filter on $`S_K`$ computes $`P(z_{32}=\cdot\mid S_K)`$. The claim is then the tower property, and the other two quantities are linear in the belief. $\square$

## Proposition 2 (a short memory scores zero)

For every bounded function $g$ of the last $K$ symbols with values in the plane, $`\mathbb E[g(S_K)\cdot r_K]=0`$.

*Proof.* Condition on $`S_K`$ and use Lemma 1. $\square$

This is the principle of the test. If the angle of the internal loop, read as a unit vector, has positive covariance with $`r_4`$, then it cannot be a function of the last four observations. The converse fails, since a coordinate may depend on old observations in a way that is unrelated to $`r_4`$.

## Proposition 3 (what the exact filter scores)

Let $v$ be the direction of $`m_{32}`$, with a fixed unit vector where $`m_{32}=0`$, and let $`D_4=\mathbb E[v\cdot r_4]`$. Then $`0\le D_4\le\mathbb E\|r_4\|`$. If $`D_4=0`$, then on the event $`m_{32}\ne0`$ the direction $v$ is determined by the last four observations.

*Proof.* The upper bound is Cauchy–Schwarz. For the lower bound, $`D_4=\mathbb E\|m_{32}\|-\mathbb E[v\cdot m_4]`$. Given $`S_4`$, the vector $`\bar v=\mathbb E[v\mid S_4]`$ has norm at most 1, and $`\|m_4\|=\|\mathbb E[\|m_{32}\|v\mid S_4]\|\le\mathbb E[\|m_{32}\|\mid S_4]`$, so $`\bar v\cdot m_4\le\mathbb E[\|m_{32}\|\mid S_4]`$. Equality forces equality in the second inequality, and then $v$ is constant given $`S_4`$ wherever $`m_{32}\ne0`$. $\square$

## Proposition 4 (the price of forgetting)

Let $`G_K=\mathbb E\,\mathrm{KL}(q_{32}\|q_K)`$. For every predictor $f$ that sees only the last $K$ symbols,

```math
\mathbb E\,\mathrm{KL}(q_{32}\|f(S_K))=G_K+\mathbb E\,\mathrm{KL}(q_K\|f(S_K))\ge G_K .
```

A network whose excess loss is below $`G_K`$ therefore cannot be predicting from the last $K$ symbols alone.

*Proof.* Expand the logarithm and use $`\mathbb E[q_{32}\mid S_K]=q_K`$. $\square$

## The covariance is not a measure of accuracy

In the original world, averaging the directions of the last eight symbols without regard to order gives a coordinate with $`\mathbb E[v'\cdot r_4]=0.0273`$, against 0.0085 for the exact direction. It is nevertheless the less accurate of the two, with expected cosine to the true position 0.860 against 0.919. The reversal occurred in all four worlds that were examined. A larger covariance with old observations thus does not mean a better use of them, and the studies of this programme report the covariance only as evidence of dependence.

## Open question

In the original world the agreement between the angle computed from the last $k$ symbols and the full angle is 0.88, 0.96, 0.995 and 0.9999 for $k=1,2,4,8$. The motion alone mixes slowly, with factor about 0.946 for the first harmonic, so the forgetting must come from the observations. An explicit bound on the rate of forgetting of this filter, with a constant good enough to explain these numbers, has not been proved. The general theory is due to Atar and Zeitouni, Le Gland and Mevel, and Chigansky, Liptser and van Handel.
