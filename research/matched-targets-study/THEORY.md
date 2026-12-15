# Twisted worlds that a predictor cannot distinguish uniformly

This is a separate mathematical control for the question of TOPO-PILOT. The worlds are connected; the observation experiment can expose the hidden gluing without changing either world or its dynamics.

## Models

Take a square tiled by an m by m grid of vertices, m >= 3. Identify the vertical direction periodically in both cases. Identify the horizontal boundary normally for the torus and with y sent to -y modulo m for the Klein bottle. Include the square faces in the underlying topology. Here topology means the associated closed cell complex, not the 1-skeleton. In both cases an observer sees x modulo m. Each move is a uniform independent choice from stay, +x, -x, +y, -y. In the Klein model a horizontal seam crossing changes the sign of y. The vertical step law is symmetric. Initially x and y are independent and uniform. Independently of the walk, at each observation disclose y with probability p and otherwise show a missing symbol. Denote length-L observation laws by P and Q.

The usual one-face presentations give fundamental groups with relations aba⁻¹=b for the torus and aba⁻¹=b⁻¹ for the Klein bottle (b is the vertical direction). Abelianization gives H₁(T²;Z)=Z² and H₁(K;Z)=Z⊕Z/2. Thus the two spaces are not homeomorphic, and rational first Betti numbers differ. Treating the survivor of a mod-2 barcode as a complete invariant would miss even this difference: both have first Betti number two mod 2. The finite random walk is on a 1-skeleton derived from this known cell complex; the argument does not identify the 2-cells from data.

## Observational indistinguishability and leakage

Write j_t in {0,1} for the parity of the horizontal seam crossings through time t inclusive, j_0=0. The horizontal path law is the same in both worlds. Given that path, vertical increments, where permitted, have a law symmetric in their sign. Also condition on the reveal mask.

If all revealed j_t equal a common a, couple the two paths by setting y^K_t=(-1)^(j_t+a) y^T_t modulo m. This map takes uniform initial fibers to uniform fibers. At a vertical move j_t=j_(t-1), and the induced increments have the correct symmetric law; at a horizontal seam it changes sign as required; elsewhere it holds. Because y^K=y^T at every reveal, the conditional *observation* laws are identical. With no reveals choose a=0 arbitrarily. This is a conditional coupling: choosing a from the entire conditioned horizontal path and mask does not interfere with either marginal law.

Write n0 and n1 for the number of times of each parity on a given horizontal path. For every p,

  TV(P,Q) ≤ B_L(p) = E[(1-(1-p)^n0)(1-(1-p)^n1)].

In particular p=0 gives exact observational equivalence for **every** L. For p>0, a union bound yields B_L(p) ≤ p² E[n0 n1]. The stationary horizontal chain crosses the seam with probability 2/(5m) per move. Bounding the probability of odd seam parity in a window of s moves by 2s/(5m) gives

  B_L(p) ≤ min(1, p² binom(L,2), (2p²/(5m)) binom(L+1,3)).

For L=2 (one move) the exact value is

  TV(P,Q) = (2/(5m)) (1-gcd(2,m)/m) p².

Only a revealed seam pair can distinguish. Conditional on such an event, (y,y) and (y,-y) have uniform pair laws whose common support has cardinality gcd(2,m), proving the formula. The bound is therefore genuinely quadratic near zero for fixed L>=2: by projecting to the first two observations, the one-move expression is also a lower bound for longer histories.

### Implications

1. For N independent length-L trajectories with equal prior on the two worlds, no method can classify better than (1+TV(P^N,Q^N))/2 ≤ (1+N B_L(p))/2 (or 1 if smaller). The product bound follows by multiplying independent couplings; 1-(1-B)^N ≤ NB. This includes any network or representation-based inference whose data consist solely of those observations. Adaptive extra sensors or interventions are outside the claim.
2. If H is a history and Y the very next observation, then E over P(H) of TV(P(Y|H),Q(Y|H)) ≤ 2 TV(P(H,Y),Q(H,Y)). Compare the joint distributions through Q(Y|H)P(H), then use TV of the H marginals. Thus even when predictions get uniformly close **in this average sense** as p→0, the topological difference does not get small. This statement is not a bound on conditional error at all rare histories.
3. At p=0 no observable predictive objective contains the orientation information. At positive p where an odd-seam pair is revealed, an oracle has a nontrivial discriminating event; it does not follow that a trained state internalizes the Klein bottle. A next experiment could hold the one-time and ordinary non-seam target laws fixed and vary only access to rare reveal pairs, then measure whether state transitions encode the signed seam map and whether that encoding is used for prediction. The exact bound gives a finite-data feasibility gate before training.

