# What the circle remembers

Retrospective calculations for topo-pilot, 12 December 2026. The review is unblinded. The scripts use completed evaluation cohorts only. No original decision is changed. This bundle contains aggregate results and analysis code, with no checkpoint, hidden trajectory, full local store or pending-study payload. These older measurements require the historical local archive to reproduce from scratch. The parent directory provides a separate self-contained replay of the order experiment.

## Reading order

1. See the [revised paper](../paper/Topo-Pilot-Article-v4.1-EN.pdf). Inspect audit_full.csv for the per-model numbers behind its principal comparison. Run `python -B verify_tables.py` for a portable consistency check of the enclosed summaries. This check does not need the project or third-party packages.
2. For the original panels, compare check_loop_final.csv with e4_output_check.csv. The former verifies cohomology at the measurement radius. The latter uses rotation- and reflection-invariant angular agreement with sampled hidden x. A post hoc output-only reference knows the physical centers.
3. For context effects, history_audit.csv contains suffix, weighted and order-insensitive controls and the original paired-response diagnostic. memory_profile.csv uses a different set of rows and the stored internal phase. pairs.txt reconstructs the signed readout and paired responses. Their denominators are different.

## Replay from the existing local archive

Use Python 3.10+ with NumPy. The loop calculation also needs SciPy and ripser (tested with ripser 0.6.15). The full output calculation needs CPU PyTorch with weights_only support (tested with 2.14.1+cpu). Use the absolute path to the archive parent as ARCHIVE and to its main checkout as CHECKOUT. Keep all Python files together. Use default assertions. Each script prints its results to standard output. Only run on trusted local weights.

```text
python -B check_loop.py CHECKOUT
python -B e4_output_check.py CHECKOUT
python -B history_audit.py ARCHIVE
python -B memory_profile.py ARCHIVE
python -B pairs.py ARCHIVE
python -B output_baseline.py ARCHIVE
```

The --oracle-only option for output_baseline.py skips model inference. All scripts are read-only with respect to the archive. The published tables are from a Windows CPU run. Tiny floating-point differences are possible. The script output_baseline.py uses an independent implementation of the forward pass and the exact posterior. It checks canonical emissions against the training artifacts and the selected models’ predictions against the first 128 stored pair contributions per seed. It reconstructs the preregistered phase comparator on all four cohorts. It does not refit the original coordinate.

## Interpretation of audit_full.csv

Each group contains 3,072 of the original final evaluation histories, shared by three fixed model fits. Original = w0, selected = w*, slow = lo, noisier = mid. The original emission width and interior holding probability were 1.25 and 0.2. Slow changes only the holding probability to 5/6 in the canonical process. The selected and noisier settings keep 0.2 and change width to 1.75 or 2.0. Naming permutations are inverted. The highest-noise follow-up had no eligible endpoint and was excluded, as documented in job 0264. No inference about that missing endpoint follows. These are distinct trained models with separate data across settings.

- **q** is the exact distribution of the next symbol given 32 observations. **qK** uses the last K and a fresh stationary prior. Under the stated process qK is the conditional expectation of q given the suffix. It minimizes expected logarithmic loss over prediction rules restricted to that suffix. The oracle is given the generative law. A transformer had to learn from samples.
- **KL_nats** is average KL(q || p), where p is the row's predictive distribution. **gain_K** is average KL(q || qK) minus KL(q || p), or equivalently the mean of q dot log(p/qK). The difference is paired by history. A positive population gain rules out prediction based only on the suffix. A negative gain does not imply that the model ignores older history.
- **response_K** is the mean of (q - qK) dot log(p/qK). For any fixed suffix-only p this has expectation zero. For each row, gain equals response minus KL(qK || p). This is an algebraic identity. It explains how a model can respond to the relevant residual and still lose on net. It does not isolate the causal effect of any channel. For the selected world the three response_8 values are 0.00378 to 0.00390 nats, yet gains are negative. This is separate from the paired ratio used in the earlier study.
- **C4** is mean dot(unit phase, m32 - m4), called Delta4 in the other tables. On model_output rows this phase is extracted from predicted probabilities with known token centers. It is distinct from the measured internal chart. The two chart_C4 columns carry the original lower and upper sample means under adversarial completions, before sampling uncertainty. Missing entries are inapplicable. For the selected model 620301 the observed coverage is 3,071/3,072. In mid the counts are 3,070, 3,071 and 3,071. A short human review overstated coverage in the selected world. The decision calculation already handled it.
- **expected_cosine** is mean dot(u, m32) for a unit direction u, which integrates out latent-state sampling. **alignment_with_m32** compares unit directions alone. **excess_cosine_loss** measures the shortfall from the full posterior direction. Neither is the rotation-optimized sampled score A from the original panels.
- **alpha**, **beta** are A and B in the PDF's Fourier calculation. The exact vector error bound concerns oracle predictions. The script verifies the one-step decomposition on all 144 states and the two-step identity on the stored histories. In the selected setting the error in reconstructing m32 - m4 from the two next-distribution vectors under the same map is at most twice 0.00004762. This is not an error bound for a trained model or for a normalized angle.
- **se** fields are ordinary sample standard deviations divided by the square root of the row count. The chart shows paired descriptive intervals over histories. They do not measure training-seed uncertainty or adjust for exploration. World selection, previous use of the evaluation data and examination of multiple suffix lengths constrain inference. Do not pool seeds as independent rows.

