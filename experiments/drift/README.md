# Experiment 16 · Wrong model or changing world?

At a new input, a prediction error may mean an old theory was incomplete. A different answer on a repeated input rules out every fixed deterministic function of that input. This assumes a complete input, exact observation and no noise. With hidden state or noisy measurements, a disagreement alone cannot diagnose a law change.

## Test

Seven worlds, five monitors, 32 paired seeds and 640 paid queries per run. Each query asks for the ten force bits at a chosen five-site graph mask. Two frames are needed to advance the universe but the force depends solely on the current mask. This is a point-query experiment. An observer on a single trajectory might be unable to revisit the necessary input.

The three controls are the original one law, an added dependence on input bit zero for output zero, and an isolated exception in output zero at mask zero. Four tests permanently switch between rules at an unannounced call from 225 through 288. The monitor has no access to the evaluator's schedule. It retains Experiment 15's learner, discards evidence on alarm and starts again from the triggering observation. The experiment tests detection and relearning. It does not infer a precise historical switch time.

Both mistake policies react to a miss by a complete provisional model. The grace variant first requires 32 clean checks. The remaining policies only reset when the same input produces two answers. Periodic repeats a stored observation every eighth call. Reactive follows a prediction miss with up to eight nearby archived inputs, closest first. Combined gives reactive checks priority over periodic ones. Every repeat costs one call. Query counts exclude computation for selection.

## Results

Counts are runs. The broad shifts add an input, remove it or replace exactly-one with odd parity. Final exactness requires all 1,024 answers. A post-switch alarm by itself may be a guess.

| Policy | Controls with false alarm / 96 | Broad shifts with alarm / 96 | Broad shifts exact at end / 96 | Singleton alarms / 32 |
|---|---:|---:|---:|---:|
| Any miss | 96 | 96 | 0 | 32 |
| Miss after grace | 21 | 96 | 96 | 12 |
| Periodic | 0 | 96 | 95 | 3 |
| Reactive | 0 | 94 | 94 | 0 |
| Combined | 0 | 96 | 96 | 3 |

The raw miss rule raises alarms before the switch in all changing runs too. After one sample its constant model is complete, then it can reset repeatedly on every miss. The grace variant avoids that failure but all 21 false alarms occur in the stationary exception control.

| Combined policy | Median calls to alarm | Median calls to exact recovery | Median repeats over 640 calls |
|---|---:|---:|---:|
| Add dependency | 2 | 170.5 | 83 |
| Remove dependency | 3 | 129 | 83 |
| Switch to odd | 10 | 134 | 83 |
| Flip only mask zero | 280 among 3 detections | None | 81 |

The first changed call counts as one. The combined monitor spent more on insurance than reactive alone, which used a median of three repeats on each broad shift. On odd, the latter missed two shifts. The combined policy had zero false alarms across all controls and before all switches. This is expected under the exact deterministic assumptions.

For 23 of 32 combined singleton runs, the entire 640-call trace was identical to a world where the exception had always existed. Another six sampled zero before the switch but never revisited it afterward. The remaining three detected the change. No policy rebuilt the exact singleton table within budget. The learner still requires full coverage when all ten inputs become relevant.

## Why some changes cannot be diagnosed

Given any transcript with no conflicting repeats, define a stationary law by assigning every queried point its observed output and completing the rest arbitrarily. This law reproduces the transcript, including future query choices up to its end for a fixed seed. A conflicting repeat is therefore both necessary and sufficient to rule out unrestricted stationarity on this domain. More restrictive assumptions can support earlier guesses.

### Exploratory coverage bound

Fix a monitor seed and switch call c. Consider the trajectory of queries in the unchanged world. Let A and B be the sets of distinct inputs queried before c and from c onward. If the true change flips an answer at just one uniformly chosen input, the probability of witnessing a conflicting repeat is

    |A intersection B| / 1024 ≤ min(c − 1, 641 − c) / 1024.

This applies to the three evidence-based monitors, which retain every answer until the first conflict. Even for adaptive queries the first changed response must occur at that input. Until then the query schedule is the unchanged one. If the input was never queried before the switch, there is no contradictory pair to find.

Across the 32 switch times, mean detection coverage was 4.68% for periodic and combined and zero for reactive alone. A follow-up schedule queries 320 different masks then repeats them in the same order. It reaches the mean upper bound of 25.42% because every switch here occurs in the first half. This is a coverage benchmark, not an optimal policy for broad shifts or fast learning. It assumes no knowledge of the exceptional location. The main singleton trial fixes the exception at zero, so its empirical rate can differ.

## Reproduce

From this directory with Python 3 and Node, run

    python3 run.py
    python3 coverage.py
    python3 check.py

[Protocol and pilot amendment](protocol.md) · [Monitor](monitor.py) · [Driver](run.py) · [Trial records](results.json) · [Seed-zero traces](traces.json) · [Coverage](coverage.json)

Trace rows contain input, response, selection reason and alarm. Trial records store the first four alarms and total count. A null final error means abstention. Reported exact recovery is retrospective. The evaluator alone sees the complete truth table. Rechecks count scheduled repeats within an epoch. A fresh query after reset can revisit a discarded input.
