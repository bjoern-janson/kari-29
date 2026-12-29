# Experiment 33 · How far can a disturbance travel through the tile?

**Verified finite delay of 854 ticks, up from 694.** The 2,146-tick target from [Experiment 32](../recovery/README.md) remains open. We found a sharp lower bound on travel time. Once the delay is at least 30, prepending a seven-cell tile adds at least 44 ticks if a mismatch still occurs. Survival across arbitrarily many tiles remains unproved.

## Statement

Drive the right half of Rule 30 with site zero equal to t mod 2. At even tick t check whether site +1 equals (t/2) mod 2. Let D(r) be the first failing tick, or infinity if none. The initial word r stores site +1 in its low bit. For infinite rows use the same notation for finite prefixes. Let P prepend the seven cells 0000010 in spatial order, so P(r) = 128r + 32.

For finite m = D(r), the following bounds hold whenever D(P(r)) is finite. Each row has an attaining example. The last row gives a sharp bound across the class, with an example at m = 46.

| m | Minimum extra ticks |
|---|---:|
| 0 | 18 |
| 2, 6, 10 | 12 |
| 14, 18, 22, 26 | 32 |
| 30 or more, necessarily 2 mod 4 | 44 |

If D(r) is infinite then D(P(r)) is infinite. Thus for **any** right tail r and k ≥ 2, a finite D(P^k(r)) is at least **44k − 42**. Indeed the first tile gives at least 14, the second at least 46 and every further tile adds at least 44. The first three minima 14, 46 and 90 are attained. No sharpness claim for larger k follows by composing single-step minima.

A finite crossing of 50 tiles therefore suffices for the recovery test, since 2,158 exceeds 2,146 and the excess can be removed by shifting time by a multiple of four. Other constructions could reach the target with fewer tiles. An infinite delay cannot be shifted to a finite one.

## Computer-assisted proof

1. While the inner right half passes its checks, the added seven cells follow the exact period-four tile. At their last cell the right input matters only at even times, precisely the checks defining D. Hence site +7 supplies the correct alternating boundary to the inner half up to and including tick m. The seven cells are still intact at tick m. Their packed values at phases 0 and 2 are 32 and 25. This also proves the infinite case by induction.
2. [certificate.py](certificate.py) starts with all 32,768 possible inner 15-cell prefixes. Each tick it removes failing prefixes after recording them, then evolves the remaining strip with both possible exterior bits. These sets contain the projections of every genuine history. The complete sets before checks at ticks 28 and 32 are identical at the same phase. Subsequent sets repeat every four ticks, so the finite sweep covers every possible first failure.
3. For each nonempty failure set, prepend the seven known cells at the failure phase. Evolve this 22-cell strip with a free exterior until the first possible outer failure. Free choices may allow earlier crossings. They cannot exclude a genuine one. The resulting times are lower bounds for every actual row. [audit.py](audit.py) supplies matching examples with fixed initial data, reconstructs the left and replays literal Rule 30 neighborhoods on shrinking cones.
4. In the recurring class, the earliest 44-tick crossings project to 11 inner words of width 15. Starting with that set and repeating the calculation gives the same 11 words. This describes the relaxed calculation only. It discards seven bits between crossings and allows independent exterior choices. It cannot certify indefinite propagation on a fixed row.

## Finite construction

Use the white-padded integer r = `0x22e1920b588367f941dc542478eaeea6`. The measured delays for 0 through 15 tiles are

    2 14 62 126 206 286 366 446 498 550 602 654 706 758 810 854

The reconstruction for 15 tiles passes 872 center flips. With 16 tiles no mismatch appeared in the first 4,096 ticks. This observation leaves later behavior undecided.

[evolve.cpp](evolve.cpp) mutates suffixes, ranks candidates by the last time the leftmost disturbance set a new distance record and limits copies sharing a history fingerprint. The finite simulation boundary, fingerprint and 100-tick stopping rule are heuristic. The audit extracts 126 bits after skipping 392 bits of the [stored candidate](candidate.txt) and tests the resulting family afresh. Only the replay and strip calculations support the claims above. No single-seed prize claim follows.

## Reproduce

From this directory use Python 3 and NumPy with assertions on. The C++ search is optional. Its shuffle can depend on the standard library.

```sh
python3 certificate.py > /tmp/33check
python3 audit.py >> /tmp/33check
diff results.txt /tmp/33check
g++ -std=c++17 -O3 -march=native evolve.cpp -o /tmp/u33
/tmp/u33 4 > /tmp/33record
tail -1 /tmp/33record | cut -d' ' -f4- | diff candidate.txt -
```

[Protocol](protocol.md) · [Results](results.txt)