## Checks and research context

The supplied integer enumerator forms both observation laws on two sizes and three time horizons plus the initial instant. Its distinct algorithm for the leakage bound tracks horizontal position, seam parity, and previously revealed parity. It checks equality at p=0, the closed form at one move, and the inequality at longer horizons. None of these computations uses trained models.

The general observation that equal predictive statistics need not give the same state space is not new. [Vafa et al., NeurIPS 2024](https://papers.nips.cc/paper_files/paper/2024/hash/2f6a6317bada76b26a4f61bb70a7db59-Abstract-Conference.html) use Myhill–Nerode tests of state recovery. [The earlier TOPO-PILOT proposal](https://github.com/neria-baris/topo-pilot/blob/bf83311308960d8c5824611f1737832c3f8c308e/research/order-study/NEXT_EXPERIMENT.md) already contrasts different covers with identical predictions; [its holonomy note](https://github.com/neria-baris/topo-pilot/blob/bf83311308960d8c5824611f1737832c3f8c308e/research/proofs/holonomy.md) studies order-sensitive seam transport. The contribution here is the concrete connected orientable/nonorientable pair, the explicit sensor intervention, and a sharp-in-p finite-window identifiability control, not a claim of priority for the general principle.

# Uniformly bounded decoder still does not force a loop

This sharpens the earlier finite-cloud counterexample specifically for a smooth forecast on an angle. It isolates a constraint that norm bounds alone do not supply.

## Proposition

Suppose positive forecasts q(t) on K symbols, indexed by 0 ≤ t < T, have centered logit path ℓ(t) (subtract the average of their K log probabilities) of Lipschitz constant L in Euclidean distance. Choose s ≥ L with s > 0. For every finite set of parameters, all components of every Rips complex of u(t)=(st,ℓ(t)) are contractible. The norm of the encoding and of the softmax readout can both be bounded independently of which, or how many, parameters are sampled. In K dimensions, use orthonormal coordinates for the centered logits (K−1 coordinates) and append one scalar.

Proof. For i<j<k write a=j−i, b=k−j, U=ℓ(j)−ℓ(i), V=ℓ(k)−ℓ(j) (i,j,k denote real parameters). Then

  d(i,k)²−d(i,j)² = s²(2ab+b²)+2⟨U,V⟩+||V||²
                  ≥ 2(s²−L²)ab+s²b² > 0.

The other comparison follows by swapping a,b and U,V. At any fixed Rips threshold, all later neighbors of the first vertex of the ordered list are mutually adjacent. Its star is a simplex, which retracts onto the face shared with the remaining complex if it has a neighbor; otherwise the vertex is already a component. Induct on the vertex count. Rescale u by a constant R ≥ sqrt((sT)²+(||ℓ(0)||+LT)²), chosen for the whole path, and invert this rescaling in the linear readout. Projection back to centered logits, then softmax, recovers q exactly. The readout operator norm is at most R. The constants are independent of the sample. ∎

In particular for smooth nonconstant logits ℓ on a circle, use t in [0,2π) and take L from the bounded derivative. The forecast can itself wind, but the representation is not continuous at the seam. Even good conditioning and bounded norm do not eliminate that freedom. If the representations of pairs arbitrarily close across the seam had to be close (for example a known upper Lipschitz bound in the world metric on both arcs and across the seam), this construction would not be admissible.

**Scope.** This is not a counterexample for arbitrary logit sets in high dimensions, for continuous encoders on the whole circle, for a given transformer training algorithm, or for the conditional-mean profile associated with a partially observed process. It is a diagnostic for interpreting a topology claim: show the required local regularity across the world cycle, not just bounds on activations and weights. The fixed-chain calculation here is one finite diagnostic of the missing premise, not an inference of continuity.

