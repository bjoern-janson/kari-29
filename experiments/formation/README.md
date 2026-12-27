# Experiment 04 · Can a detector appear without being placed?

27 December 2026 · Exact five-site census · [Plan and post hoc checks](protocol.md)

**A working configuration can appear during a run. Every detector that preserved the target in this search used a pair of sites that were already interchangeable at the start.** The law can bring that pair into a useful configuration. It cannot create the exchange symmetry, because the transition is reversible and commutes with every site permutation.

We searched all 1,048,576 labelled initial states under each of the five existing laws. All ten possible pairs can be the detector. No site is marked for the engine. We still choose a target family, a two-site detector, the meaning of its link and an external success test. This is a question about a specific capacity of a state, not evidence that an agent set out to build an instrument.

## A replay with a six-step wait

Open [start.json](start.json) in the viewer. Under any, no pair in this state or the next five states passes even the unlimited-time test below. After six updates the two masks are (11, 20). Sites 1 and 2 now work as the detector. Their exchange symmetry was already present in (24, 7).

At tick 6 the target sites 0, 3 and 4 have link 0–3. With the same instrument contacts, test three possible previous target links.

| Previous target link | Previous mask | Current mask | Detector link 1–2 six steps later |
|---|---:|---:|---|
| 0–3, stationary | 7 | 20 | Present |
| 0–4, actual history | 11 | 20 | Absent |
| 3–4, other alternative | 515 | 20 | Absent |

[read.json](read.json) pairs the actual history and the stationary comparison at tick 6. Step forward six times to read them at tick 12. The initial unedited state returns at tick 14. The detector test becomes available and then unavailable during an orbit that repeats forever. The target's own projected motion was already alternating before the test became possible. What changes is the ability to respond to all three hypothetical histories with the same preparation.

## What counts as a detector?

For a pair of sites, call the other three the target. Require one target edge in each frame. In three evaluator copies, vary only the previous target edge. Hold every detector bit, cross-link and the entire current frame fixed. Demand that the target edge stay stationary or alternate exactly as prescribed forever in every copy. One of the three copies is the actual state. The copies do not feed anything back into the engine.

- **Tick 3** was the primary test. The internal detector link must give one bit for the stationary case and the opposite bit for both alternatives at tick 3.
- **By 8** allows a common tick from 1 through 8.
- **Pulse** requires the internal link to appear at some time in one class of histories and stay absent forever in the other. The two alternating histories must agree on whether a pulse occurs.
- **Unlimited** allows any output sequence that differs between stationary and each alternating history. The two differences can occur at different times. This post hoc test includes the other three.

### Number of labelled states with at least one passing pair

| Law | Tick 3 | By 8 | Pulse | Unlimited | Can ever reach unlimited |
|---|---:|---:|---:|---:|---:|
| odd | 5,560 | 19,080 | 270 | 21,660 | 21,965 |
| one | 4,775 | 17,755 | 540 | 19,735 | 20,755 |
| any | 0 | 180 | 0 | 180 | 840 |
| even | 0 | 0 | 0 | 0 | 0 |
| idle | 0 | 0 | 0 | 0 | 0 |

For example, 660 starting states under any lack the capacity now but eventually exhibit it. All 840 belong to 120 cycles. None of those cycles has it at every tick. Under odd, 2,235 of the 2,450 cycles that ever qualify have the same pair qualify at every tick. Each count weights labelled states or cycles as stated. These are not independent samples or estimates for larger universes. Even is a control because its isolated dynamics already violate the stationary/alternating requirement.

## What did the dynamics inherit?

Across the unlimited tests there are 22,320 + 20,340 + 180 = 42,840 passing state–pair assignments across the five laws. All pass the following additional check. Swapping the two detector sites leaves both frames exactly unchanged. No such restriction was in the search. If P is that swap and T the transition, PT = TP. Since T is invertible, P fixes a state if and only if it fixes its successor. Thus the relevant symmetry extends through the entire orbit. The necessity of the swap for these detectors was checked only in this finite search. Its conservation follows for every size.

**Control.** Repeat the tick-3 test allowing the detector to disturb the target. For a fixed detector pair, the three-target-edge choices in each frame and seven other bits per frame give 147,456 eligible labelled states. Under odd, 34,560 pass, including 33,984 without the swap symmetry. With preservation required, only 576 pass per pair and all are symmetric. The restriction concerns reading while preserving the original process. The control does not isolate a unique mechanism for every failure.

**Why no accumulation?** Every orbit is a cycle. For any state property, entrances and exits balance around that cycle. Uniform probability over all initial states remains uniform. These laws permit temporary readiness but cannot increase its prevalence from a uniform ensemble. A restricted starting distribution could behave differently.

## Verification

Run from the root using Node 20+ and Python 3.10+.

```sh
node --test test.js experiments/*/test.js
python3 experiments/formation/check.py
node experiments/formation/survey.js
node experiments/formation/control.js
node cli.js trace 14 experiments/formation/start.json
```

[Main results](results.json) · [Control](control.json) · [Enumerator](survey.js) · [Independent check](check.py)

The enumerator classifies one reference partition across all edge choices and transports its successful assignments to all ten pairs by permutation. It walks every orbit. Full-period comparisons suffice because the states are reversible. Two streams of periods p and q agreeing over p+q ticks agree forever, since a q-step shift then preserves all p phases of the first stream. Python independently uses neighbor sets, compares streams through their least common multiple, and walks positive orbits backwards. Tests check symmetry of every marked pair directly and replay the witness.

In results.json, cleanPerPair counts preparations (the current target edge and both frames of the seven other bits) that preserve the target in all three trials. Each preparation gives three actual states. Assignments count passing pairs with multiplicity. Passing counts states once. Reachable counts all states on touching cycles. MaxWait counts updates until the next passing state for states that can reach one. Witness pair indices use the engine's zero-based lexicographic link order. Control counts are per fixed pair.
