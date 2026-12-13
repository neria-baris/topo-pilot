# Two consecutive observations recover what all single-time forecasts miss

Mathematical note for the Topo-Pilot manuscript, 14 December 2026. Independent proof for the horizontal marginal. The proof below covers the five experimental settings, including the two columns of adjacent pairs used to witness full rank. No empirical outcomes or study decisions change.

## Proposition

Let $m\ge 3$, $X_t\in\mathbb Z_{2m}$ and $Y_t\in\mathbb Z_m$. Let the transition matrix be $T=(1-2p)I+pA$, where $A$ is the adjacency matrix of the cycle and $0<p<1/4$. The experiment uses $p=(1-s)/4$, so the horizontal holding probability is $(1+s)/2$. Given $X_t=x$, the likelihood of column $a$ is

$$
E_{xa}=\frac{\exp[-d_{2m}(x,2a+1/2)^2/(2\sigma^2)]}
{\sum_{b=0}^{m-1}\exp[-d_{2m}(x,2b+1/2)^2/(2\sigma^2)]},
$$

where $d_{2m}$ is shortest circular distance. Observations are conditionally independent given the latent trajectory. These are the induced horizontal dynamics and observations on the cylinder because the horizontal transition law is independent of the vertical position and the emission factors by axis.

Take $p$ and $\sigma>0$ algebraic, as in all five settings. For a fixed algebraic $p$ the same conclusions hold for all positive real widths except possibly finitely many. Put $g=\gcd(2,m)$. For a current row belief $\beta$ over the horizontal cells, the following are linear ranks. The last column gives dimensions on the simplex of beliefs.

| Forecast map | Matrix rank | Identifiable degrees of freedom |
| --- | ---: | ---: |
| One column forecast $\beta TE$ | $m$ | $m-1$ |
| All single-time forecasts $(\beta T^hE)_{h\ge1}$ | $2m-g$ | $2m-g-1$ |
| Joint law of $(Y_{t+1},Y_{t+2})$ | $2m$ | $2m-1$ |

Horizons one and two already span the entire family of single-time forecasts. Thus the minimal consecutive observation window with injective law is exactly two. For $m=6$ the dimensions are **5, 9 and 11**. The laws here are exact conditional probability tables, not a single sample of two observations.

## Proof

**1. A common polynomial parameter.** Set $t=\exp(-1/\sigma^2)$. From any cell the $m$ distances to the anchors are $r+1/2$ for $r=0,\ldots,m-1$, each exactly once. Indeed the offsets in half-cell units modulo $4m$ have a fixed odd residue modulo four. Taking their shortest unsigned representatives gives every odd number from 1 to $2m-1$ once. After cancelling a common factor, write

$$
D(t)=\sum_{r=0}^{m-1} t^{r(r+1)/2},\qquad F(t)=D(t)E(t).
$$

Each entry of $F$ is a monomial with coefficient one. At $t=0$, column $a$ of $F(0)$ is the indicator of $\{2a,2a+1\}$. This is evaluation of a polynomial at zero, not an assumption that the experiment uses zero noise.

By the Hermite–Lindemann theorem, $t$ is transcendental whenever $\sigma$ is positive algebraic. A polynomial with algebraic coefficients that is nonzero at zero cannot vanish at such a $t$. For arbitrary positive real widths a nonzero polynomial has at most finitely many exceptional values. We use this argument on rank-witnessing minors. The transition matrix is invertible since its least eigenvalue is $1-4p>0$.

**2. Single-time laws.** The rank of $F(0)$ is $m$, hence $\operatorname{rank}(TE)=m$. At any width the checkerboard vector $v_x=(-1)^x$ is orthogonal to every emission column by reflection about its anchor, $x\mapsto 4a+1-x$. When $m$ is even the period-four vector $w=(1,-1,-1,1,\ldots)$ is odd under the same reflections. Both are eigenvectors of $T$, with eigenvalues $1-4p$ and $1-2p$, respectively. They therefore annihilate every $T^hE$. This proves the upper bound $2m-g$.

