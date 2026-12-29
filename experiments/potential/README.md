# Experiment 29 · Can a weighted graph certify bounded savings?

**A fixed time window always admits a false positive cycle.** A second graph, using the previous spatial bits alone, also fails for every memory length up to 30. The method does certify a stronger bound on a restricted periodic class. The general conjecture remains open.

## What a certificate would require

Read the initial sites leftward from position −1. A white site costs +1 and a black site −6. A prefix of n sites containing w black sites therefore costs n−7w. The largest such cost among histories allowing n center flips is D(n) = n−7b(n) from [Experiment 27](../inverse/README.md). The conjecture b(n) ≥ ceil(n/7)−2 is equivalent to D(n) ≤ 14. The maximum through 511 is 8 at n = 190 by [Experiment 28](../seven/README.md).

For a finite graph accepting every genuine history, a reachable positive cycle allows arbitrarily high path costs if all prefixes count. Conversely, if no positive cycle is reachable, remove repeated vertices without decreasing cost. The supremum over finite paths from each state is finite. These suprema give a potential V satisfying V(u) ≥ cost(u,v)+V(v) and V ≥ 0. Bounding V at the starts by 14 would prove the conjecture. Merely excluding positive cycles gives some finite bound.

## Test 1 · Fixed time windows fail at every height

A vertex keeps two adjacent h-tick columns A,B, read from right to left. The edge to B,F costs 1−7B(0). For t < h−1 require F(t) = B(t+1) XOR (A(t) OR B(t)). Leave the last bit free. Even starting from the exact seven-site control's center and left neighbor, there is a path to the all-white self-loop of cost +1.

Proof. Retain the seven-site row on and to the right of −h and erase everything farther left. Propagation speed one preserves the first h ticks of both starting columns. At −2h and farther left, every one of those h ticks is now white. Reading this finite time strip yields the asserted path. Thus increasing any fixed height cannot fix this representation. The construction certifies the graph path only. For example, the h = 128 truncated left row is ruled out at flip 134 by the right-strip test.

## Test 2 · A real white run exposes a false continuation

[samples.cpp](samples.cpp) used 8,192 right inputs of 4,096 bits (one all-white and 8,191 seeded pseudorandom), prescribed center 0101…, then solved for the initial left sites using the inverse update. There were 7,997 distinct left prefixes. The extrema are samples, not universal bounds.

In trial 13, sites −3764 through −3794 are all white. [check.py](check.py) independently reconstructed the row and replayed all 4,096 updates with the eight-entry truth table. These prefixes can extend to an infinite alternating solution by continuing the chosen right input with zeros and inverting farther to the left. This extension need not have finite left support.

* A graph whose state is just the last m left bits, m ≤ 30, must admit the all-white self-loop because this valid run passes through it. Repeating the loop is spurious. When site −3795 is also made white, the [Experiment 25](../support/README.md) graph already rejects flip 3795, even allowing an arbitrary right half with the starting center fixed at zero.
* More generally any finite graph reading one site per edge with these costs, including every genuine path and having no reachable positive cycle, needs **at least 32 states**. The 32 vertices along the run cannot repeat. Any valid potential must span at least 31 units.
* This does not refute D(n) ≤ 14. The cost rose from −9,257 to −9,226. It is the increase on an interior segment that reaches 31. The largest prefix cost in this sample was 2.

## Test 3 · Periodic pairs admit a certificate

Restrict the center and its left neighbor to a joint period at most 48 from tick zero, with the center alternating. No periodicity assumption is needed on the rest of the right half. [Experiment 28](../seven/README.md) supplies 15 candidate pairs up to time translation, including candidates that might not lift to a real right half. All must be retained for this upper bound. Each determines a unique spatial walk by the inverse recurrence, now with time wrapped exactly.

[charges.cpp](charges.cpp) follows the initial transient and one full spatial cycle for every candidate and time phase. It verifies the return of both columns and checks phase counts against Experiment 28. Every cycle has nonpositive total cost. The maximum initial prefix cost across the transients and first cycles is at most 2. Further traversals cannot raise it. Thus **w ≥ ceil((n−2)/7)** at every length for this restricted class. This does not cover a nonperiodic left neighbor, precisely the case required for an alternating tail from a finite left edge.

## Reproduction

Run in this directory with Python 3, NumPy and C++17 on little-endian Linux. The graph from Experiment 25 is generated locally when needed.

```sh
test -f ../support/graph.txt || (cd ../support && python3 build.py)
g++ -std=c++17 -O3 -march=native samples.cpp -o /tmp/u29
/tmp/u29 > /tmp/rows29
python3 analyze.py
g++ -std=c++17 -O3 -march=native charges.cpp -o /tmp/u29c
/tmp/u29c > charges.txt
python3 check.py
```

[Protocol](protocol.md) · [Sample statistics](statistics.json) · [Selected right inputs](witnesses.txt) · [Cycle charges](charges.txt)

The right inputs store the trial index then 64 unsigned limbs, nearest site in the low bit of the first limb. Charge rows give temporal period, packed left-neighbor word, spatial transient length, cycle length, largest net cycle charge and largest prefix charge. These checks are computational, with no Lean formalization or novelty claim.
