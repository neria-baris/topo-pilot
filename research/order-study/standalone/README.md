# Topo-pilot | A held-out test of four-symbol order

13 December 2026 · Stand-alone follow-up to completed slow-walk evaluations

Three pretrained fits show small, positive alignment with the exact filter's nonadditive circular response to reordering past symbols. The models use order for prediction. Removing the measured component from their output leaves the effect on horizontal prediction unresolved. This study is complete. It does not reopen any earlier gate or sealed study.

## Reproduce the analysis

Extract all files, keep the original line endings of the frozen sources, and run the following commands from this directory in Python 3.10+ with NumPy. Keep Python assertions enabled. No model weights or network access are needed for these steps.

```text
python -B -m unittest discover -s .
python -B replay_holdout.py
python -B diagnostics.py
```

The second command checks the hashes of the original plan, decision code, inputs to scoring and records against the included manifests. It regenerates the synthetic histories with the committed stream, checks the 49,152 labeled order digests, and recomputes the oracle, controls, per-history quantities, bootstrap intervals and decision using stored model logits. This deterministic replay reuses the same test. The third command writes the numerical table to standard output. The supplied diagnostics.csv has one row per fit. All percentages in the report are stored as fractions in that file.

Original inference used Python 3.10.6, NumPy 2.2.6 and PyTorch 2.14.1+cpu. To also repeat network inference and prior-data screening from scratch, a trusted, matching local topo-pilot archive with the original checkpoints, training data and registry is required. These are omitted. Replace ARCHIVE and NEW_RECORDS below with the archive root and a new destination outside this directory. A repeat creates its own timestamped commitment. The original one in records/ remains the historical reference.

```text
python -B prepare.py ARCHIVE NEW_RECORDS
python -B experiment.py freeze ARCHIVE NEW_RECORDS
python -B experiment.py run ARCHIVE NEW_RECORDS
```

A re-run on these same cases is a replication of the computation only. Never count it as fresh evidence. The sample and order hashes in records/ should be treated as used data by any future study. The original archive was read-only and its registry was not updated.

## Evidence and scope

- PLAN.md is the byte-for-byte local plan committed before the test histories were drawn. The three fixed step-5000 models were selected from a slow-walk setting motivated by previous data. Generalization to new training seeds or other environments remains open.
- records/identity.json binds the original inputs and records reproduction of archived regrets on 3,072 rows. records/precision.json uses 256 previously seen histories for an approximate precision check. The final sample size was fixed before this check.
- records/freeze.json binds the plan, original implementation and preparation. Its SHA-256 is adf5c917672e256197709096028b3fcba427c743d890656dce6a46618e794c1d. records/draw.json binds the draw to that local commitment. These records provide local provenance only. There is no independent timestamp or public registration.
- records/history.json lists the exact overlap-screening scope. No matches were found in 9,674,610 known digests, slow-walk train and dev windows, or old S3 and S7 cohorts. Unregistered draws are outside that guarantee.
- records/sample.npz stores h with shape (2048, 32). records/digests.npz contains SHA-256 hex strings in order. records/predictions_*.npz stores float32 logits with shape (2048, 24, 36). Repeated symbols give only 24,976 distinct sequences. The 2,048 original groups are the units of inference.
- records/per_group.npz contains all per-group inputs to the statistical analysis. records/results.json contains the unchanged decision, intervals, controls, descriptive sensitivities and evidence hashes. Its SHA-256 is eeb063d7903175e68751bd48fe35c331e4cf7107bb6c0ac091f5ee324854b137.
- oracle.py and independent.py implement a batched filter and an independent dense check. network.py handles checkpoint and symbol identity. permutation_score.py is the earlier reference scorer. Its module docstring describes that file in isolation. This bundle also ships the logits. measure.py implements the ablation, inference.py the paired bootstrap, and integrity.py the historical screen.
- Three gpt-6.2-sol workers separately implemented the simulation and reference controls, statistical analysis, and independent numerical verification. The run used the integrated code and tests listed in the freeze. The report, replay utility, diagnostics and this guide were added after the run.

## Interpretation of the statistics

Consider the 24 orderings of positions 25–28 of each history. At each position the four original symbols are treated as labeled items. The span of slot-by-item indicators has dimension 10 because row and column sums of a permutation matrix are fixed. Its orthogonal complement has dimension 14. An arbitrary sum of single-slot contributions, allowed to vary by group, lies in the span. Repeated tokens can reduce the effective variation.

Use the first circular harmonic of the 36 joint log probabilities. The normalizing constant vanishes because the six unit roots sum to zero. Let r and t denote the model and exact-filter coefficients remaining after subtracting their respective projections into that span. Average uniformly over the 24 orders and histories. The model reduces squared error against t by d = mean(|t|² − |r−t|²), relative to predicting zero residual. S = d / mean(|t|²) is scaled for readability. The planned decision uses the lower bootstrap bounds on d, one per fit. The 95% intervals on S are descriptive.

For the separate predictive question let q_i and p_i be oracle and model probabilities for the next horizontal observation, a_i the conditional probability of order i under the full process, and qbar and pbar the corresponding mixtures. For each group, G(p) is the sum over i and y of a_i q_i(y) log[p_i(y)/pbar(y)]. For the oracle, I = G(q) is the conditional mutual information at that group. The gap I − G(p) equals the qbar-weighted KL divergence between the order posteriors a_i q_i(y)/qbar(y) and a_i p_i(y)/pbar(y). This proves the ceiling. The ratio of mean G to mean I describes order gain relative to that ceiling. It does not measure accuracy.

After subtracting the fitted residual harmonic from the joint output logits, recompute the horizontal distributions. G_minus_removed compares each version to its own order mixture. direct_gain compares the original and edited horizontal log scores directly under q. Positive differences favor retaining the component. All six ordinary 95% intervals include zero. No equivalence margin was specified.

## Descriptive calculations added after the decision

For each fit concatenate the complex residuals and use the real part of the Hermitian inner product. Set ρ = ||r|| / ||t|| and c = Re⟨r,t⟩ / (||r|| ||t||). A single real multiplier a shared across histories and orders gives

    S(a) = 1 − ||t − a r||² / ||t||²
         = 2 a ρ c − a² ρ²
         = c² − (a ρ − c)².

Thus even a multiplier chosen on the test cases could achieve at most c², or 3.07% to 3.64% here. This is the empirical least-squares ceiling for one global scalar per fit. It places no bound on other transformations. Nothing was refit for the planned test.

The fraction of order energy is sum |r|² divided by sum |z − mean_order(z)|² for the corresponding coefficient z, and analogously for the oracle. Uniform order weights are used throughout this calculation. This yields 0.611% for the oracle and 0.0089% to 0.0111% for the models. The denominator is total variation of a single output harmonic across orders within groups. These fractions concern neither total predictive information nor variation of internal states.

The scientific contribution worth reporting is the separation between useful sensitivity to order and weak agreement with a specific nonadditive output component. The projection, log-score identity and scalar bound are standard mathematical tools. No claim of priority, Bayesian implementation or causal mediation by a hidden loop follows from this test.
