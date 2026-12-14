# 6. What the prediction uses

[Programme](../README.md) · previous: [Memory and order](05-memory-and-order.md) · next: [Belief, forecast and uncertainty](07-belief-forecast-uncertainty.md)

A circle can be present in the states of a network and play no part in its predictions. It might be a by-product of training that the output layer ignores. To decide this, one has to change the circle and watch the prediction.

## What was done

In the three networks trained on the original cylinder, we fixed a linear code of six dimensions that carries the first three harmonics of the loop's angle. For each history we built two others, in which all observations but the last are shifted by one column of symbols around the ring, forwards in one and backwards in the other. We then replaced the code of one of these by the code of the other and left the rest of the state as it was. The response is the change of the prediction along the change of the exact forecast. The question is how much of the full response, obtained when the whole state is exchanged, is already obtained from the six numbers. This kind of intervention is known as an interchange, or activation patching.

Four controls accompany the exchange. The same replacement is made in random subspaces of the same size, and in an earlier layer. It is also made in an altered copy of each network, whose output layer was edited so that it ignores the circle code exactly while the code stays in the state. Finally, everything except the code is exchanged.

## What was found

| Intervention | Share of the full response of the prediction |
| --- | --- |
| Exchange of the circle code | 0.85 in all three networks |
| The same, in the layer before | 0.84–0.85 |
| Exchange of a code fitted to the direction of the exact filter | 0.87–0.88 |
| Everything except the code | 0.14–0.15 |
| Random subspaces of six dimensions, 32 for each network | 0.00–0.15, median 0.04–0.05 |
| The circle code, in a copy of the network edited to ignore it | 0.02–0.03 |

The share varies between 0.84 and 0.94 across the projections that had been fixed as alternatives, and the number 0.85 depends on the one chosen. On this world, more than half of the response of the prediction to a shifted history thus passes through six coordinates tied to the circle, which is what the registered rule asked. The last row is a check of the method. When the output layer ignores a code that is still present and decodable, the measured share is close to zero.

Rotation overshoots. Turning the code by one column of cells, or 30 degrees, moves the prediction by 1.33–1.35 times the amount by which the exact forecast moves, and turning it by two columns by 1.18–1.20 times. This part of the study was descriptive, and the ratio need not equal 1 even for a network that uses the circle perfectly, since only the code is turned. The [next page](07-belief-forecast-uncertainty.md) compares rotation and scaling in other networks and with another reference.

## What did not work

Two earlier attempts to establish the same thing failed, and they explain the form of the one that succeeded.

The first tried to erase the circle and compare the damage with that of random erasures. Linear erasure removed what a linear probe can read, and a nonlinear one still recovered the mean direction with $R^2$ of 0.998. Among 10,000 random erasures none caused a comparable disturbance, and so there was nothing to compare with. The causal question was not reached.

The second replaced the angle by that of another history along a fitted circle. The angle moved as intended, but quantities that should have stayed fixed moved as well, far above the tolerance set in advance. The study stopped at its calibration stage with no answer.

The first intervention did not remove the angle completely, and the second disturbed quantities that should have stayed fixed. In the exchange between two histories, each of the two parts that are combined is produced by the network itself.

## Evidence

| Statement | Status | Where |
| --- | --- | --- |
| Exchange of the code carries the response | registered, supported in 3 of 3 | [protocol](../tools/c2_readout/PROTOCOL_C2_v2.md), [record](records/use/exchange.json) |
| The code dominates its complement; the method returns almost nothing in edited copies that ignore the code | registered, supported in 3 of 3 | [protocol](../tools/c2_nd/PROTOCOL_C2ND_v1.md), [record](records/use/removal_and_complement.json) |
| Erasure with matched damage | registered, stopped at feasibility | [report](../docs/proposals/X4F_FEASIBILITY_GATES_REPORT.md) |
| Replacement along a fitted circle | registered, inconclusive | [`tools/c1prime/`](../tools/c1prime/) |

## Connections and open questions

The exchange shows that the six coordinates are used and does not say what they represent. [Page 7](07-belief-forecast-uncertainty.md) takes up this question by changing the direction and the radius of the loop separately. The dependence on old observations, on [page 5](05-memory-and-order.md), was found in other worlds than the one used here.

It is open whether the exchange carries the same share in the slow and noisy worlds. The old part of the angle was shown to be present there, and its passage through the circle into the prediction was not tested. We do not know why the response to a rotation is larger than that of the exact filter, or how much of the excess comes from turning the code alone. Nor do we know where in the network the circle is first computed, since only the last two layers were intervened on.
