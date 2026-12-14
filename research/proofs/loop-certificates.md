# Loop certificates and what they do not force

This note gives the statements and proofs behind [Certificates for loops](../02-certificates-for-loops.md), together with the two results on prediction and representation that depend on them. The proofs were written in Hebrew during the project ([theory track](../../docs/proposals/THEORY_TRACK_HE.md), [mathematical topics](../../docs/proposals/THEORY_TOPICS_HE.md)) and are rendered here in English. Each of them assembles known tools in a few lines. We did not find Theorem 1 and Corollary 2 stated in the literature, but the search covered abstracts and only some full texts, and so we present them as elementary observations and make no claim of priority. The proofs were checked inside the project and have not been refereed.

## Conventions

$X$ is a finite metric space and $`\mathrm{VR}_r(X)`$ is its closed Vietoris–Rips complex, with an edge whenever $d\le r$. The arc distance on $S^1$ takes values in $[0,\pi]$, and $\Delta(\cdot,\cdot)\in(-\pi,\pi]$ is the signed difference of two angles. Hellinger distance is used between beliefs and between forecasts, and Euclidean distance between internal states.

## Theorem 1 (a loop certificate from any map to the circle)

Let $f:X\to S^1$ be any map, and set

```math
r^*=\min\{d(x,y): d_{S^1}(f(x),f(y))\ge 2\pi/3\}.
```

Let $`\gamma=(x_0,\dots,x_m=x_0)`$ be a closed chain whose largest step is $\delta$, with winding number $`w=\frac1{2\pi}\sum_i\Delta(f(x_i),f(x_{i+1}))\neq 0`$. If $`\delta<r^*`$, then the barcode of $`H_1(\mathrm{VR}_\bullet(X);\mathbb Q)`$ contains a bar $[b,d)$ with $b\le\delta$ and $`d\ge r^*`$.

That is, a closed walk in small steps that goes around the circle, together with a map that does not jump between nearby points, is already a proof that the cloud has a loop, and the two numbers $\delta$ and $`r^*`$ bound its life from inside.

