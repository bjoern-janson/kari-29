# Experiment 32 · Can a score below −6 recover?

**Yes in the width-20 graph. Open for an actual Rule 30 row.** The graph admits a first deviation at site −2,147 followed by a recovery to zero at length 2,163 and a peak of +4 at 2,167. This rules out using that graph alone to certify permanent loss. The proposed global ceiling of 14 survives this example.

## What would settle the early recovery question

Drive the right half with an alternating center starting at zero. At even tick t the first right cell should equal (t/2) mod 2 to maintain the tile's left signal. Call the first failed check the delay m. A right half that never fails has infinite agreement and is excluded from the following equivalence.

**Some genuine row recovers within the first 18 sites counting its first departure if and only if some right half has a finite delay of at least 2,146.** For the other center phase count from the first site. Recovery means reaching at least zero after having reached −7 or less. This is an existence statement, allowing the left half to be chosen anew.

1. With center C fixed, the nearest left bit is C(t+1) XOR (C(t) OR R(t)), where R is the first right bit. Thus a failed check is precisely the first mismatch in the left signal. The inverse recurrence in [Experiment 27](../inverse/README.md) determines the initial left half uniquely and can realize any genuine driven right history. In particular every finite right prefix can be padded to continue that construction.
2. [Experiment 25's graph](../support/README.md) includes every real history. [check.cpp](check.cpp) extends the [Experiment 31 transfer](../guard/README.md) to all first mismatches and both phases. Track the tile until the graph state and position modulo 28 repeat at 40 and 68. For each alternative word of length H, propagate the two H-bit column differences. For a recurring departure, advance the front by 28 until both windows exactly match their initial values. This covers all offsets in that class. The pre-departure score is zero at multiples of seven and (m mod 7) − 7 otherwise.
3. For H = 18 only the class m = 46 + 28k recovers. It has one possible signal word, 245743 with earliest bit low. The front repeats after 256 increments. Only k = 75 modulo 256 recovers, giving m = 2146 modulo 7168. [audit.py](audit.py) checks this class independently using full temporal columns. This proves necessity.
4. Every finite delay after 40 is 2 modulo 4 by the graph. Given any such delay m ≥ 2146, evolve the driven right half for m − 2146 ticks. This multiple of four preserves the tile phase. Take that right state as initial data and reconstruct a fresh left half. Its delay is 2146, so the unique 18-bit continuation forces the recovery. This proves sufficiency. It does not show that an arbitrarily delayed mismatch exists.

## Checks and limitations

For d(n) = n − 7w(n), where w counts black cells among the first n initial sites to the left, the graph example has the following scores.

| Length | 2146 | 2147 | 2150 | 2163 | 2164 | 2167 |
|---|---:|---:|---:|---:|---:|---:|
| d | −3 | −9 | −13 | 0 | 1 | 4 |

The first 18 sites force recovery through +1. The +4 uses a particular longer continuation. The 36-site search checked 3,097,713 cases. It allows a fresh outer boundary bit every tick, which can create histories no fixed initial row realizes. Neither window bounds later recoveries.

[search.cpp](search.cpp) mutates random suffixes of a tile, retaining rows whose leftmost deviation keeps advancing. The search stalled at the 704-tick selection threshold. Its best recorded front at tick 696 supplied a **real delay of 694** after dropping 602 right bits and keeping the next 182, with white padding. The audit reconstructs the left and replays 712 flips using the literal Rule 30 table. This heuristic supplies no upper bound on delay.

The separate [unrestricted survey](survey.txt) repeats Experiment 31 at horizon 651. Both phases together expanded 384,525,615 prefixes. A pruned branch already has at least 91 black cells, so hidden scores at length n are at most n − 637. The visited maximum after crossing was −3. Therefore all scores after crossing stay ≤ −3 through 634, and strictly negative through 636. The overall maximum through 645 is 8, attained at 190 as in Experiment 31. The ceiling 14 holds through 651. These lengths count from the origin. None of the tests establishes a prize result for the single-seed center column.

## Reproduce

Run from this directory with assertions enabled.

```sh
test -f ../support/graph.txt || (cd ../support && python3 build.py)
g++ -std=c++17 -O3 check.cpp -o /tmp/u32
/tmp/u32 18 > short.txt
/tmp/u32 36 > windows.txt
g++ -std=c++17 -O3 -march=native ../guard/guard.cpp -o /tmp/u32guard
/tmp/u32guard 651 14 > survey.txt
python3 audit.py
# Optional heuristic search. Last record gives the candidate in low-first hex limbs.
g++ -std=c++17 -O3 -march=native search.cpp -o /tmp/search32
/tmp/search32 > /tmp/front32.txt
```

[18-site results](short.txt) · [36-site results](windows.txt) · [Protocol](protocol.md)

In each window file m = −1 denotes center phase one. Otherwise m counts matching sites in the first representative. Cases sum orbit lengths over words. Crossing and peak locations count from the departure inclusive. The last three fields exhibit one peak. Survey columns follow Experiment 31.
