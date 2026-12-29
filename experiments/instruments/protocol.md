# Experiment 18 · Buying an observation point

Frozen before the main run. The motivating Rule 30 pilot already established a reflection ambiguity. No novelty or out-of-sample claim.

One black cell at coordinate zero, otherwise zeros on an infinite line. One hidden elementary cellular automaton rule drawn uniformly from integers 0–255. Synchronous updates, bit index 4L+2C+R. The hypotheses, initial condition, orientation and operation of a point sensor are known. The law and all future observations are hidden. The learner may simulate hypotheses. Include nonquiescent backgrounds.

32 live ticks. Observe center for free every tick. Before each tick, either wait or permanently install one additional probe at any nonzero integer offset from -32 through +32. It reads from that tick onward, with no backfill. At most one purchase. No interventions. Stop as soon as one candidate remains. No guesses.

Primary score is first unique tick, or 33 if unresolved, plus four per installation. This is a penalty for uncertainty, not actual elapsed time for an abstention. Compare center, immediate right neighbor, uniform random immediate placement (exact average), best single immediate placement, and a policy minimizing expected score via backward induction on the surviving hypotheses. Report purchases, exact identification, mean capped time and score. Sensitivity prices 0, 1, 8, 16, 32. Prefer fewer purchases on score ties and then nearest offsets, right first. The budget measures observations in ticks and installation cost. Model simulation and planning work are offline and unpriced.

Upper bound: expose all rows including the uniform exterior for 32 ticks. Report distinct histories and singleton rules. Separate forced six-tick center prefix with price four for Rule 30 and its reflection. Verify against independent dynamics and independently score policies. Distinguish finite evidence from infinite impossibility. This tests selection of a predefined probe, not invention of new hardware.
