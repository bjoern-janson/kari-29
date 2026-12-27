# Experiment 02 · What can a history reveal?

27 December 2026 · Exact enumeration under the five original laws. No engine changes.

An observer sees every link in each frame but cannot recognize a site in the next frame. The law and site count are known. What can this observer reconstruct, even given unlimited time?

## A three-site experiment

Use the any law. A single link creates no common-neighbor pair, so the two frames simply exchange places. Here are two initial states.

| History | Previous | Current | Subsequent behavior |
|---|---|---|---|
| A | 0–1 | 0–1 | The same link persists |
| B | 0–2 | 0–1 | The link alternates |

Every image is a single link and an isolated site. The initial states cannot be related by one consistent renaming. In A the two frames are identical, in B they differ. Even an infinite film of shapes cannot distinguish them.

Add link 1–2 to the current frame in both histories. [Load this edited snapshot](probe.json) in the viewer and press +1. The two current graphs start identical. The new path makes 0 and 2 share a neighbor, toggling 0–2 in the previous frame. A has two links at the next tick. B has none.

**What access did we add?** Targeting the never-used edge requires cross-frame information. There is also a test without it. Pick either missing current link uniformly and add it. A always yields two links. B yields zero or two with equal probability. An empty result identifies B in this two-case setup. Seeing two links is inconclusive. The intervention changes the history and its statistical advantage does not imply perfect passive reconstruction.

## Symmetry is conserved in the full state

A symmetry here is a site permutation preserving both frames simultaneously. For every permutation p, the transition T commutes with p because shared-neighbor counts are unchanged by renaming. Thus every symmetry of s is a symmetry of T(s). Applying the same argument to the inverse proves the converse. Even the specific permutations in the symmetry group are conserved. This holds for any reversible equivariant law.

A single picture can conceal that fact. In B, each picture admits an endpoint swap. No nonidentity permutation preserves the two pictures together. At five sites every individual graph still has a nonidentity symmetry, yet **7,168 of 10,688** two-frame classes have none. This is a count of classes under consistent renaming, with each class counted once.

## How long is enough?

The first observation is the previous frame and the second is the current one. At five sites there are 34 possible single-frame shapes and 1,156 two-picture sequences. The table counts complete two-frame states up to one consistent renaming. There are 10,688 such classes for each law.

| Law | Frames until all distinguishable classes separate | Distinct infinite shape sequences | Initial classes uniquely identified |
|---|---:|---:|---:|
| odd | 10 | 10,605 | 10,543 |
| one | 11 | 10,545 | 10,447 |
| any | 14 | 10,610 | 10,555 |
| even | 10 | 10,662 | 10,644 |
| idle | 2 | 1,156 | 136 |

Under any, [these two histories](example.json) agree in shape through frame 13. Frame 14 has six links in both. The sorted degrees are 1,2,3,3,3 versus 2,2,2,3,3. In the viewer, the current panel at tick zero already shows frame 2, so advance 12 times. The viewer keeps labels and draws the prior links too. The hypothetical observer only sees the solid graph up to renaming.

## Exact stopping criterion

Enumerate the two-frame classes by applying all simultaneous permutations. The dynamics permute these classes. Initially group them by first-frame shape. At each refinement, group by the pair of current group ID and successor group ID. After k observations two states share a group exactly when their first k observed shapes match. Refinement never merges groups. Once their number stops increasing, every member of each group goes to the same successor group. Induction then guarantees equality of all future observations. Finite reversible dynamics also make every sequence periodic from the start.

In [results.json](results.json), counts lists group counts for successive prefix lengths up to stabilization, singles counts final groups of size one, and lastSplit is a witness requiring the final observation. Rigid counts classes with only the identity symmetry. Every count is exact within the enumerated model and observer. No claim about physical time or scientific priority follows.

## Reproduce from the repository root

```sh
node experiments/visibility/survey.js
node --test experiments/visibility/test.js
python3 experiments/visibility/check.py
node cli.js trace 1 experiments/visibility/probe.json
node cli.js trace 13 experiments/visibility/example.json
```

The Python check uses sets of neighbors, canonicalizes the previous graph first and then its partner under the remaining permutations, and compares explicit strings of shapes through one step beyond each reported horizon. The Node tests also check the interventions and the frame-14 degree sequences.
