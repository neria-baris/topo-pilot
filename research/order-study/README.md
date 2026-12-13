# Learning the Circle, Representing Uncertainty

13 December 2026 · Version 4 of the manuscript, with offline replay of the order study and of the exploratory intervention analysis

[Paper in English](paper/Topo-Pilot-Article-v4-EN.pdf) · [Referee synthesis and proposed study in English, 5 pages](paper/Topo-Pilot-Review-and-Design-EN.pdf) · [Experiment design in English](NEXT_EXPERIMENT.md) · [Prospective order-test plan](standalone/PLAN.md) · [Protocol of the exploratory intervention analysis](bridge/PROTOCOL.md)

## What we learned

1. **A periodic coordinate is recoverable in a particular regime.** In the original smooth cylinder condition, the leading persistent loop follows physical horizontal position. A readout of the output with access to the physical emission centers scores higher on all 24 original panels. The axis-permuted control failed to show the original cylinder–square contrast. A single coordinate cannot identify the global topology of a generator.
2. **Uncertainty is accessible.** On the same 2,048 unmodified slow-walk histories used as the bases for the order test, a Gaussian kernel probe of the last residual state predicts posterior entropy over 144 states with pooled out-of-fold R² of 0.679–0.684 at regularization 0.001. The exact next-symbol law gives 0.955. The median rank correlation of posterior and predictive Hellinger distances is 0.9948. That similarity makes geometric alignment poorly diagnostic of which variable a network computes. The probe is exploratory and sensitive to regularization.
3. **Order has small, measurable value.** Three fixed models reduced squared error on one nonadditive harmonic by 2.28–2.71% relative to a zero residual. The locally prespecified lower bounds on the improvement are positive. Each network's gain from order relative to its own averaged output reaches 82–84% of the oracle's order information. Removing the measured harmonic from output logits has inconclusive effects. This provides no causal evidence that a hidden loop carries that gain. The internal studies in item 5 did not measure this residual.
4. **The comparator changes the interpretation.** On the same horizontal task the networks incur 6.0–6.4 times the forward KL loss of an exact predictor given the outside context and unordered four-symbol block. In a separate post-hoc fit, additive item-by-slot logits retain 99.44% of the oracle's order gain (paired history bootstrap interval 99.40–99.48%). Each fit uses all oracle answers within one group. It measures approximability and says nothing about learning this rule from examples.
5. **The internal circle code was tested directly in separate studies fixed in advance.** In three models from the original environment, exchanging a six-dimensional linear code tied to the loop carried about 85% of the response of the prediction to a shifted history (registered outcome: used, 3 of 3; 0.84 to 0.94 over the registered projectors). In three environments, including the slow walk, the loop's coordinate carried information from before the last four observations (3 of 3 models each). In the original environment the same quantity is below the fixed margin for the exact filter itself, and in the noisiest environment the coordinate could not be constructed for one model.
6. **One registered statistic of the final study is void.** The final study of nine models scaled the radius of the loop by ten percent and registered the response of the prediction relative to an exact Bayesian reference. Its code compared the network's prediction in each model's own order of symbols with the reference in canonical order. The registered responses (−0.009 to 0.038 against a required 0.10) therefore do not measure agreement with the reference, and the statement of the previous version of this package, that scaling the radius did not produce the registered response, must not be read as a finding about the networks. The registered record is unchanged. Statistics that do not depend on the order of symbols stand: the registered ordering of prediction entropies held in more than 99.9% of eligible histories, and the sample permitted no conclusion on whether the radius carries certainty.
7. **Exploratory: rotating and scaling the loop both move the prediction in the Bayesian direction.** With the symbol orders matched, in the same nine models and on the same histories, rotating the loop moved the prediction in the direction of the exact filter's response to a rotated first moment (direction agreement 0.92 to 0.95, response 1.20 to 1.27 of the filter's in six models), and scaling the radius moved it in the direction of the filter's response to a changed certainty (agreement 0.73 to 0.87, response 0.47 to 0.56). Random planes gave no such agreement. A plain change of temperature agrees with the radial reference equally well (0.82 to 0.83), so agreement in direction alone does not distinguish the radius from any sharpening; the radial response is nevertheless not a temperature change (cosine 0.47 to 0.57), and after the temperature response is removed it still agrees with the filter (0.68 to 0.86). The mean change of the prediction's entropy is 25% to 29% of the filter's. The analysis was written after the outcomes of the final study were read, was amended once after one model's output, and was repeated on fresh histories. It needs a registered replication on new models.

These results leave the full posterior, a sufficient predictive code and richer representations compatible with the evidence. The proposed [two-channel study](NEXT_EXPERIMENT.md) changes which posterior harmonic predicts the observable future. The oracle has 72 versus 36 distinct predictive laws at matched average entropy. Only the finite mathematics has been run.

## Run the checks

From this directory with Python 3.10+ and NumPy installed, run

```sh
python -B verify.py
```

