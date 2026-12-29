# Experiment 26 · Does the strip growth exponent vanish?

**The rates converge. Whether they converge to zero remains open.** Their limit equals the growth rate of distinct left-neighbor histories possible with a genuine infinite right half under forced center alternation. We bounded that limit between 0 and **0.061087 bits per update**. The upper bound improves Experiment 25's 0.078. It does not exclude a single exceptional history.

## Results

| Right strip width | Growth rate in bits per update |
|---:|---:|
| 1–3 | 0.34712096 |
| 4 | 0.30872342 |
| 8 | 0.17810414 |
| 12 | 0.12891865 |
| 16 | 0.10579218 |
| 20 | 0.07593279 |
| 24 | 0.06636686 |
| 25 | 0.06538889 |
| 26 | 0.06386028 |
| 27 | 0.06142328 |
| 28 | 0.06108680 |

Values are rounded estimates from integer-certified growth-factor intervals. [Results for all 28 widths](results.json) give lower and upper factors in billionths, before the base-two logarithm. At width 28 the factor is in [1.043251355, 1.043251356]. This finite-width lower bound does not transfer to the limit. The uneven decreases give little basis for extrapolation.

## What converges

Clamp the center C to alternate, allowing either initial phase. Evolve the first k right cells from any starting pattern and allow a fresh exterior bit at each step. The nearest right cell R determines the required left neighbor L = (1−C) XOR (C OR R). Let N(k,n) count distinct length-n L words. Count each word only once even if many paths produce it. Let N(∞,n) use a single arbitrary infinite right row that evolves normally.

1. Cutting a word into two pieces gives two valid shorter words, since both phases and arbitrary starting rows are allowed. Thus N(k,n+m) ≤ N(k,n) N(k,m), also for infinite width. Subadditivity gives a rate h(k) = lim log₂ N(k,n)/n = inf over n of that ratio.
2. Wider strips project onto narrower ones, so h(k) is nonincreasing and bounded below by h(∞) ≥ 0.
3. For each fixed n, N(k,n) = N(∞,n) whenever k ≥ n. The first n right cells suffice for the first n outputs by the radius-one light cone. Thus for every n, all k ≥ n satisfy h(k) ≤ log₂ N(∞,n)/n. Taking the infimum over n proves **lim h(k) = h(∞)**.

The same language describes arbitrary initial left words compatible with the forcing, up to keeping track of the center phase. For each phase the left-neighbor trace and initial left word determine each other by the inverse rule in [Experiment 24](../edge/README.md). Keeping a phase tag costs at most one bit per word. No finite-support or single-seed requirement is imposed in the count.

## Why zero would still leave a gap

The binary sequence with ones at square indices never becomes periodic because its ones have unbounded gaps and recur infinitely. Yet it has zero block entropy. A length-n block containing two ones must start before n² because subsequent gaps exceed n there. This gives at most n² starting positions, plus n+1 words with at most one one. Polynomial growth has rate zero. This is a logical counterexample to the inference from zero entropy to periodicity, not a proposed Rule 30 trace.

For the actual question a trace would also have to reconstruct a left row eventually white toward negative infinity. At onset time T in the single-seed evolution the required cutoff is T. Counting all traces leaves that exact condition untested.

## How the computation works

[generate.py](generate.py) reuses the recurrent strip construction from [Experiment 22](../horizon/README.md). For each strongly connected component containing a cycle, merge vertices only if they have the same output and the same set of successor classes after refinement stabilizes. [subset.cpp](subset.cpp) starts with every class in that component and tracks the possible successor set after each output. Hash matches are verified by exact membership. This produces a deterministic labeled graph for the words generated entirely inside each component.

Taking the largest component rate is exact for each fixed width. A walk visits components in acyclic order and changes components only a bounded number of times. There are polynomially many choices of segment lengths and finitely many component orders. Multiplying the segment word counts gives at most the largest exponential rate, which is attained by staying in a maximizing component. This argument concerns asymptotic rates only. Transient paths can affect finite word counts.

[measure.py](measure.py) counts labeled paths in the deterministic graphs, including parallel edges when different bits have the same destination. All constructed states are reachable. Inside each cyclic component with adjacency A, a positive integer vector v bounds the spectral radius between the smallest and largest entries of (Av)ᵢ/vᵢ. Floating point selects candidate weights. The final outward rounding uses integer arithmetic. Row sums are at most two and weights are bounded to avoid overflow. The reported log values are for display.

[check.py](check.py) compares with full-strip determinization including transients for widths 1–10 and 20, and checks language equivalence with an independent, unreduced Python set construction through width 12. Widths 21–28 use the same verified procedure without an independent full-width rebuild.

## Reproduce

Run from this directory on a little-endian Linux host with Python 3.10+, NumPy, SciPy and a C++17 compiler with 32-bit int. The larger widths require several GB of RAM. Keep assertions enabled.

```sh
g++ -O3 -std=c++17 subset.cpp -o /tmp/u26
python3 generate.py 28
python3 measure.py 28
test -f ../support/graph.txt || (cd ../support && python3 build.py)
python3 check.py
```

[Protocol](protocol.md) · [Results](results.json). No novelty claim. None of the three Rule 30 prize problems is settled.
