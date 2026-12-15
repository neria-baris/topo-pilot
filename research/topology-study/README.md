# TPA-1 | One World Turn, Two Representation Turns

Author's package for TOPO-PILOT, independent algebraic-topology track. No paper was submitted. No previous study was changed. The prior manuscript and its earlier lock are outside this package. The original input is the 35-page Hebrew v4.1 PDF, SHA-256 4701c957810a817319ba64f23f12d31741703a39ff129b673ba2f91830c8aef5. The preceding, separate English final PDF SHA-256 b42e4140b0e1e93c2c1bd6c51a3f2477991e3bded5ae0527355f933e635e3cb8 was checked without editing. Network code and the sensor/training conventions are adapted from TOPO-PILOT (MIT licence included), source https://github.com/neria-baris/topo-pilot/tree/2b2729df68cd736d1276b32ea60eaae82234407e. The 841xxx weights are from the earlier follow-up, not from the public commit. Do not publish this author package as an anonymous supplement: source attribution, prior-project identifiers and review materials identify it. The draft involved substantive AI assistance; check authorship, attribution, novelty and venue policies before use.

The manuscript and figures are in paper/. The decision note and files documenting the single simulated referee round and single editorial pass are in review/. PROTOCOL.md was hashed before the first new fit (local audit only). Training and evaluation arrays use independent panels per seed, shared across matched arms. Four low-priority CPU lanes were used, one per new arm, with seeds in sequence. Models were neither tuned nor selected. The dates, hashes and losses are included in logs/ and models/. To verify the complete archive, run from the extracted directory:

    sha256sum -c MANIFEST.sha256

## What is measured
Each experiment marks the known latent order, rather than inferring it from test data. There is a legitimate world circuit only on the cylinder. The empirical map uses response means over sampled histories ending in each column, not the entire space of histories. W1, W2 are labelled-period widths, normalized by each cloud's diameter. The special target has one or two turns around the latent cylinder; it is not a generic next-token task. Full swaps are informative only with their symmetry control. No claim of universal priority or a causal necessity for a topological invariant.

## Packages and reproduction
Linux CPU, Python 3.12.16. These are reference environment versions; use a fresh directory.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install numpy==2.5.5 scipy==1.17.0 sympy==1.13.1 matplotlib==3.10.8
    python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    export PYTHONDONTWRITEBYTECODE=1
    python summary.py
    python algebra_checks.py
    python verify.py

summary.py needs only Python and the supplied CSVs. It prints medians, ranges and each frozen decision over all six panels. algebra_checks.py independently enumerates the theorem's cases with exact integer cohomology and exact order on quadratics in sqrt(3). verify.py replays the main event tests by Smith normal form and recomputes fit/swap statistics from saved panel states. It does not refit or compute neural activations. The small companion package omits all NPZ files: use the full archive for weight or state checks and for the figures. If a model-only package is supplied without data NPZ, regenerate via the evaluation step first.

**Clean evaluation from all 16 frozen checkpoints** (no training):

    mkdir -p replay/data replay/paper
    cp *.py PROTOCOL.md *.sha256 replay/
    cp -r models replay/
    (cd replay && python world.py check && python evaluate.py C1 C2 F2 S1 A && python verify.py && python summary.py && python figures.py)

**Retraining, optional, for an external reproducer only.** The study did not perform a second training pass. Do not run training against the delivered weights; the program refuses to replace them.

    mkdir -p fresh/models fresh/data fresh/paper
    cp *.py PROTOCOL.md *.sha256 fresh/
    cp models/841*A.npz fresh/models/
    (cd fresh && python world.py check && for a in C1 C2 F2 S1; do python world.py "$a" || exit 1; done && python evaluate.py C1 C2 F2 S1 A && python summary.py && python verify.py)

Different CPU kernels or numerical libraries may differ slightly. Compare aggregated widths, event orders (up to near ties), KL and contrast values before comparing decisions. Never run with python -O. Build the paper on a standard TeX Live installation with Latin Modern and AMS packages from within paper/:

    pdflatex -no-shell-escape main.tex
    pdflatex -no-shell-escape main.tex

## Files
- world.py, net.py: simulation, filtering, target, model and fitting; full randomization schedule in code. evaluate.py: panel inference, controls, swaps and summaries. topology.py: exact integral cocycle updates. summary.py, algebra_checks.py, verify.py: comparisons and verification. figures.py: two plots. Do not interpret a sampled Rips order as a certified population calculation.
- models/{seed}{arm}.npz: state dictionaries for inference; no optimizer state. 12 corresponding .loss files have 800 mini-batch cross-entropies each.
- data/{seed}{arm}.npz: arrays ordered panel 0 then 1; each panel x=0,...,11 with 512 rows per x. h is the sequence in canonical symbols; q is exact-filter target in floating point; z and init are trained/initial post-layernorm states; w,w0 are 128×36 unembedding matrices with columns restored to canonical order.
- data/{seed}{arm}.csv: one row per representation/control per panel. kl, uniform, fit and active/other/full swaps refer to the trained model and repeat across the different profile rows. Swaps with suffix 0 are absolute same-column cross-entropies, 3 and 6 are differences. Widths, energy, diameter and errors are specific to the named feature. alive = fraction of diameter where marked cycle has a nonzero free class; anycycle = fraction of diameter where rational beta1 > 0. ideal2 uses a fitted template interval divided by measured diameter; bound2 trims the interval by the max chord error at both ends. perm00..31 are shuffled marked orders of the whole-state means, not 32 new samples. The active subspace uses only the first Fourier pair in symbol a, for all arms.
- data/{seed}{arm}.json: all nonpermuted event tables as [raw_radius,d,beta1]; -1 means ineligible, 0 means zero image in integral cohomology. Every degree-event computation uses exact integer operations on a floating-point edge order.
- LOCK.sha256, TRAIN.sha256, EVAL.sha256: local dated audit records of the protocol and archived weights, training code, evaluation and topology code respectively. The independent cross-check script and summary/figures were written separately; no decision was changed. logs/summary.txt prints the frozen gates, logs/verify*.txt correspond to the two independent Smith checker invocations. The private archive retains original logs and a single AI review; it contains no correspondence with any venue.