This checks audit and weight hashes, verifies historical table identities, runs the original 19 tests and four additional tests, regenerates the same sample, checks commitments, replays the planned analysis from stored logits and compares recomputed controls and oracle calculations to the released JSON. The holdout consists of 2,048 groups of 24 labeled orders per fit. Repeated tokens give 24,976 distinct sequences. The original history is the resampling unit. It then recomputes the statistics of the exploratory intervention analysis from per-history terms and recomputes the tables of the registered internal studies from copies of their accepted records (see the next section).

For the CPU inference and geometry checks, install the extra dependencies in an isolated environment and run

```sh
python -B verify.py --full
```

The full run was developed with Python 3.10.6, NumPy 2.2.6, PyTorch 2.14.1+cpu, SciPy 1.15.3 and ripser 0.6.15. It also evaluates all 147,456 model inputs from the three portable NPZ parameter sets and compares the entropy probes, distances, persistent classes and angular scores with the archived results. Tiny floating-point differences are expected across platforms. Both modes run offline with assertions enabled and leave the frozen records alone. Run times depend on the CPU.

## What can and cannot be reproduced for the new studies

| Study | In this package | Reproducible here | Not reproducible here |
| --- | --- | --- | --- |
| Exploratory intervention analysis (rotation and scaling of the loop) | [Protocol with its amendments](bridge/PROTOCOL.md) and a [glossary of its terms](bridge/GLOSSARY.md), [analysis script](bridge/bridge.py), [results](bridge/bridge_results.json), per-history terms for nine models (`bridge/bridge_rows_*.npz`), the same for fresh histories (`bridge/fresh/`), [verification script](bridge/bridge_verify.py) | Every reported response A, direction agreement C and size G at the main intervention size, their bootstrap intervals with the recorded seeds, the values with the normalisation scale frozen, the entropy ordering, and the check that the registered responses are reproduced in the registered symbol order: `python -I -B bridge/bridge_verify.py bridge` and `python -I -B bridge/bridge_verify.py bridge/fresh` | Running `bridge.py` itself: it needs the project's internal analysis code and the nine checkpoints. Values at the other two intervention sizes, the random-plane controls, the support fractions and the entropy terms are in the results file and are not recomputable from the per-history terms. |
| Exchange study of the circle code | Copies of the accepted report and bounds (`internal/exchange_study/`) | The shares under the four registered projectors and the visible and null-space parts: `python -I -B internal/check_tables.py` | The study itself: code, histories and models are outside the package. |
| Final study of the radius | Copies of the nine accepted outcome records (`internal/final_study/`) | The registered responses, intervals, entropy ordering and retention, and their agreement with the raw-order reproduction of the exploratory analysis: same command | The study itself, and its representation statistics beyond the stored point estimates and intervals. |
| History-dependence studies | Numbers in the paper only | Nothing | Everything; reported from the project's accepted records. |

## Evidence map

| Files | Purpose and limits |
| --- | --- |
| [Historical audit](audit/README.md) | Derived tables and scripts from completed cohorts. The older raw training and activation archive is external. The public replay checks the consistency of those tables. The release removes a machine-specific default from the archive argument in `pairs.py` and updates the audit guide and its checksums. |
| [Frozen study](standalone/README.md) and [results](standalone/records/results.json) | Original local plan, code, model identities, synthetic histories, model logits, digests, decision and bootstrap. The commitment predates sampling locally and has no third-party timestamp. The original archive is required to repeat the historical overlap screen. |
| [Inference](checkpoints.py) and [parameter hashes](weights/SHA256SUMS.txt) | Float32 weights for three existing slow-walk fits, with the symbol permutations from the frozen records. The inference command needs no training data or original archive. |
| [Order comparisons](matched.py) and [results](matched.json) | Retrospective common comparator and KL projection. [Independent marginal fitting](ipf_check.py) checks 58 groups against Newton optimization. |
| [Loop measurements](same_cohort.csv) and [geometry](geometry.json) | [Topology](same_cohort.py) and [probe code](geometry.py) on the same original-order histories, four panels of 512 per fit. The angle target here is posterior direction. The historical audit instead compares to sampled physical position. |
| [Finite design](oracle_design.py) and [checks](oracle_design.json) | Enumeration of 216 reachable posteriors. No network results for the proposed task. |
| [Intervention analysis](bridge/) and [registered records](internal/) | See the table above. |
| [Paper](paper/Topo-Pilot-Article-v4-EN.md), [response](paper/Topo-Pilot-Review-and-Design-EN.md) and [sources](source/) | Earlier revisions followed three independent AI critiques, two by Sol and one by Luna. Version 4 was read by one further critique from each. These are editorial checks. No journal or conference has reviewed this manuscript as part of this work. |

The manuscript explicitly separates the older gates, the prospectively specified statistics, and analyses chosen after seeing the data. The historical failed reproducibility gate stands. The additional analyses reuse observed cases and cannot establish generalization to new training seeds. No pending-study data are included.

To regenerate the English Markdown, HTML and SVG files from the text, numeric tables and 34 bibliographic entries, run `python -B source/build.py`. The supplied PDFs are print versions of the HTML. The PDFs and sources in this directory supersede the earlier drafts and revisions.
