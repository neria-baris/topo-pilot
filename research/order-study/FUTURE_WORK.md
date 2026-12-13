# Future work

This project ends with version 4.1 of the article (14 December 2026). The ideas below are kept for a separate future project. None of them belongs to this project and none has been run.

1. **Registered replication of the radial response.** Train new models and repeat the scaling of the loop's radius under a plan fixed in advance, with the symbol order corrected, random planes as controls and a calibration of the response history by history. The corrected values in the article are exploratory until this is done.
2. **A test of belief beyond prediction.** Use targets that the next-step forecast does not determine, for example pairs of reachable histories with equal next-step forecasts and different posteriors. The hidden coordinates enter the joint forecast of two observations with weights of 10⁻³ to 10⁻⁵ in the five environments, so the test needs a very accurate predictor or an environment chosen to make these weights large.
3. **Environments designed for identifiability.** Choose the emission width and the stay probability to maximise the smallest singular value of the joint-forecast operator, and derive that value analytically. The proof in `internal/JOINT_FORECAST_THEOREM.md` gives the rank and leaves the conditioning to numerical computation.
4. **A two-step training target.** Train a predictor on the joint forecast of two observations and ask whether the coordinates that single forecasts hide (the sixth moment and one combination of the third) become represented.
5. **Where uncertainty is carried.** Locate the information about the spread of the belief outside the plane of the loop, and separate the radius from the norm of the state by an intervention that changes one and holds the other.
6. **Necessity and scope of the circle code.** Test whether the prediction needs the code, and repeat the measurements at other positions and layers.
7. **The two-channel study.** The design in [NEXT_EXPERIMENT.md](NEXT_EXPERIMENT.md) changes which harmonic of the posterior predicts the observable future. Only its finite mathematics has been run.
8. **The full belief.** Extend the identification result from the marginal along the periodic axis to the belief on all 144 cells, where the closed boundary of the other axis removes the shift symmetry.
9. **Other architectures, sizes and worlds.** All results here come from one small architecture and one family of worlds.
