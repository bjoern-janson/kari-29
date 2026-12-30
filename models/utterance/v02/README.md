# Utterance v0.2 · Before language

Two agents see unrelated private readings of a reversible graph. Each can emit one pulse and toggle one link. Both get the number of links successfully cleared. **117 of 128 pairs learned a perfect convention.** All four possible ways to assign pulse polarities appeared. This is a new task, so scores are not comparable to v0.1.

## What happened

| Frozen policy or intervention | Both links cleared | Per link |
|---|---:|---:|
| Learned signals on held-out contexts | 92.55% | 96.28% |
| Force both pulses to zero | 24.49% | 49.69% |
| Independent draws matching sender frequencies | 24.68% | 49.68% |
| Invert both wires | 0% | 3.17% |
| Separately trained silent control | 11.12% | 33.70% |

All rows average 128 seeds equally. Each seed withholds 64 of 256 joint readings, four per row and column. Each reading pair occurs in 16 of the 4,096 graph states. The split holds out combinations, never an individual sensor value. The silent control exploits accidental correlations in the training complement. On all contexts its per-link score is exactly 50%, the theoretical silent ceiling for that metric. Full-grid joint accuracy is 25.88% silent and 95.75% live. Eleven live pairs failed to master the task. All eleven learned an imperfect partition on one side.

## What the pulses mean

[arena.js](arena.js) calls the repository engine on every four-site odd-law state. Let p and c denote previous and current link bits. A sees an opaque permutation of (p01,c02,c12,c01). B independently sees a permutation of (p02,c03,c13,c23). The agents receive no link identities or truth tables. Both emit before hearing. After one engine step A may flip 02 and B may flip 01. A hit means leaving the controlled link zero.

The evaluator can factor the required decisions into private contributions. XOR is written ⊕, AND as multiplication.

- A must toggle when (p02 ⊕ c03·c23) ⊕ c01·c12 is one.
- B must toggle when (p01 ⊕ c02·c12) ⊕ c03·c13 is one.

Thus A can tell B just p01 ⊕ c02·c12, and B can tell A just p02 ⊕ c03·c23. Neither pulse tells the listener which action to take without its local context. For example, when A's contribution is one, B should toggle if its local product is zero and leave the link alone otherwise.

**Why convergence was forced.** Hold B's reading fixed. Two A readings with opposite contributions demand opposite actions from B. If A sends the same pulse for them, B must fail on one. On the full grid both contribution classes occur and the channel has just two values. So perfect signaling must reproduce this partition up to a swap. The same proof applies in reverse. Each hidden contribution is balanced independently of the listener, proving the silent per-link bound. No claim of spontaneous discovery of a unique universal concept follows.

Among the 117 perfect pairs, the polarity counts for (A,B) were 29 direct/direct, 30 direct/inverted, 28 inverted/direct and 30 inverted/inverted. All flipped their actions on opposite incoming pulses at all 16 readings. This is evidence for causal use of context-dependent signals. Internal representations beyond these partitions, deliberate intent, syntax, self-correction and communication about communication were not tested.

## What was supplied

[agent.py](agent.py) stores three learned bits per reading, 48 policy bits per agent. A separate fixed encoder scrambles the sensor values. Each training sweep freezes B while A tries all eight emission/response plans, keeping the best team score by private reading, then reverses roles. Each candidate gets the same 192 reset contexts. Ties keep the incumbent if possible. Eight sweeps cost 24,576 joint reward evaluations per pair, excluding measurement and the silent comparison. The simulator batches equivalent states. Training scratch space is additional to policy memory.

This removes v0.1's candidate transformations, demonstration oracle and supplied word order. The designer still chooses the sensors, action timing, channel capacity, balanced task, resets and optimization procedure. These are external controllers in one-step episodes. The agents have no persistent conversational state. The environment is reversible before intervention. This experiment does not test continuous life inside it.

## Exploratory stranger test

Pair A from each seed with B from every other seed, preserving private encoders. On the full grid, mean joint success falls to 24.45%. The 16,256 ordered pairs reuse agents and are not independent trials.

A supplied diagnostic tests polarity using the total score at raw context (0,0). At 2 keep both inputs, at 0 invert both. At 1, reset and invert just A's input. If that scores 2, keep this change, otherwise invert only B's input. Test all other 255 contexts without further calibration.

Among 13,572 crossings of agents from perfect pairs, 3,308 worked perfectly before and all 13,572 after. The guarantee follows from the polarity proof. Across all pairings including failures, post-calibration joint accuracy on other contexts was 91.44%. The agents did not invent this diagnostic. A follow-up should test whether agents can detect an incompatible convention and negotiate repair without a supplied polarity switch.

## Reproduce

From this directory use Node.js, Python 3 and NumPy. [Protocol](protocol.md) · [Training and tests](run.py) · [Frozen policies](runs.json) · [Summary](results.txt)

```sh
python3 run.py > /tmp/utterance02.json
cmp runs.json /tmp/utterance02.json
python3 check.py | diff results.txt -
```

[check.py](check.py) independently derives both physical decisions, checks all intervention payoffs against Node, decodes saved policies and replays the stranger test. The complete rerun additionally checks the baselines.
