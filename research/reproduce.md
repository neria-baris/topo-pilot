# Reproducing the results

[Programme](../README.md) · [Register of claims](claims.md)

What can be rerun from this repository alone depends on the result. We list the cases in order of effort.

## A minute, with Python and NumPy

The replay of the order study checks file hashes, regenerates the histories, recomputes the decision from the stored predictions of three networks, and compares it with the published record.

```sh
python -B research/order-study/verify.py
```

With `--full` it also loads the three networks, recomputes their predictions, and repeats the topological measurements. This needs `torch`, `scipy` and `ripser`. The [guide of the study](order-study/README.md) lists the other checks, among them those of the intervention analysis and of the theorem on joint forecasts.

The figures of these pages that are drawn from data are rebuilt from the records by the standard library alone.

```sh
python research/figures/make_figures.py
```

## Minutes, with the project installed

```sh
python -m venv .venv
.venv/Scripts/python -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.lock -e .
```

The lock file was made on Windows with Python 3.10. On Linux and macOS the interpreter is at `.venv/bin/python`. The exact and sampled computations about the hidden worlds need no trained network.

| Result | Command or entry point |
| --- | --- |
| Certified ratios, ceilings, torus against cylinder against square | scripts in [`tools/theory_exact/`](../tools/theory_exact/), described in its [README](../tools/theory_exact/README.md) |
| Orientation | [`tools/d1_seam/`](../tools/d1_seam/) |
| Dehn twist | [`tools/x2a_stage0/`](../tools/x2a_stage0/) |
| Holonomy | [`tools/x6_stage0/`](../tools/x6_stage0/) |

## Hours, on a CPU

The first experiment, with its 17 networks, runs from the command line in stages. It took about four and a half hours of training on the original machine.

```sh
topo-pilot stage S0
topo-pilot stage S1
```

and so on to `S8`, followed by `topo-pilot report`. The complete list with durations is in the [record of the experiment](../docs/archive/README-experiment-record.md), and the stages are described in [`docs/STAGES.md`](../docs/STAGES.md).

## Not reproducible from here

The later studies of trained networks (memory, use, holonomy, radius) have their code and protocols in [`tools/`](../tools/) and [`docs/protocols/`](../docs/protocols/), and their outcomes in [`records/`](records/README.md). Their checkpoints, activations and histories are in an archive of many gigabytes outside the repository, and the programs check that archive before they run. The code can be read, its tests can be run, and the outcome files can be compared with the text. Except for the three networks of the order study, the analyses cannot be repeated from here without retraining.

The two later manuscripts can be checked from here. Their packages, [`topology-study/`](topology-study/README.md) and [`uncertainty-study/`](uncertainty-study/README.md), contain the weights, protocols, programs, tables and logs, and their READMEs give the commands that check the tables without training. The same holds for the exploratory [matched-target study](matched-targets-study/README.md). [Availability of materials](materials.md) lists what exists for each study, and where.

## How the studies were controlled

Each registered study has a protocol fixed before its data were read, separate training, validation and test histories, a decision rule with named outcomes, and tests written from the protocol independently of the implementation. The protocols carry hashes, and the programs refuse to run if the files have changed. The [decision log](../state/DECISIONS.md) keeps the choices and corrections in order.
