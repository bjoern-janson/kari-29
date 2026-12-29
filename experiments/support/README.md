# Experiment 25 · Does alternation require unbounded left support?

**Open.** We proved stronger finite exclusions and a necessary restriction on any infinite alternating tail. Neither establishes that the required left extent diverges.

Let M mean that every site strictly to the left of −M is white at the proposed start. The center phase, intervening left bits and entire right half may be chosen freely. Count consecutive center flips, so 192 flips give 193 alternating bits.

| M | Attained by direct replay | Upper bound | Previous upper bound |
|---:|---:|---:|---:|
| 120 | 130 | 135 | 140 |
| 180 | 192 | 206 | — |

The 130-flip row comes from [Experiment 24](../edge/README.md). [The 192-flip row](example.json) was found by sampling 30,000 finite right words, reconstructing the required first 180 left bits and setting farther sites white. Each integer stores the nearest site in the low bit. Neither witness claims to be reachable from the single black cell.

## Keep the right strip consistent over time

For center bit C, nearest right bit R and required left bit L, a flip requires L = (1−C) XOR (C OR R). Track the set of all possible 20-cell right strips given the left bits read so far. Start with all strips for each center phase. For each new L, discard inconsistent strips and update the remaining strips by Rule 30 with both possible exterior bits. Merge identical sets with the same phase. The empty set rejects. Width 20 was selected after pilot searches on smaller widths.

This deterministic graph has **29,747 states**. Its accepted words include every genuine trace because the exterior is free. It carries the same right strip through the whole run, whereas Experiment 24 only required each overlapping window to have some explanation. At 120 flips this cuts the candidate left traces across both phases from 18,420,551 to 382,730.

[search.cpp](search.cpp) inverts each accepted path by the diagonal recurrence of Experiment 24, rejecting initial black cells beyond the support limit. [direct.cpp](direct.cpp) checks the exclusions separately. It enumerates every accepted path of length 136 and 207, respectively, and reconstructs successive whole columns using the update rule solved for the left neighbor. Each of the 1,006,926 shorter traces requires a black site farther left than −120. Each of the 62,973,969 longer traces requires one farther left than −180. This second check shares the graph. [audit_graph.py](audit_graph.py) rebuilds every successor set with the literal truth table.

## Necessary conditions for an infinite tail

Any infinite graph walk eventually stays inside a strongly connected component. A component with one internal successor per state gives periodic output. That cannot work for a finite left edge. If the center and left neighbor both eventually repeat, take a common period and starting time. Solving the rule to the left forces every column farther left to repeat from the same time. The advancing leftmost black cell contradicts that. If the entire row initially has no black site, alternation cannot start.

Only **two** components have internal branching. By following every internal zero edge and then all possible runs of ones until the next zero, [analyze.py](analyze.py) checks the following eventual restrictions on the left neighbor. An infinite tail with only ones would itself be periodic.

| Component size | Possible distances between consecutive zeros | Allowed consecutive pairs of distances |
|---:|---|---|
| 3,971 | 4, 6, 8, 10 | (4,4), (4,8), (4,10), (6,6), (6,10), (8,10), (10,4), (10,6), (10,10) |
| 341 | 6, 10 | (6,10), (10,6), (10,10) |

For example, eventually any gap of eight must be preceded by four and followed by ten. These are restrictions on a hypothetical left-neighbor trace, not evidence that a compatible finite seed exists.

## Counting bound at arbitrary length

Let A count graph edges from each source to each destination. With w = A^550 1, integer arithmetic verifies every entry is positive and 1000 A² w ≤ 1113 w componentwise. Since 1 ≤ w, induction bounds paths of length 2m by 1.113^m times the starting weight. An odd extra step costs at most a factor of two. The bijection between left traces and initial left words under a prescribed center gives **O(2^(0.078 n))** candidate words at length n, improving the previous O(2^(0.168 n)).

A count can shrink relative to all words while retaining a single exceptional row forever. An alternating tail starting at an arbitrary late time in the single-seed evolution could also have left extent greater than 180. No prize question is settled.

## Reproduction

Run in this directory with Python 3, NumPy, SciPy, assertions enabled, and a C++17 compiler supporting unsigned 128-bit integers. The graph is regenerated locally. Direct enumeration can take several minutes.

```sh
python3 build.py
python3 audit_graph.py
g++ -std=c++17 -O3 search.cpp -o /tmp/u25
/tmp/u25 180 > counts.txt
g++ -std=c++17 -O3 direct.cpp -o /tmp/u25direct
/tmp/u25direct > direct.txt
python3 example.py
python3 analyze.py
```

[Protocol](protocol.md) · [Graph summary](summary.json) · [Direct counts](direct.txt) · [Search results](counts.txt)

Search rows give phase, extent m, total accepted histories of length m, best length reaching exact extent m, tie count and one nearest-first example. A dash denotes an empty example. A best length of −1 means no path reaches that extent. Include m−1 as a fallback for rows failing before their last black cell is reached.
