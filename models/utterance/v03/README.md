# Utterance v0.3 · Babel

**One bit of memory per partner was sufficient to reuse the right convention.** On 4,032 first meetings, joint success grew from 25.05% on turn one to 93.30% on turn three. On meeting those strangers again it was 94.02% on the first turn. Agents starting fresh scored 24.98% on that same turn.

These are results for a specific binary coordination problem. The original policies are frozen. The agents can change how signals pass through them. We supplied stable partner IDs, two distinct roles, the update program family and centralized selection. The selected programs execute locally with no mismatch labels, individual feedback or designated calibration scene. The agents never have to infer identity or invent the training algorithm.

## How the repair works

The search selected programs 435 for A and 433 for B. Both leave emitted pulses alone. Both use their partner bit to decide whether to invert the received pulse. They begin with the original interpretation.

| Partner bit | Score (links cleared) | A's next bit | B's next bit |
|---:|---:|---:|---:|
| 0 | 0 | 1 | 1 |
| 0 | 1 | 1 | 0 |
| 0 | 2 | 0 | 0 |
| 1 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 |
| 1 | 2 | 1 | 1 |

A single score of one cannot identify who misinterpreted a signal. Starting from zero, A alone changes. If the result gets worse, A switches back and B changes instead. An ordinary action therefore serves as a diagnostic even though the next scene can be different.

For two agents from perfect v0.2 pairs, each direction needs a fixed inversion or none, by the [v0.2 partition argument](../v02/README.md). Every scene gives one point for each correct interpretation. The four possible score sequences from new memory are 2-2-2, 1-2-2, 1-0-2 and 0-2-2. At turn three all are correct and stay correct. The 1-0-2 case temporarily sacrifices both goals. No evidence of deliberate experimentation is needed to explain it.

Identical deterministic programs see the same scores and keep equal states from the same start. With bijective gates the same net inversion then applies to both directions. A constant gate loses information necessary for perfect play on the full grid. Thus an identical pair cannot perfectly fix a one-direction mismatch in this model. Randomization, richer observations or unequal starting states would change the argument.

## Held-out evaluation

We used v0.2 seeds 0–63 to select programs and 64–127 for the test. Each of the 64 A agents meets its original B, then each of the 63 others, then repeats the tour. Every meeting lasts six turns. The 4,032 ordered stranger pairings reuse agents. The counts are a census of this cohort, not independent samples.

| Control | New turn 1 | New turn 3 | Perfect on grid after meeting | Home return turn 1 / 64 | Stranger return turn 1 |
|---|---:|---:|---:|---:|---:|
| Frozen v0.2 | 1010 | 1007 | 878 | 61 | 1007 |
| Identical program, indexed | 1010 | 1937 | 1748 | 60 | 1945 |
| Separate programs, one global bit | 1153 | 2581 | 2377 | 1 | 1131 |
| Separate programs, fresh each meeting | 1010 | 3762 | 3540 | 61 | 1007 |
| Separate programs, partner-indexed | 1010 | 3762 | 3540 | 62 | 3791 |

Each grid test freezes the two current bits after six turns and checks all 256 joint readings. All 3,540 crossings of the 60 perfect source lineages passed under indexed memory. The other 492 crossings failed at least one context. All 60 original perfect pairs succeeded immediately on returning home. The fresh control did too. Returning to a stranger is the more informative memory test because the default already suits home. Base skills cannot be erased by construction. The global control shows that carrying over an inappropriate interpretation can mask them.

In an exploratory [order check](order.txt), 16 seeded relabelings of the rotation schedule retained the same 3,540 perfect crossings and third-turn successes in that subgroup. Global memory gave 1–6 immediate home successes out of 64. This is a stress test of the selected programs, not a separate optimization for the global memory limit.

## Search and costs

Each role has 1,024 possible programs. Six bits encode the next state for each state-score combination. Four encode two unary Boolean maps for the alternate state, one per wire. The default state passes both wires through. The search evaluates 1,048,576 combinations on the same 64 unfamiliar training meetings, six draws each. It reuses action outcomes for identical gate combinations. Four pairs tied at 637 of 768 team points. The lowest numbered pair won the tie. The best common program scored 534. No test cases were used to choose among ties.

At deployment each agent uses its 48-bit v0.2 policy plus a ten-bit rule and up to 64 bits for partners, excluding the fixed sensor encoder and identity/addressing machinery. The original v0.2 calibration algorithm is absent. Its inversion trick remains expressible within the supplied gates. This demonstrates learning a convention adapter in a restricted search space. It does not demonstrate general translation or awareness of another mind.

## Reproduce

From this directory with Python 3, NumPy and Node.js, using the saved v0.2 policies and original graph engine.

```sh
python3 experiment.py > /tmp/babel.json
cmp results.json /tmp/babel.json
python3 audit.py
python3 order.py | diff order.txt -
```

[Protocol](protocol.md) · [Programs](babel.py) · [Selection and evaluation](experiment.py) · [Counts](results.json) · [Independent scalar replay](audit.py) · [Order test](order.py)

The scalar audit derives rewards from the two graph equations, replays both selected training scores, checks indexed outcome counts and verifies the four compatibility cases. The full search rerun checks optimality within the stated family.