*Proof.* Fix $`r<r^*`$. On every edge of $`\mathrm{VR}_r`$ we have $|\Delta|<2\pi/3$, and so $\alpha=\Delta/2\pi$ is an antisymmetric function on edges. Around a triangle the three differences sum to a multiple of $2\pi$ whose absolute value is strictly less than $2\pi$, hence to zero, and $\alpha$ is a cocycle. If also $r\ge\delta$, then $\gamma$ is a cycle in $`\mathrm{VR}_r`$ and $\langle\alpha,\gamma\rangle=w\ne0$, so $[\gamma]\ne0$. These cocycles restrict to one another along the inclusions. Therefore, for every $r'$ with $`\delta\le r'<r^*`$, the image of $[\gamma]$ under $`H_1(\mathrm{VR}_\delta)\to H_1(\mathrm{VR}_{r'})`$ is nonzero, and this map has positive rank. The rank counts the bars that cover $[\delta,r']$. The set of such bars is finite and shrinks as $r'$ grows, so it is constant near $`r^*`$, and its members die no earlier than $`r^*`$. $\square$

Three extensions follow from the same argument.

- **Several loops.** If the matrix of winding numbers of $k$ maps on a family of chains has rank $k$, and $`\max_j\delta_j<\min_i r_i^*`$, then at least $k$ bars cover $`[\max_j\delta_j,\min_i r_i^*)`$.
- **Finite fields.** The cocycle $\alpha$ is cohomologous to an integral cocycle with the same value $w$ on $\gamma$. The statement therefore holds over $`\mathbb F_p`$ whenever $p\nmid w$.
- **An amplitude bound.** If $f=\arg(Au+c)$ for a linear map $A$, and $|Au+c|\ge\rho$ on the cloud, then $`r^*\ge\sqrt3\,\rho/\|A\|`$.

The constant $2\pi/3$ is sharp. Three points at angles $0,2\pi/3,4\pi/3$ violate the cocycle condition, in agreement with the first change of homotopy type of the Vietoris–Rips complex of the circle, at one third of the circumference (Adamaszek and Adams).

## Corollary 2 (a ceiling for every map)

Fix a field $F$ and let $`\Pi(X)=\max\{d/b\}`$ over the bars $[b,d)$, $b>0$, of $`H_1(\mathrm{VR}_\bullet(X);F)`$. For every map with certificate $`(\delta,r^*)`$ whose winding number is nonzero in $F$,

```math
\kappa:=r^*/\delta\le\Pi(X).
```

*Proof.* Theorem 1 gives a bar with $b\le\delta$ and $`d\ge r^*`$, and so $`r^*/\delta\le d/b\le\Pi(X)`$. $\square$

The ratio $d/b$ is the multiplicative persistence of Bobrowski, Kahle and Skraba. The corollary turns it into a control that does not depend on how hard one searches for a map, since no map on a cloud without a hole can certify a ratio larger than the ceiling of that cloud. In practice the ceiling is computed over $`\mathbb F_2`$ and $`\mathbb F_{47}`$, and their maximum covers every certificate with $|w|<94$.

## Theorem 3 (exact prediction does not force a loop)

Let $H$ be a finite set of histories with strictly positive forecasts $q(h)$ on 36 symbols, as the sensors of this programme always give. Let $D$ be the Euclidean diameter of $`\{\log q(h)\}`$, let $`t:H\to\{1,\dots,n\}`$ be an injective enumeration and let $s>0$. The representation

```math
u(h)=(s\,t(h),\ \log q(h))\in\mathbb R^{37}
```

reproduces every forecast exactly through a linear readout followed by softmax, and every $`H_1`$ bar of the cloud $`\{u(h)\}`$ has length at most $D^2/s$.

*Proof.* For two histories, $`s|\Delta t|\le\|u-u'\|\le s|\Delta t|+D^2/(2s)`$. The cloud is therefore within Gromov–Hausdorff distance $D^2/(4s)$ of a set of points on a line, and by the stability theorem of Chazal, de Silva and Oudot their barcodes are within bottleneck distance $D^2/(2s)$. The Vietoris–Rips complex of points on a line is the clique complex of an interval graph, which is chordal, so its components are contractible and it has no $`H_1`$ bars. Every bar of the cloud is thus within $D^2/(2s)$ of the diagonal. $\square$

Taking $s$ large makes every loop of the full cloud negligible while the forecast stays perfect. The loop of the forecast survives in a linear image of $u$, and the statement concerns the full Euclidean cloud only. One dimension can be saved by centring $\log q$, so 36 suffice. That a function does not determine its representation is well known (Braun, Grant and Saxe; Zhong et al.); the topological form and the dimension count are the elementary addition here.

## Theorem 4 (when a loop of beliefs passes to a representation)

Suppose that a decoder $\psi$ recovers the belief, $\psi(u(h))=b(h)$, and satisfies $`d(\psi(u),\psi(u'))\le M\,d(u,u')`$ on pairs whose angles differ by at least $2\pi/3$, and that the representation stretches the steps of the chain by at most $K$. If the beliefs carry a certificate of ratio $`\kappa_b>KM`$, then the representation carries one of ratio $`\kappa_u\ge\kappa_b/(KM)>1`$.

*Proof.* Apply Theorem 1 to $\theta\circ\psi$, where $\theta$ is the angle used on beliefs. Windings agree, $`r_u^*\ge r_b^*/M`$ and $`\delta_u\le K\delta_b`$. $\square$

By Theorem 3 neither constant is forced by good prediction. They are two measurable numbers in which architectures may differ.

## Theorem 5 (the half of the certificate that softmax supplies)

Let $`q_m=\mathrm{softmax}(Wu+\beta)`$, let $`z(q)=\sum_{a,b}q(a,b)e^{2\pi ia/6}`$, and let $`f(u)=\arg z(q_m(u))`$ be the angle of the prediction. Write $`\rho=\min|z(q_m)|`$ over the sample.

1. For every network of this form,

   ```math
   r^*\ \ge\ \frac{2\sqrt3\,\rho}{\max_{w,w'}\|W_w-W_{w'}\|}.
   ```

2. Let $`h_0,\dots,h_m=h_0`$ be a closed chain on which the angle of the exact forecast $q$ moves by less than $\pi/3$ per step. If $`\mathrm{TV}(q_m(h_i),q(h_i))<\frac{\sqrt3}4|z(q(h_i))|`$ at every point, then the angle of the network's prediction has the same winding number as that of the exact forecast.

*Proof.* (1) The derivative $J$ of softmax satisfies $`\|Jv\|_1=\sum_w p_w|v_w-p\cdot v|\le(\max v-\min v)/2`$, since the mean absolute deviation of a variable with range $[m,M]$ is at most $(M-m)/2$. Integration along a segment gives $`|z-z'|\le\|q_m(u)-q_m(u')\|_1\le\frac12\max_{w,w'}\|W_w-W_{w'}\|\,\|u-u'\|`$. Two complex numbers of modulus at least $\rho$ whose angles differ by at least $2\pi/3$ are at distance at least $\sqrt3\rho$. (2) The condition gives $`|z(q_m)-z(q)|\le2\,\mathrm{TV}<|z(q)|\sin(\pi/3)`$, so the angular error $`e_i`$ at each point is less than $\pi/3$ in absolute value. Each step of the network's angle then equals $`\Delta_i^*+e_{i+1}-e_i`$ exactly, because this sum is less than $\pi$ in absolute value, and the errors telescope. $\square$

The first part holds for any network with a linear-softmax readout, however badly it predicts. Small steps inside the representation, the other half of the certificate, are not supplied by anything, as Theorem 3 shows. The second part needs closeness at every point of the chain, and a small average loss does not provide it.

## Open questions

- **Growth of noise loops.** On beliefs of the square world the mean ceiling was 2.11, 2.29 and 2.50 for 500, 1,000 and 2,000 histories. We conjecture that it grows at most logarithmically in the number of histories, while the certified ratio on the cylinder grows as a power. Three sample sizes do not distinguish a logarithm from a small power, and for uniform samples in a cube the rate is known (Bobrowski, Kahle and Skraba).
- **A converse.** Circular coordinates built from the strongest bar reached 82–99% of the ceiling. Whether the best map always reaches a fixed fraction of it is open.
- **The population limit.** Every certificate here concerns a finite sample. Whether the set of all beliefs on the cylinder carries a loop of definite size, and what its ratio is, has not been proved.
- **Random codes in a fixed dimension.** Theorem 3 uses one scalar that grows with the number of histories. A version in which the representation must remain bounded in a fixed dimension has not been proved.

## Computation

The scripts are in [`tools/theory_exact/`](../../tools/theory_exact/) and the outputs in [`docs/proposals/THEORY_OUTPUTS/`](../../docs/proposals/THEORY_OUTPUTS/). A check of 92 certificates on random clouds against barcodes computed directly, over $`\mathbb F_2`$ and $`\mathbb F_{101}`$, found no violation of Theorem 1.

## References

Adamaszek and Adams, *The Vietoris–Rips complexes of a circle*, Pacific J. Math. 290 (2017). Bobrowski, Kahle and Skraba, *Maximally persistent cycles in random geometric complexes*, Ann. Appl. Probab. 27 (2017). Braun, Grant and Saxe, ICML 2025. Chazal, de Silva and Oudot, *Persistence stability for geometric complexes*, Geom. Dedicata 173 (2014). de Silva, Morozov and Vejdemo-Johansson, *Persistent cohomology and circular coordinates*, Discrete Comput. Geom. 45 (2011). Virk, *1-dimensional intrinsic persistence of geodesic spaces*, J. Topol. Anal. Zhong, Liu, Tegmark and Andreas, *The clock and the pizza*, NeurIPS 2023.
