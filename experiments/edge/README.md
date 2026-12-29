# Experiment 24 · Can an alternating tail fit a finite left edge?

**With every site strictly left of −120 white at onset, the maximum number of consecutive center flips lies between 130 and 140 inclusive.** Both phases, all intervening left patterns and any right half are allowed. A run of 130 flips contains 131 bits. The lower bound is an explicit Rule 30 row. The upper bound is a computer-assisted exclusion using necessary conditions.

This answers a bounded version of the question. At time T the original single seed has its left edge at −T. A tail starting later than tick 120 may therefore fall outside this theorem. [Experiment 23](../seed/README.md) already checked more onset times for the specific seed. Here we cover all left patterns of bounded support, including ones never observed.

## Finite search

| Maximum left extent M | Upper bound on flips | Number of length-M necessary traces, center initially 0 / 1 |
|---:|---:|---:|
| 10 | 16 | 12 / 12 |
| 20 | 35 | 68 / 65 |
| 40 | 48 | 873 / 826 |
| 60 | 73 | 9,136 / 8,614 |
| 80 | 97 | 92,831 / 87,529 |
| 100 | 125 | 938,723 / 885,190 |
| 120 | 140 | 9,480,685 / 8,939,866 |

If the leftmost black cell is at −M and we also require the true center phase and the outermost min(16,M) left bits of the age-M single-seed row, the maximum upper bound across M = 0 through 120 falls to **125 flips**. The unrestricted 130-flip example does not meet those extra conditions.

### Why the search covers every left pattern

1. Prescribe an alternating center C. In any valid evolution, each consecutive 25-bit window of the left neighbor L must belong to [Experiment 23's table](../seed/cones.txt) for the corresponding starting phase. Shorter initial prefixes must extend to a table entry because we can drive the right half with C even after the proposed run ends. Different windows may require inconsistent right inputs. This relaxation only enlarges the candidate set.
2. Every n-bit L trace determines the initial sites −1 through −n uniquely. With D(s,j) the site −j at tick s−j, start each diagonal with D(s,0) = C(s) and D(s,1) = L(s−1). For 1 ≤ j < s, the local update rearranges to

       D(s,j+1) = D(s,j) XOR (D(s−1,j) OR D(s−2,j−1)).

   D(s,s) is the new initial bit. [search.cpp](search.cpp) evaluates this recurrence with packed cumulative XOR. At depth 120 it has visited every possible length-120 trace satisfying the overlap test. Any omitted initial row already failed before then.
3. Beyond the support limit the remaining initial sites are fixed white. Evolve each retained left word directly with the alternating boundary, checking every subsequent window. All fail before the 220-step cap. For smaller supports the traversal tracks the last black bit as it appends white bits. A row failing before its extent m is reached contributes at most m−1 flips. Include that fallback when aggregating the maxima.
4. [witness.py](witness.py) sampled 30,000 finite right words, inverted the first 120 required left bits and left all farther sites white. The best [example](example.json) was replayed by literal neighborhood lookup until its first failure. Integers encode each half with the nearest cell in bit zero.

## A bound valid at every length

Overlapping windows improve Experiment 23's growth bound. Let A have one vertex per phase and allowed 25-bit window. An edge shifts by one tick, retaining 24 bits and flipping phase. Each row of A is a source. The positive integer vector w = A^120 1 satisfies

    1000 A² w ≤ 1261 w

component by component, verified in [check.py](check.py). Its smallest and largest entries are 331,785 and 3,495,648. By positivity and induction, paths of 2m steps from any vertex number at most (max w / min w) × 1.261^m. Odd lengths add at most a factor of two. Consequently the number of compatible initial n-bit left words for either fixed phase is O(1.261^(n/2)), below O(2^(0.168 n)). Experiment 23's corresponding exponent was about 0.283.

This is a count over possible rows. A single exceptional, eventually white row would suffice to defeat a universal exclusion. The estimate does not establish that the left support required for n flips tends to infinity. None of the three prize questions is resolved.

## Reproduce

Run from this directory with Python 3 and a C++17 compiler supporting unsigned 128-bit integers. The [protocol](protocol.md) preceded the search. The growth estimate and constructive example were follow-ups.

```sh
g++ -std=c++17 -O3 search.cpp -o /tmp/u24
/tmp/u24 > counts.txt
python3 witness.py
python3 check.py
```

[Counts](counts.txt) rows begin with phase, exact extent m and total length-m trace count. Two groups follow, unrestricted and edge-matched. Each stores the count reaching m with that exact extent, maximum surviving trace length (−1 if none), tie count, and an example as high and low 64-bit limbs. Extent zero means an all-white left half. The audit checks counts by independent path counting, forward replays all stored examples, exhausts every left word through extent 17, verifies the integer inequality and replays the attainable lower bound.
