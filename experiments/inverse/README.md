# Experiment 27 · How many initial black cells does an alternating future force?

**Exactly 34 black sites among the nearest 240 sites to the left are necessary and sufficient for 240 center flips.** This optimizes over either center phase and every possible starting right half. It is a minimum number of black cells, not the distance to the farthest one. The infinite question remains open.

| Consecutive flips | 16 | 32 | 64 | 96 | 128 | 160 | 192 | 224 | 240 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Minimum black sites | 2 | 5 | 10 | 14 | 18 | 23 | 28 | 32 | 34 |

[All 240 exact minima](results.json) include intermediate lengths added after the initial [protocol](protocol.md). Each flip contributes one update, so 240 flips means 241 alternating center bits. The right half is chosen once and evolves under Rule 30. Sites beyond the n-cell cone may be set white for a finite n-flip witness. These rows need not be reachable from the single black cell.

## An exact infinite criterion

For an infinite alternating center and a genuine initial right half, evolve the right half under the prescribed boundary. With C the center, R its right neighbor and L its left neighbor, the necessary and sufficient left trace is

    L(t) = C(t+1) XOR (C(t) OR R(t)).

Repeat this identity one column farther left at a time. This constructs a unique full left row, with the first n bits determined by n updates. Every finite witness can therefore be extended to an infinite alternating solution by allowing the more distant left sites to change.

Write b(n) for the minimum weight of the first n left sites. It is nondecreasing. **Every infinite alternating solution requires infinitely many black sites on the left if and only if b(n) tends to infinity.** One direction follows immediately from a row with finitely many black sites. For the converse, if b(n) ≤ B for all n, take witnesses at increasing lengths. Pass to a subsequence stabilizing the center and each successively larger finite neighborhood by diagonal selection. Locality preserves every finite run in the limit. The limit has at most B black sites left of center, since B+1 would already be visible in a finite neighborhood.

Divergence would rule out eventual alternation from the single seed, since at every finite onset its left support is finite. Boundedness would only prove existence for some row. It would not show the single seed reaches that row.

## The seven-site construction

Start with a black cell precisely at positions congruent to −1 modulo 7. Applying the literal rule on a seven-site ring gives these repeating spatial tiles in order from site 0 to site 6.

| Tick modulo 4 | Tile |
|---|---|
| 0 | `0000001` |
| 1 | `1000011` |
| 2 | `0100110` |
| 3 | `1111101` |

The next row is the first. The center flips forever, giving b(n) ≤ ceil(n/7). This bound is attained at 216 of the 240 tested lengths. It fails as an equality, for instance, at 191 flips where 26 black sites suffice versus 28 in the tile. The tile itself has infinitely many black sites to the left.

**First possible departure.** Suppose C starts at 0 and another solution flips through update d. Let its first initial difference to the left of the tile be at distance d. Under the common center boundary this difference reaches L at tick d−1 and cannot cancel on that fastest path, because flipping the left input always flips Rule 30's output. Before then L is unchanged. At odd ticks C is one, forcing L to one. At ticks divisible by four the tile's L is one. Changing that to zero at a positive such tick t would require R(t)=1. Two ticks earlier the tile's L was zero, forcing R(t−2)=1. Rule 30 then gives R(t−1)=1 and R(t)=0 regardless of the next cell. Contradiction. Thus **d = 1 or d ≡ 3 modulo 4**. In particular, if the first change removes a tile black cell at distance 7k+1 with k positive, then k ≡ 2 modulo 4. This excludes many edits but does not force a positive density.

## Certificates

* **Lower bounds.** Use the [Experiment 25](../support/README.md) graph of possible left-neighbor signals from a 20-cell right strip with a free exterior. This includes every genuine history. [lower.cpp](lower.cpp) applies the inverse diagonal recurrence, pruning a prefix only when its weight already reaches the challenged cost or its trace is impossible in the graph. [forward.cpp](forward.cpp) instead tries initial left bits and recomputes the neighbor by forward evolution. Both programs use the same graph. Their visited-prefix counts agree on all 34 challenges in both phases. Each dash in [test.txt](test.txt) means no cheaper row survived. Monotonicity carries a lower bound to the next challenge.
* **Upper bounds.** [witnesses.py](witnesses.py) includes the tile and right rows constructed from a delayed departure from the tile's required signal. [delayed.cpp](delayed.cpp) records a seeded search for long agreements. Flipping bit 52 of the last recorded right word postpones the departure to tick 262. Sampling that driven trajectory every four steps and inverting gives a family of candidate rows. [check.py](check.py) replays every row with literal neighborhood lookup on a shrinking cone, verifies the tile and prior examples, and matches every lower bound with an attained cost. The search strategy is unnecessary for accepting any particular witness.

## Reproduce

Run from this directory with Python 3 and a C++17 compiler supporting unsigned 128-bit integers. Keep assertions enabled. Regenerating the Experiment 25 graph requires NumPy. Its independent audit is in that experiment.

```sh
test -f ../support/graph.txt || (cd ../support && python3 build.py)
# Optional replay of the original witness search on Linux x86-64
g++ -std=c++17 -O3 delayed.cpp -o /tmp/u27delay
/tmp/u27delay > delayed.txt
python3 witnesses.py
g++ -std=c++17 -O3 lower.cpp -o /tmp/u27
g++ -std=c++17 -O3 forward.cpp -o /tmp/u27f
/tmp/u27 < challenges.txt > test.txt
/tmp/u27f < challenges.txt > /tmp/forward27
cmp test.txt /tmp/forward27
python3 check.py
```

The measured minima do not establish an asymptotic slope or resolve a prize problem. No novelty claim.
