# Experiment 21 · Can a periodic center hide a nonperiodic neighbor?

**Result.** For Rule 30 from one black cell on the infinite white line, no eventually repeating center cycle can consist of isolated zeros separated by odd runs of at least seven ones. The runs may have different lengths. This includes cycles of arbitrarily large least period. The proof uses a finite five-cell calculation below. It does not cover alternation, for example. No claim of novelty.

## Why the law matters

Take the 524,288 bits from Experiment 20 and follow them with zeros forever. Every reported state count remains identical, as checked on the original prefixes. The sequence is now eventually periodic. What rules this out for the real center is the update law. Write L, C, R for the left, center and right bits. Then

    C(t+1) = L(t) XOR (C(t) OR R(t)).

**Two adjacent columns cannot both eventually repeat.** Suppose L and C repeat with common period P after time T. The equation solved for L works at every site. Applying it one site farther left repeatedly forces every column to the left to have period P from the same T. But the black left edge advances one site per step into white space. At site −(T+P) the value is zero at T and one at T+P. This contradiction uses the actual initial state. For related prior work see E. Jen, [Aperiodicity in one-dimensional cellular automata](https://mathworld.wolfram.com/Rule30PrizeProblems.html) (1990), discussed by MathWorld.

## Infinite family certificate

Assume a periodic tail with the stated gaps. At each zero record the five sites immediately to its right as an integer, nearest bit least significant. Allow either possible exterior bit independently at every step. This contains every true trajectory, even though it also permits inconsistent exterior histories.

Let Z and O be the one-step relations on these 32 states for center zero and one. Let R(m) be Z followed by m copies of O. This maps one zero's state to the next when there are m intervening ones. [family.py](family.py) checks two facts with exact finite sets.

1. R(11) = R(15). Composing both sides with O repeatedly gives R(m) = R(m+4) for all m ≥ 11. Thus the union for every allowed gap is exactly the union for 7, 9, 11 and 13.
2. In that union the only vertices on directed cycles are 0, 2, 6, 10, 14, 16, 18, 22, 26 and 30. All are even.

An infinite path in a finite graph eventually visits only vertices on cycles, since a vertex outside cycles cannot recur. Hence R(t), here meaning the nearest right **bit**, is eventually zero whenever C(t) is zero. When C(t) is one the right bit is irrelevant. So eventually L(t) = C(t+1) XOR C(t), which repeats with C. The adjacent-column contradiction finishes the proof. Only this last inference needs periodicity. The right-bit constraint applies even to nonperiodic schedules with those gaps.

## Exhaustive short cycles

The [initial protocol](protocol.md) covered widths 1–8. Widths 9–12 and the infinite-family test were exploratory follow-ups. Of 226 primitive cycles of lengths 1 through 10 up to rotation, nine were excluded for every possible onset time.

| First sufficient width | Excluded cycles |
|---:|---|
| 1 | `0`, `1` |
| 5 | `01111111`, `0111111111` |
| 6 | `00000011`, `0000000011` |
| 8 | `0011111111` |
| 12 | `00000001`, `0000000001` |

The other 217 remain unresolved here. The finite strip forgets the initial right half-line and allows arbitrary exterior choices. A surviving path need never occur in the true evolution.

[run.py](run.py) builds a graph of cycle phase and strip bits, labeling each vertex by the implied L. Every infinite walk eventually stays in one strongly connected component. In each cyclic component compute the gcd of edge depth discrepancies, giving its period. Depth modulo that period advances by one per edge. If each phase class has one label, every walk staying there produces periodic labels. If two labels occur in one class, equal-length walks from a common source can reach both by the cyclic decomposition of a finite strongly connected graph. Closing these walks and repeating each to a common length gives two equal-length loops with different outputs. Concatenating them freely permits nonperiodic output in the strip model.

[check.py](check.py) independently uses truth tables, SciPy components and merges all possible internal successors of each vertex, propagating equality through further successors. Conflicting labels signal ambiguity. It checks the largest width and the boundary of each classification. Wider strips restrict the possible paths by projection. [results.json](results.json) lists widths 1–12 in order, where 0 means excluded and 1 means still ambiguous.

## Reproduce

Run from this directory with assertions enabled. The family certificate and census use Python's standard library. The audit also needs NumPy, SciPy and the generated Experiment 20 sample.

```sh
python3 family.py
python3 run.py
test -f ../witnesses/center.bin || (cd ../witnesses && python3 generate.py)
python3 check.py
```
