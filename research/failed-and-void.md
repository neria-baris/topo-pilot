# Failed and void results

[Programme](../README.md) · [Register of claims](claims.md)

Several studies of the programme ended without the result they were built to find, and one result was withdrawn. We collect them here, since they say what the positive results do not cover and since most of them changed the design of what followed.

## The withdrawn result

Nine networks were tested on whether scaling the radius of the loop moves the prediction as a change of certainty in the exact filter would. This registered comparison returned a negative verdict. The two predictions it compared had been stored with their symbols in different orders, one in the network's private order and one in the canonical order. In the order that was used the two differed by 1.4–5.9 nats, and in the matching order by 0.0035–0.0046. The verdict is void. It was not replaced by a registered one, and the corrected numbers on [page 7](07-belief-forecast-uncertainty.md) are exploratory. Two registered statements of the same study do not use the faulty comparison and stand.

## Hypotheses that were rejected or not supported

We had expected the loop to wait for the use of history. The raw score rose before the first sign of history use in all three networks on the cylinder ([report](../reports/E3/summary.md)).

We had expected a warped cylinder to be learned later than a flat one. The delays were 250, 0 and 0 steps, where at least 250 had been registered for every pair ([record](records/learning/kernel_pair_verdict.json)).

We tested whether the network's circle exceeds what the forecast requires, and the test failed in every sample. We have no evidence of knowledge of the world beyond the task ([paper](../papers/topology-of-prediction/You-Spin-Me-Round-Twice.pdf), Section 6).

We tested whether a joint target makes the direction of the belief more readable. The sign that the other target ignores was nearly as readable from networks trained without it, with $R^2$ of 0.97 against 0.99 ([manuscript](../papers/circle-and-uncertainty-followup/Learning-the-Circle-Followup.pdf)).

The cylinder and the Möbius strip were not learned well enough to be compared. Two networks failed the criterion of learning, so the questions about their representations were never asked ([record](records/learning/learnability.json)). A successor study was [designed](../docs/proposals/D2_LEARNABILITY_DIAGNOSTIC_V1.md) and not run.

## Studies that ended without a decision

In the non-abelian world the response to the order of crossings was weak, and one control network responded to the same designed histories, and two others to a second family. A further study left this behaviour unexplained ([record](records/beyond_homology/holonomy_trained.json), [second record](records/beyond_homology/holonomy_placebo_check.json)).

Replacing the angle along a fitted circle disturbed quantities that it should have left alone, by 0.29–0.39 where 0.02 was allowed. In the comparison with 32 random planes of the same size, only 6, 0 and 4 were usable in the three networks, where 28 were needed ([record](records/use/replacement_along_circle.json)).

In the noisiest world, the loop of one of the three networks did not give a valid angle, at 0.517 against a required 0.80. The [record](records/memory/noisiest_sensor.json) gives the outcome, and this number is from the internal review of the run.

The first attempt to measure old memory stopped before any score was released. The graph on which the angle is computed was disconnected at the scale fixed in advance, and the rules allowed no second attempt. The next study fixed a better reading of the angle first ([record](records/memory/first_attempt_feasibility.json)).

Memory beyond eight symbols could not be tested in the original world. The mean distance between the direction vector of the full filter and that of the filter limited to eight symbols is 0.0093, with an upper bound of 0.0095. This bounds the covariance that any network could show, and it is below the margin of 0.01. No network was examined.

A search for histories with equal one-step and different two-step forecasts found no suitable pair in four samples of 16,384 histories ([report](../docs/proposals/X4B2_COVERAGE_REPORT.md)). The world on [page 3](03-beyond-homology.md) was built so that such pairs exist.

An attempt to erase the circle and compare the damage with that of random erasures stopped for lack of a comparison. No random erasure among 10,000 was comparable to the targeted one, and the erased angle could still be recovered by a nonlinear reader ([report](../docs/proposals/X4F_FEASIBILITY_GATES_REPORT.md)).

## Two failures of method

The clean rerun of the first experiment, which repeated one of its 17 training runs on the same machine, reproduced all 307 shared files exactly, but one timing record had never been written in the original run. The rule counted this as a failure, and the check is recorded as failed ([record](../docs/archive/README-experiment-record.md)).

In a separate pilot called Three Graphs, described on [page 7](07-belief-forecast-uncertainty.md), a planned test of whether a network composes two moves of its world was found to be solvable exactly without composition. No network was trained on it, and the confirmatory stage was cancelled.
