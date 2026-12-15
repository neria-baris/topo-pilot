# TOPO-PILOT · TP41-F1 · private author package

This is the final bounded follow-up to “Learning the Circle, Representing Uncertainty”, v4.1. Nothing was submitted, uploaded to a venue, or pushed to GitHub. The anonymous-layout typeset paper is in paper/main.pdf. This archive is for the author: code copyright notices and legacy material identify the original project. Do NOT upload this ZIP unchanged to a double-blind venue. Verify rights, prior-publication status, current formatting and author policies first. Use a genuinely blinded archive under appropriate rights; do not strip obligated license notices without permission. The main PDF is an author's copy generated in TMLR preprint mode, with identity withheld.

The review/ directory contains the single simulated AI referee report, the one response and editorial diff, the pre-review hashes and a Hebrew decision memo. Check the current venue's rules on disclosure of substantial AI assistance in research, code, manuscript writing and simulated review. No human referee is implied.

## Evidence and scope
- Exactly four A fits and two paired P/J seeds (four B fits): 8 training runs, 2 experiments, one controlled continuation, same architecture. No tuning runs, replacements, stopped pilots or changes to decisions. Synthetic histories only.
- PROTOCOL.md and core.py/net.py were locked before training. Local clock and hashes are audit aids, **not** third-party registration. Analysis code was separately hashed before any study evaluation. The historical audit can precede these locks and is not an independent confirmatory sample.
- LOCK.sha256 digest: cab976e95ed695d3ef54ff6a7d40c2f60e11a4521e11140ec155e7b310c82c7e.
- ANALYSIS.sha256 digest: 41b605c71dd7a4eb70943d5dffd3750d723a46df94fab3813648e81acfab3397.
- preflight.log, analysis_lock.log, lane*.log and monitor.log are the actual timing and resource records. The two lanes each used one low-priority CPU worker; a separate CPU evaluator checked available memory/load before running, at lower priority. The first model began at 13:48:57 UTC and the last weight was saved by 13:59:11 UTC, 14 Dec 2026. The numerical evaluation continued independently. A host-specific monitoring script was used to schedule the historical run and is neither needed nor included for portable reproduction.
- The supervised harmonic plane is not a rediscovery of the historical unsupervised chart. The controlled continuation is not a joint-forecast fit on the unchanged cylinder. Paired decoders operate on half-differences; omitted information in the ideal product target may survive in model errors, token embeddings and residual paths.
- Current data/output claims follow the protocol as written. A training run uses a reduced schedule. Differences against the historical study do not estimate an effect of training duration or establish a general law over seeds.

## Reproduction levels (Python 3.12.16, Linux x86-64)
Minimal checks require only NumPy; scripts assume the release directory as the working directory. For model replay use the training environment versions below (the independent NumPy-only row check also worked with NumPy 2.3.5); newer libraries or CPU kernels may give slightly different floating-point values. Training determinism across platforms is not guaranteed. No GPU or network is needed once dependencies are present. Use an isolated environment.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install numpy==2.5.5 scipy==1.17.0 matplotlib==3.10.8
    python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
    export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
    sha256sum -c MANIFEST.sha256
    python -B verify_rows.py
    python -B core.py check
    python -B figures.py
    (cd paper && pdflatex -no-shell-escape main && pdflatex -no-shell-escape main)

For a clean numerical replay without touching the original outputs:

    mkdir replay
    cp core.py net.py analyse.py solver.py verify_rows.py PROTOCOL.md LOCK.sha256 ANALYSIS.sha256 replay/
    cp -r models replay/
    (cd replay && python -B analyse.py 841301 841302 841401 841402 842101 842102 && python verify_rows.py)

To reproduce training rather than reuse stored weights, start with a clean directory:

    mkdir fresh
    cp core.py net.py analyse.py solver.py verify_rows.py PROTOCOL.md LOCK.sha256 ANALYSIS.sha256 fresh/
    (cd fresh && python -B core.py check && python -B core.py 0 1 2 3 4 5 6 7 && python -B analyse.py 841301 841302 841401 841402 842101 842102 && python verify_rows.py)

The compute order within each original training lane was 0,2,4,6 and 1,3,5,7. Jobs have independent seed resets and no cross-run model transfer. Do not use Python -O. Compare each JSON to the released JSON; check individual flags, not just pooled averages. No full second training run is part of this release.

## Data dictionary
models/*.npz are float32 PyTorch state dictionaries in NumPy arrays; .loss records one mini-batch cross-entropy per update. Seed and arm in filename. Loader uses allow_pickle=False. No optimizer states needed for inference. Prefixes are generated deterministically, not sampled at replay from a changing source.
- A results/841*.npz: test = canonical 4096×32 prefixes; M1 = real, imaginary; uncertainty = posterior entropy over 144 states; plane = two coordinates; actnorm, LNscale; keep = common feasibility mask. Keys *_dp and *_dq = signed plus-minus probability differences on that mask. *_ACG_i = history-level projection, cosine, gain. temperature = output-temperature difference. certainty_* and entropy_* are 4096 predictions for the named controls.
- B results/842*.npz: test prefixes with paired prefix obtained by (test+18)%36. TV is paired posterior total variation. M1 equals the half-difference. joint, dpP and dpJ are HALF-differences on 36 probabilities (unlike A). M_* are test predictions of the fixed paired probes. JSON reports both forecasters under the seed, including analytic moment readout and gains.
- The JSON files give bootstrap intervals and control summaries. Recomputing every statistic, including individual entropy ordering and random-plane nulls, requires inference from the stored weights; the PDF rounds values. verify_rows.py independently computes key published quantities from stored row data, without fitting anything.

## Historical audit
Original source: https://github.com/neria-baris/topo-pilot/tree/2b2729df68cd736d1276b32ea60eaae82234407e/research/order-study . The upstream Hebrew v4.1 PDF had 35 pages, 1,206,455 bytes and SHA-256 4701c957810a817319ba64f23f12d31741703a39ff129b673ba2f91830c8aef5. The supplied Hebrew attachment was read directly, matched by version, size and content; the pinned English manuscript and tabulated source govern formulas. No assertion of an attachment byte hash without a separate binary comparison.
- Legacy directory includes the original pinned offline replay, unchanged except that paper PDFs are omitted to avoid confusion. Legacy inference is possible for three slow-walk weights only. The nine archived intervention term sets allow recomputation of summary metrics, not all the original interventions. 
- legacy/verify.log records the run through all checks except the final panel comparison, initially blocked by missing ripser; legacy/check_panels.log records completion of that remaining check after installation. Paths in logs are redacted. To reproduce after installing ripser==0.6.15 persim==0.4.3 scikit-learn==1.8.0:

    (cd legacy/order-study && python -B verify.py --full)

- net.py inlines the upstream architecture and dataclass config, substituting local exceptions. solver.py contains the original damped Newton method. The software is covered by LICENSE. TMLR style files were retrieved from JmlrOrg/tmlr-style-file (see paper/tmlr-license.txt). LaTeX can be built from source using standard TeX Live with Latin Modern, Natbib and AMS support. For the actual anonymous submission mode remove [preprint] and verify the resulting PDF and supplementary anonymity before sending.

