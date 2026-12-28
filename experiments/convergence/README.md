# Experiment 05 · Does the same skill return?

28 December 2026 · [Protocol](protocol.md) · [Detector census](census.json) · [Individual trials](evolution.json) · [Follow-up controls](controls.json)

Imagine replaying a world without the lineage that acquired a skill. Would another lineage acquire it? We tested two narrower questions. In the original universe we can remove a capacity but cannot delete sites. In a separate model we can start over with different founders, at the cost of supplying evolution ourselves.

## 1. Can different sites do the job?

Across all five laws we checked 5,242,880 labelled states. For each state with exactly one [Experiment 04 detector](../formation/README.md), we toggled one contact between a detector site and an outside site in one frame. We followed each detector-free branch for a full cycle. A detector distinguishes a stationary link from alternating links while preserving the motion of the other three sites under all three test histories.

| Law | Initially free after edit | Ever detects | Shares one site | Shares neither | Gains among all detector-free states |
|---|---:|---:|---:|---:|---:|
| odd | 251,520 | 180 | 120 | 60 | 305 / 1,026,916 |
| one | 229,440 | 360 | 240 | 120 | 1,020 / 1,028,841 |
| any | 2,160 | 120 | 120 | 0 | 660 / 1,048,396 |
| even | — | — | — | — | 0 / 1,048,576 |
| idle | — | — | — | — | 0 / 1,048,576 |

**180 of 483,120** qualifying edits led to a disjoint pair, all outside the original orbit even after renaming. These are counts of edits, with repeated destinations. The new pair reads a different triple. Only the kind of computation recurs. No crossing edit restored the original pair. In contrast, editing its internal link preserved exchange symmetry and the original pair returned in 330/330, 1,350/3,390 and 60/360 eligible edits respectively for odd, one and any. Categories can overlap over time.

**Post hoc symmetry check.** Canonicalizing the ordered original and edited states together under 120 permutations leaves one case under odd and two under one. One case is common to both laws. Every successful disjoint pair was already interchangeable before the edit. The dynamics conserve this symmetry. Even unlimited time cannot manufacture that prerequisite here.

**Replay.** Open [example.json](example.json) in the root viewer. Under odd, sites 3 and 4 work in (28, 1008). The branch removes link 0–3 from the previous frame. No detector works at (24, 1008). Step once to (1008, 24), where sites 1 and 2 work. The viewer shows the graphs. The census scores the counterfactual histories.

## 2. Can two lineages acquire the same skill?

Each eight-site graph supplies a stream of observations of one link. Two constant founders, always zero and always one, independently mutate their eight-bit tables. They never see each other. Each must beat the best memoryless predictor by at least 26 correct predictions over 512 future steps. The baseline gets to choose after seeing the answers. Both founders initially fail by construction.

| Law or stream | Possible for any table | Both pass with selection | Both pass with drift | Both pass with different predictions | Both transfer |
|---|---:|---:|---:|---:|---:|
| odd | 3 | 0 | 0 | 0 | 0 |
| one | 103 | 79 | 0 | 38 | 46 |
| any | 128 | 123 | 2 | 59 | 125 |
| even | 3 | 0 | 0 | 0 | 0 |
| idle | 0 | 0 | 0 | 0 | 0 |
| fair coins | 2 | 0 | 0 | 0 | 0 |

All columns count worlds out of 128 per row. The same 128 initial mask pairs are used across laws. Under one, 37 of the 79 successful pairs ended with identical tables. Under any, 64 of 123 did. Different tables sometimes make identical predictions.

**Post hoc controls.** Transfer evaluates both final selected tables from the next seed (wrapping around) on each destination, including failures at the source. It can exceed within-world success. A fixed rule copying the preceding input passed 91 worlds under one. Inverting that bit passed all 128 under any. This makes sense when many pairs have a common neighbor. The next link is then the inverse of its previous value by the engine's own equation. A one-bit regularity can explain the strongest result. We did not establish that every successful table uses that rule.

**Conclusion.** With the same hardware, task and mutation budget, changing the law changed whether this skill was useful or even attainable. Selection repeatedly found solutions in two settings. The unmodified universe showed rare replacement with inherited prerequisites. Neither test establishes inevitable intelligence, spontaneous evolution, technology or recursive improvement.

## Reproduce from the repository root

Use Node 20+ with no packages. The test recomputes every saved result, replays the witnesses and independently rescores the final predictors. The detector classifier is shared with Experiment 04.

```sh
cd experiments/convergence
node test.js
# Regenerate in this order
node census.js > census.json
node evolve.js > evolution.json
node controls.js > controls.json
```

The [plan](protocol.md) was committed locally before running and published together with the results. Symmetry grouping, transfer and fixed lag rules were added after seeing the primary counts.