For equality, $[TE,T^2E]$ has the same rank as $[F,AF]$ by invertibility and column operations. At zero, a vector $u$ in the left kernel of $F(0)$ must satisfy $u_{2a}=d_a$, $u_{2a+1}=-d_a$. Its product with column $a$ of $AF(0)$ is $d_{a+1}-d_{a-1}$. Thus the common kernel consists of $d_{a+2}=d_a$ on $\mathbb Z_m$, with dimension exactly $g$. A minor of order $2m-g$ is nonzero at zero and hence at every stated algebraic width. The two horizons attain the upper bound. For $m=6$ the two invisible directions are exactly the span of $v$ and $w$.

**3. Joint law.** With $F_a$ denoting column $a$ of $F$, form a $2m$ by $m^2$ matrix $B$ with columns

$$
B_{:,(a,b)}=\operatorname{diag}(F_a)TF_b,\qquad
\mathcal O_2=D(t)^{-2}TB(t).
$$

Then $\beta\mathcal O_2$ is the requested joint law. The leading $T$ accounts for the move from the current state to the first future state. Select, in order, the $2m$ columns $J=((a,a-1),(a,a+1))_{a=0}^{m-1}$ with indices modulo $m$. At zero, the first symbol locates the pair of cells. From $2a$, only the left move reaches the preceding pair, and from $2a+1$, only the right move reaches the following pair. Since $m\ge3$ these are distinct symbols. Consequently

$$
B_J(0)=pI_{2m},\qquad
\det B_J(0)=p^{2m}>0.
$$

The determinant is a polynomial in $t$ over the algebraic numbers. By step 1 it is nonzero at every stated width. In particular the **ordered adjacent-pair probabilities alone** already suffice at those widths. The prefactor $T/D^2$ preserves rank. Each complete forecast map contains total mass as a linear functional, so restriction to zero-sum belief differences removes exactly one dimension from every rank. This proves the table. $\square$

## Interpretation and limits

For example, $\beta_\pm(x)=(1\pm\epsilon(-1)^x)/(2m)$ with $0<\epsilon<1$ are strictly positive, have identical single-time future laws at every horizon and have different two-step joint laws. For even $m$, $w$ supplies an independent example. These examples live in the full simplex. The argument does not assert that these particular beliefs arise from finite histories under the experimental prior.

The result is about the horizontal **marginal** given a known model. It does not recover the sampled state, the entire two-dimensional posterior or the model parameters. The input to inversion is a full joint probability table. A predictor that gives a first-step law and all second-step conditionals can assemble it by the chain rule. Marginalizing out the first symbol before retaining those conditionals loses information.

Full rank gives uniqueness. Precision depends on the least singular value. For an orthonormal basis $U$ of the zero-sum subspace and a forecast matrix $K$, the relevant operator is $K^\top U$. Least-squares inversion on the mass-one affine space has Euclidean error amplification $1/\sigma_{\min}(K^\top U)$ when this operator has full column rank. For numerical recovery use the full pair table, not necessarily the square witness minor.

The holding assumption matters. At $p=1/4$, $T$ kills $v$ before the first future observation, so no strictly future law can recover every current belief. At $p=0$ the move-based witness fails. The proof concerns the finite grid Gaussian above. A continuous wrapped normal or another observation law requires checking its own matrix.

## References and positioning

The [Hermite–Lindemann theorem](https://mathworld.wolfram.com/Hermite-LindemannTheorem.html) supplies the exact specialization step. The block-rank criterion has precedents in [Liu et al., §3.3](https://proceedings.mlr.press/v178/liu22f/liu22f.pdf#page=7). The distinction between one-time and multi-time observability is treated by [Grigoletto and Ticozzi, §IV](https://arxiv.org/abs/2208.05968). The candidate contribution here is the exact separation, parity law and explicit adjacent-pair minor for the structured ring family, including its nonzero experimental widths. This note makes no claim of priority.
