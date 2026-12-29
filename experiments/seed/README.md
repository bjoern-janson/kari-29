# Experiment 23 · What does the single seed rule out?

**Across 524,288 onset times, no choice of the entire right half could sustain more than 25 alternating center bits** when the left half and center at onset were taken from the actual single-cell evolution. A run counts its initial bit. The separate counting bound below applies at arbitrary times but does not rule out an eventual alternating tail.

| Test | Longest run or upper bound | Start (tick zero is the seed) |
|---|---:|---|
| Actual center within the sample | 21 bits | 113,276 |
| Right half freely chosen once at onset, then evolved normally | 25 bits | 14,046 and 366,478 |
| Right neighbor freely chosen anew every tick | 33 bits | 124,526 |

The latter tests can look beyond the sampled endpoint because their inputs are rows at onset. No arbitrary exterior choices are allowed after onset in the middle test. At the two maximizing starts, respectively 316,668 and 49,536 of the 2^24 possible first 24 right cells work. Farther cells cannot matter in 24 updates.

## A bound for arbitrarily long runs

Write L, C and R for three adjacent cells. Given an alternating center, the required left neighbor is

    L(t) = C(t+1) XOR (C(t) OR R(t)).

If C is one, L must be one. If C is zero, L must be the complement of R. The first observation alone gives the 33-bit test. For the exact test, prescribe the alternating center as a boundary on each half. The two halves then evolve independently. They form a valid solution precisely when the displayed equation holds at every step.

[exhaustive.cpp](exhaustive.cpp) enumerates all 2^25 starting right neighborhoods for each center phase. [cones.txt](cones.txt) gives phase, required left-neighbor time series packed earliest bit first, and multiplicity. There are exactly **156 distinct requirements starting at zero and 115 starting at one**. No outside cells can affect these 25 updates.

For a prescribed center, each length-n left-neighbor time series determines exactly one initial word on sites −1 through −n. Indeed each next column to the left follows by the same XOR formula, losing one tick each time. Equivalently, flipping the next unconstrained initial bit flips its first possible effect on the neighbor, since Rule 30 is bijective in its left argument. Thus counting time series counts initial words.

Split 50m updates into 25-step blocks. The phase flips at each block boundary. Allowing an independent new right half at each boundary can only enlarge the possibilities. For either initial phase, at most

    (156 × 115)^m = 17,940^m

of the 2^(50m) left words admit any right half producing 50m alternating updates. This is an upper bound because successive right halves normally must agree under evolution. It constrains arbitrary lengths, even with no restriction on onset time. It assigns **no probability** to the deterministic single-seed row. That row could be exceptional. The proof leaves Wolfram's first question open.

## What happened to Experiment 22's walks?

None of the four stored walks even matched its designated starting row at full width in this sample. At reduced width the longest exact matches were 14 rows with one right cell, 11 with eight, seven with twelve and two with sixteen. These compare prefixes at the stored phase, without searching rotations. [results.json](results.json) lists surviving start counts after each positive match length.

## Inverting the initial condition

Fix the initial right half white. Any prescribed finite center trace can be produced by a unique initial left word within its causal cone, with the center set to the first trace bit. Evolve the right side under the trace, then reconstruct the left side as above. Setting sites outside the cone white gives a finite seed. This need not be the original one-cell seed.

For instance, keep the original trace up to tick 113,275 and require 4,096 alternating bits beginning at 113,276 with the original phase. The first necessary edit is at site −113,297, exactly when the actual trace first departs from the target in time. There are 2,051 required edits within the cone. All nine targets in [run.py](run.py) were replayed. A different finite seed for each horizon gives no single seed that works forever.

## Checks and reproduction

Run from this directory with Python 3, NumPy, assertions enabled and a C++17 compiler.

```sh
test -f ../witnesses/center.bin || (cd ../witnesses && python3 generate.py)
python3 sample.py
python3 run.py
python3 optimize.py
g++ -O3 -std=c++17 exhaustive.cpp -o /tmp/ug23verify
/tmp/ug23verify > cones.txt
python3 check.py
```

[Protocol](protocol.md) gives the initial tests. The exact optimization and 25-step block count followed the 33-bit screen. [sample.py](sample.py) stores sites −63 through 64 and compares all center bits to Experiment 20. [optimize.py](optimize.py) branches on unknown right bits, using lower and upper bit masks to prune impossible outputs. [optimum.json](optimum.json) records witnesses. [check.py](check.py) independently matches all initial left cones against exhaustive right signatures using the literal rule table. It also checks all short inverse targets through length ten, small optimization cases and packing against direct evolution. [audit.json](audit.json) reports counts indexed by maximum run length in bits.