## Topology check

The signed integer lift of the leading mod-47 representative has zero triangle defect at the working radius. Its reduction mod 2 has no consistent vertex potential, hence it is nontrivial. A separate vertex-potential check on its difference from the actual leading mod-2 representative succeeds on every edge in every panel. This last check matters because 19 of the 24 complexes have more than one active mod-2 loop at this radius. The result concerns the measured complexes and the chosen representatives. Different panels do not come with a canonical identification of their generators. Three of the graphs have two components, so a free phase offset per component exists. The agreement calculation reproduces the stored least-squares convention.

## Evidence map

- [Main checkout at the reviewed revision](https://github.com/neria-baris/topo-pilot/tree/6b4fdc45f554aeb8a3ec7b5eabeb729dc79dc4bd). Start with PREREGISTRATION.md, reports/E2/summary.md, reports/E3/summary.md, reports/E4/interpretation.md and docs/proposals/CIRCULAR_BASELINE_AUDIT_REPORT.md. E4 reran one original fit on the same machine. All 307 shared artifacts matched, but the registered check failed on a missing historical timing record.
- The local agent-handoff/jobs subdirectories contain review.md or the referenced final record. History and validation decisions are in 0057, 0136, 0196, 0237 and 0264. Source data are k4b-store, hwsc-store and the two completed worlds of hwsg-store (stages S7 and S8), hwsd-store/stages (S3, S4, SCORE and SUMMARY), and hwsu-store/stages/E2. The internal-angle and matched-history tests in the selected setting share models and use different histories.
- For the original rotation task and the failed attempts to isolate phase, see 0044, 0115 and 0167, the c2-readout-store and c2nd-store S5 arrays, and the published X4F feasibility report. The rotation changes observation 31. The matched-history task fixes observations 29 through 32. The feasibility branch in hwsu-store/stages/OF dropped the projected-share endpoint. No model share for that later task was measured.
- For side studies see 0033, 0099, 0155, 0289 and decision D-081. For the pending study see 0305, owner addendum 49, 0321/review.md and 0321/owner_question.md. Local branch hwbm-impl was at aeea594. No sealed payload was used.
- Operational detail belongs in a reproducibility appendix. The paper should report the original negative, unavailable and inconclusive decisions. New controls and the eight-symbol comparison were chosen after previous results were available.

## A possible short-paper abstract

We study a transformer trained on noisy observations of a hidden random walk. A persistent loop distinguishes a cylinder from a square under smooth observations, and an associated angular coordinate tracks position beyond the last symbol. We verify the relation between the persistence and coordinate measurements directly on the original complexes. The observation operator makes the first circular moment almost recoverable from the next-symbol distribution alone. In a retrospective analysis, an order-insensitive control outperforms a posterior-direction reference on a history-dependence score while estimating direction less accurately. Across four completed settings, all twelve networks respond to evidence preceding an eight-symbol suffix, yet only six outperform the optimal predictor restricted to that suffix. At fixed emission width, slowing the walk raises the predictive cost of the restriction about 43-fold. These findings separate the geometry of a learned variable, its sensitivity to history and the predictive value of access to older evidence. The contribution of the loop itself to that value remains unresolved.
