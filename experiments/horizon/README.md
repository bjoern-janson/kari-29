# Experiment 22 · Does a wider strip settle alternation?

**No through width 33.** For every width from 1 to 33, the free exterior in [Experiment 21](../tails/README.md) allows an alternating center with a left neighbor that never settles into a period. This is a result about the strip test. We have no such trajectory from the single black cell, and no proof of survival at every width.

## What survives when we add one cell?

| Right cells | Recurrent states | Cyclic components | Loop lengths | First impossible transition of each loop one cell wider |
|---:|---:|---:|---:|---:|
| 32 | 4,109,649 | 16 | 220, 192 | 11, 24 |
| 33 | 6,345,650 | 18 | 214, 198 | 15, 10 |

Transition 0 goes from the initial row to the next. Both width-32 examples break at 33. The search found replacements there, and both replacements break at 34. We did not classify width 34.

## A small, directly checkable certificate

Each stored integer encodes the center in bit 0 and the right cells in successive bits moving outward. In each pair of loops A and B the starting row is 3920 and the last transition returns to that row. The center alternates every tick. With center C, nearest right bit R and next center C', the required left bit is C' XOR (C OR R). At tick 68 the two walks imply 0 and 1 respectively.

Both AB and BA therefore take 412 ticks, start and end at the same row, and have different left outputs at offset 68. Concatenate these blocks freely. For example, choose BA at square block indices and AB elsewhere. Reading every 412th output at offset 68 recovers the square indicator, which has infinitely many ones and unbounded gaps. An eventually periodic output would have an eventually periodic sampled subsequence. Thus the strip admits a non-eventually-periodic left output. Projecting the width-33 example onto any smaller positive width preserves the outputs and legality.

[check.py](check.py) uses the Rule 30 truth table to test all updates including loop closure. To test a one-cell extension, start with both possible new bits. At each step keep only values producing the recorded last-cell update and evolve them with either exterior bit. An empty set proves the recorded walk is impossible at that width, even without requiring the extra cell to close the loop.

## Why this leaves an infinite gap

Two walks starting in the same width-k state with the same prescribed center agree on the first k left outputs. At time t they still agree through right cell k−t, by the radius-one update. Thus a split at a fixed offset d is impossible once k exceeds d. The same two walks cannot serve as a uniform proof with a common growing starting row and fixed split time. Different walks with later splits could exist at every width. Even then the differences might disappear in a limit.

The missing step is to bound how often the nearest right cell can change the implied left output under a **consistent** exterior. A further increase in width alone does not establish that bound.

## Search and reproducibility

[scan.py](scan.py) extends only vertices lying on cycles at the preceding width. A wider closed walk projects to a narrower closed walk, so this pruning preserves every cyclic vertex. For each candidate we try both exterior bits and retain cyclic strongly connected components. Singletons cannot loop because the center flips. [loops.py](loops.py) searches the largest component for equal-depth paths with different outputs, then finds return paths. Failure of that search would be inconclusive. [compare.py](compare.py) checks all recurrent vertices, component counts and ambiguity against Experiment 21 through width 12.

From this directory run with assertions enabled.

```sh
python3 check.py       # standard library, reads loops32.json and loops33.json
python3 compare.py     # NumPy and SciPy
python3 loops.py       # regenerate both examples and results.json, several GB of RAM
```

Search traversal can select different loops across library versions. The reported transition indices refer to the committed examples. See the [protocol](protocol.md), [census](results.json), [32-cell walks](loops32.json) and [33-cell walks](loops33.json).
