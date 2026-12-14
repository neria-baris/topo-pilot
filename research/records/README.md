# Outcome records

These files are the accepted machine-written outcomes of the studies, one per study, so that the numbers on the research pages can be checked against what the programs returned. They were copied from the project's archive, which also holds activations, checkpoints and logs and is too large for this repository.

A record marked *verbatim* is a byte copy of the archived file. In a record marked *redacted* some entries with local paths or internal messages were removed, and no number was changed. An *extract* keeps only the fields that bear on the outcome. The last column gives the first 16 digits of the SHA-256 of the archived file. Field names are those of the programs, and the protocol in the study's directory defines them.

## Memory

| Record | Study | Copy | SHA-256 of source |
| --- | --- | --- | --- |
| [original_world](memory/original_world.json) | old observations, original world | verbatim | `1571b08b316e3906` |
| [world_sweep_oracle](memory/world_sweep_oracle.json) | choice of a world by the exact filter | verbatim | `bd460cee5bf28668` |
| [pilot_wider_sensor](memory/pilot_wider_sensor.json) | two training pilots in that world | verbatim | `974f059f82aec530` |
| [wider_sensor](memory/wider_sensor.json) | old observations, wider sensor | verbatim | `f2b8a6785317282a` |
| [slow_walk](memory/slow_walk.json), [ratio](memory/slow_walk_ratio.json) | old observations, slow walk | verbatim | `784cdd15977c3159`, `c669e70861aa5294` |
| [noisier_sensor](memory/noisier_sensor.json), [ratio](memory/noisier_sensor_ratio.json) | old observations, noisier sensor | verbatim | `b5ccc6d212f66102`, `878a7c2c4ea9cd64` |
| [noisiest_sensor](memory/noisiest_sensor.json) | old observations, noisiest world | verbatim | `8fc5c34001f70afa` |
| [onset_in_training](memory/onset_in_training.json) | when the dependence appears | verbatim | `478f7a077887f755` |
| [old_history_moves_prediction](memory/old_history_moves_prediction.json) | effect of old observations on the prediction | redacted, 2 entries | `9955f63366561f2f` |
| [first_attempt_feasibility](memory/first_attempt_feasibility.json) | first attempt, stopped before scoring | verbatim | `ac2084a9c94c7861` |

## Use

| Record | Study | Copy | SHA-256 of source |
| --- | --- | --- | --- |
| [exchange](use/exchange.json) | exchange of the circle code | verbatim | `2daeb7bb34085695` |
| [removal_and_complement](use/removal_and_complement.json) | complement of the code, and copies edited to ignore it | verbatim | `f692207fddbb46c2` |
| [replacement_along_circle](use/replacement_along_circle.json) | replacement along a fitted circle, stopped at calibration | extract | `f3d8a206cbda9eb3` |

## Beyond homology

| Record | Study | Copy | SHA-256 of source |
| --- | --- | --- | --- |
| [orientation_oracle](beyond_homology/orientation_oracle.json) | cylinder and Möbius strip, exact | verbatim | `174b1e194b51fd33` |
| [dehn_twist_oracle](beyond_homology/dehn_twist_oracle.json) | two tori and a Dehn twist, exact filter | verbatim | `285bc6ca317a73a7` |
| [holonomy_oracle](beyond_homology/holonomy_oracle.json) | holonomy, exact | extract | `e7846911b33d5c06` |
| [holonomy_trained](beyond_homology/holonomy_trained.json) | twelve trained networks | redacted, 8 entries | `90be2081487c0285` |
| [holonomy_placebo_check](beyond_homology/holonomy_placebo_check.json) | the control network that responded | extract | `dea2bd775e287d6f` |

In the files on holonomy, `NA` denotes the labels $(a,b)$, `ZC` the labels $(c,c)$, `AB` the labels $(a,a)$ and `TRIV` the trivial labels of the [note](../proofs/holonomy.md).

## Learning

| Record | Study | Copy | SHA-256 of source |
| --- | --- | --- | --- |
| [learnability](learning/learnability.json) | can one recipe learn orientation | redacted, 1 entry | `8183af6f5064fe21` |
| [kernel_pair_result](learning/kernel_pair_result.json), [verdict](learning/kernel_pair_verdict.json) | flat and warped cylinder | verbatim | `0a911ef7d2ccdcfc`, `227c2c8f2cbed60d` |

The records of the first experiment are summarised in [`reports/`](../../reports/), and those of the order study are part of its [replay package](../order-study/README.md).
