# Experiment 18 · Where would you put a second sensor?

An observer knows the 256 possible elementary cellular automata and the initial condition, one black cell on an infinite white line. It sees only the center. It can pay once to add a persistent point sensor at an offset of its choice. The unknown rule is fixed. No noise, resets or access to earlier readings from the new sensor.

## Rule 30

The optimal policy for a uniform prior and a price of four watches the center for four updates. Six rules remain (30, 62, 86, 118, 175, 245). It buys a sensor at **+3 before tick 5**. After that reading only 30 and 175 remain. Tick 6 identifies 30.

When forced to watch only the center for six updates, the learner has two candidates left, 30 and 86. It puts the sensor at **+1 before tick 7**. The new reading is zero for 30 and one for 86. Left and right have equal value for this pair. The tie convention selects right.

Reflection exchanges the left and right arguments of the local truth table, mapping Rule 30 to 86. The initial condition equals its own reflection. By induction the two histories remain reflections, so the center can never distinguish them. This proof applies for all time. Other counts below are finite. The test does not address the asymptotic complexity of predicting Rule 30.

## All rules, 32 ticks

Minimize mean first identification tick, charging 33 for unresolved cases, plus four per installation. Equal weights over 256 hidden rules. Lower scores are better. The random baseline averages all 64 noncentral locations exactly. No method guesses among surviving candidates.

| Policy | Identified | Installations | Mean score |
|---|---:|---:|---:|
| Center | 7/256 | 0 | 32.281 |
| Immediate random | 23.51% | 256/256 | 32.997 |
| Immediate +1 | 66/256 | 256/256 | 29.664 |
| Best immediate (+3 or its reflection) | 72/256 | 256/256 | 29.199 |
| Adaptive | 62/256 | 108/256 | 28.152 |

The adaptive policy trades ten identifications for 148 fewer installations compared with the best fixed placement. At price zero it matches that fixed policy. At price 32 it never buys. The allowed sensor type, cost function and candidate laws were supplied. This is optimal selection within that menu. Offline planning and model simulations are unpriced.

The planner partitions candidate rules by their predicted center readings. At each decision it compares waiting and continuing optimally in each child with buying at each of 64 offsets. Once installed, the remaining cost is determined by first distinguishing observations. The recursion sums absolute tick penalties across hypotheses and breaks ties by fewer purchases, then nearer locations, right first. The saved policy is a tree of center prefixes, with integer leaves for purchases and null for termination.

## When more sensors cannot help

Even observing every cell produces only 143 distinct histories through 32 ticks. Just 118 rules are individually identifiable. All distinctions seen over this horizon already appear by tick 4. For example, Rules 0 and 128 both erase the lone cell and remain blank forever. They differ only on neighborhood 111, which that preparation never presents.

### Exploratory change of initial conditions

Two different permissions were tested after the main run.

* **One preparation, eight readings.** Enumerating finite seeds up to translation and trimming exterior zeros finds two shortest spans, 10111 and 11101. For 10111, eight consecutive cells see neighborhoods 000, 001, 010, 101, 011, 111, 110, 100. One update therefore reveals all eight bits. A shorter span of length L cannot work in one tick because at most L+2 neighborhoods touch the seed, plus the exterior 000.
* **Two adjacent sensors, four preparations.** Place 0001, 0100, 0111 and 1101 in turn at coordinates −1 through +2, reading coordinates 0 and +1 one tick after each reset. The four pairs of truth-table indices are (0,1), (2,4), (3,7), (6,5). Their concatenated answers distinguish all 256 rules. Eight binary readings meet the worst-case information lower bound since seven offer at most 128 transcripts. The price of preparing or resetting a world is outside the main model.

## Reproduce

Run from this directory using Python 3, with no external packages.

    python3 run.py
    python3 seed.py
    python3 reset.py
    python3 check.py

[Protocol](protocol.md) · [Results](results.json) · [Policy](policy.json) · [Per-rule records](trials.json) · [Short seeds](seeds.json) · [Repeated preparations](reset.json)

Trial array index is the hidden rule. Fields are capped identification tick, purchase tick, offset and final candidate count. Zeros in the middle two fields mean no purchase. The checker simulates the expanding cone and uniform exterior independently, replays the policy, and recomputes optimal prices using longest shared prefixes of sorted transcripts. It also checks both follow-up designs. The simulator preserves nonquiescent backgrounds, including rules with a nonzero output for 000.
