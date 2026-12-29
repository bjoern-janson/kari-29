# Experiment 12 · Can a build learn which census to emit?

A bounded C++20 specializer for the five-site graph census. The output is an executable that computes a labelled cycle histogram over all 1,048,576 states. It never reads a reference answer. The build driver checks its output against the original survey.

## Reproduce

From this directory on Linux with Python 3 and GCC 14.2 or compatible, run sequentially in one workspace.

    python3 build.py one --fresh
    python3 build.py one
    python3 build.py one --cap 65536 --fresh
    python3 check.py
    python3 paired.py
    .build/census

The binary prints period and number of cycles per line. The selected generated header is .build/plan.hpp. Intermediate binaries and the plan cache live in .build. Delete the directory to reset. Each invocation replaces the selected executable on success. Use a fresh unconstrained build before paired.py so both candidate binaries exist. That script replays the comparison for the recorded winner. Other laws accepted by the driver are odd, any, even and idle. The timing study is for one only.

## Which part happens at compile time?

1. C++ consteval evaluates the force for all 1,024 frames. It tests each of ten site transpositions p against F(p(x)) = p(F(x)) for every x. Since p preserves XOR, these swaps commute with the reversible pair update. Compositions remain valid.
2. Python grows connected components of the accepted swaps. Along this one nested chain it emits static relabelling tables for each subgroup. The direct plan has no symmetry table. Experiment 10 supplies the counting algorithm. The compiler checks the required generators again with static_assert.
3. The build driver rejects plans above the index budget, compiles each remaining program with identical optimization flags, checks every histogram bin, and chooses the smallest median of eleven timed traversals. Index bytes count the force array, generated tables and visited bitmap. They exclude the common histogram, code, stack overhead and compiler memory.
4. A cache entry stores the legal swap mask and the winning plan ID. Its key covers both sources, flags, CPU model, architecture, compiler version string, budget and reference. A hit regenerates, recompiles, verifies and times only that plan. It does not learn a new transformation or transfer timings to unseen laws. Use --fresh after changes in system load or compiler environment.

The negative control toggles one distinguished output bit. Only four swaps survive. The test deliberately attempts the previous full plan, requires compilation to fail, then compares the legal reduced and direct histograms. This is a separate test rule.

## Observations

| Plan | Permutable site count | Index bytes |
|---|---:|---:|
| 0 | 1 | 133,120 |
| 1 | 2 | 84,738 |
| 3 | 3 | 41,474 |
| 7 | 4 | 25,418 |
| 15 | 5 | 34,154 |

Plan 15 won the [cold search](cold.json) and the [64 KiB run](bounded.json). Plan 7 is smaller. More symmetry can require more indexing. The cold search took 20.265 s, including compilation and testing. The [cache hit](warm.json) took 2.198 s. Both are individual wall-time measurements.

In [ten alternating pairs](paired.json), each process timed eleven histograms after a warm-up. Medians of the process medians were 9.228 ms direct and 0.351 ms selected, a 26.3-fold ratio. These times exclude startup, printing and compilation. Compared with 4.156 s to build and check just the direct candidate in the search, the extra cold cost would take about 1,815 repeated traversals to recover at those rates. That is illustrative. For this one fixed question, caching the answer itself wins after a single correct run. No speed advantage over the hand-tuned reduced algorithm is implied.

This experiment demonstrates safe specialization within a supplied family. The legality check is exhaustive for the swaps on this domain. It cannot certify arbitrary source rewrites. The runtime search is empirical and timing noise may change its selection.
