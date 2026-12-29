# Experiment 30 · Does keeping the deficit repair the representation?

**It does not suffice for exact prediction.** Two genuine Rule 30 histories have the same reconstruction length, charge, last 24 initial bits and right-strip state. Their next initial bits are forced to be opposites. This rules out a particular compressed predictor. It leaves the global charge bound open.

## A reproducible collision

Start the center at zero and require it to flip every tick. Read initial sites −1, −2, … in order. At length n let d be n minus seven times the number of black sites read. This is the individual history's charge. D(n) in Experiment 29 is its maximum across all valid histories.

| Quantity | Trial 1891 | Trial 5539 |
|---|---:|---:|
| Length n | 1,077 | 1,077 |
| Black sites | 537 | 537 |
| Charge d | −2,682 | −2,682 |
| Experiment 25 graph state | 24,029 | 24,029 |
| Last 24 bits, near to far | 010101001010010101011100 | 010101001010010101011100 |
| Required initial site −1,078 | **0** | **1** |

The opposite requirements follow from the update itself. Evolve the known prefix under the alternating center boundary, padding farther left with white. Call the left neighbor at tick n the correction bit z. Changing the first unknown initial bit x flips that neighbor exactly at tick n because Rule 30 is bijective in its left input and no farther bit can arrive yet. The actual neighbor is z XOR x.

At tick 1,077 the center is one. To flip it to zero the left neighbor must be one, whatever the right half does. The two z values are one and zero. Hence the opposite bits are necessary even if we allow different right halves. Literal forward replays demonstrate both choices are attained.

From length 1,053 through 1,076 the two histories even agree at every step on the charge, strip state, correction bit and appended initial bit. At length 1,077 their correction bits diverge. Thus retaining the last 24 such updates still loses information.

## Does one correction bit repair it?

It translates the strip graph's allowed neighbor labels into allowed next initial bits exactly for that graph. The graph itself remains a relaxation. The correction bit cannot always be updated from the proposed compressed state.

Trials 1661 and 3670 at length 1,028 agree on charge −2,682, 20 recent bits, strip state 24,941 and correction bit one. Both append a forced one. The next correction bits are one and zero, so their following forced bits differ. The first step is forced by the strip graph, and the second follows directly from the center being one.

## Search

[scan.cpp](scan.cpp) uses Experiment 29's 8,192 trials of 4,096 updates, starting center zero. At each depth, restrict to graph states with one allowed next label, sort by the retained fields and then by recent initial bits, and compare opposite forced bits. The second-step scan requires the same intervening bit and uses even starting depths. The table gives the longest common suffixes found in the sample. This is a deterministic search on reused data, not an independent statistical estimate.

| Fields in addition to length | One-step collision | Second-step collision |
|---|---:|---:|
| None | 36 | 33 |
| Charge | 29 | 28 |
| Strip state | 29 | 28 |
| Both | 24 | 20 |

The state numbers refer to the deterministic construction in [Experiment 25](../support/README.md). [cases.json](cases.json) records all eight pairs. [check.py](check.py) reconstructs each prefix independently from the stored right inputs and checks its center trajectory using the literal eight-entry truth table. It also checks the rejected alternative against the strip graph. The main one-step proof does not depend on graph rejection.

## Consequence for the potential argument

Recording exact charge makes every closed walk returning to the same charge have net weight zero by telescoping. But the charge coordinate can decrease without bound. For example, the period-six, spatial-period-84 row from [Experiment 28](../seven/README.md) has 43 black cells in every spatial period, costing −217 per period. The resulting graph is infinite, so absence of positive cycles alone cannot bound the maximum reached along a nonrepeating path.

These examples are deep in negative charge. They do not show that an overapproximation loses the desired bound of 14. A more focused test would compare continuations near the highest attainable charges and ask whether merging them introduces a path above 14.

## Reproduce

From this directory use Python 3 and a C++17 compiler on Linux. For just the witness checks use the first and last commands. Rebuilding the graph needs NumPy.

```sh
test -f ../support/graph.txt || (cd ../support && python3 build.py)
(cd ../potential && g++ -O3 -march=native -std=c++17 samples.cpp -o /tmp/u29 && /tmp/u29 > /tmp/rows29)
g++ -O3 -march=native -std=c++17 scan.cpp -o /tmp/u30
/tmp/u30 < /tmp/rows29 > hits.txt
python3 check.py
```

[Protocol](protocol.md) · [Scan output](hits.txt) · [Right inputs](witnesses.txt). Trial numbers are zero-based. Each input stores the trial number followed by 64 unsigned limbs, nearest right bit first. Repeated trials may appear in multiple pairs.
