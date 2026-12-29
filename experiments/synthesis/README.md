# Experiment 13 · Recovering a circuit from behavior

Experiment 12 chose among supplied symmetry reductions. Here the generator receives the five-site one law as 1,024 integers. It sees neither the engine source nor the meaning of the ten bit positions. The task is batched evolution of labelled states rather than a cycle census.

## Discovery

For each output bit, remove inputs whose single-bit flips never change it. For each pair of remaining inputs, hold that pair at its four possible values. If the four residual truth tables have exactly two distinct forms, one Boolean feature can replace the pair. Take the first such pair, repeat, then enumerate expressions for the last three variables by increasing tree size. This is a restricted Boolean functional decomposition search, not a global circuit minimizer. It can fail on irreducible tables.

All ten outputs use six of the ten inputs. Each produced three ANDs, one for each possible shared neighbor. For output zero these were a = x1 AND x4, b = x2 AND x5, c = x3 AND x6. The synthesized residual was

    a XOR b XOR (c AND NOT (a AND b))

It holds when exactly one feature is true. The source supplies a search for binary features, gates and a 64-world bit-sliced layout. It never specifies which inputs go together or which function to compute on the features. [Generated C++](generated.hpp) and [decomposition records](discovery.json) show the actual result. This demonstrates independent recovery within that search space, with no claim of historical novelty.

## Verification

The Python generator checks every output column. Independent input and output relabellings recovered the correct pairs in all ten seeded trials. All 256 three-input Boolean functions passed residual synthesis. The C++ harness checks one transition on all 1,048,576 ordered frame pairs against adjacency and popcount. A deliberate inversion of one output failed before timing. Each timed batch is checked against full lookup.

## Timing

Microseconds per batch of 32,768 worlds, including packing and unpacking. Lower is better. Both endpoints use ordinary masks. GCC 14.2, C++20, -O3 -march=native, AMD EPYC 9V74. Each cell is the median of five process medians, with 15 shuffled rounds after warmup per process.

| Ticks | Adjacency | 2 KiB lookup | Hand circuit | Generated circuit |
|---:|---:|---:|---:|---:|
| 1 | 1,268.45 | **29.84** | 888.22 | 803.75 |
| 8 | 12,644.38 | **232.70** | 1,070.13 | 1,004.25 |
| 64 | 99,731.81 | 1,706.87 | 1,555.15 | **1,500.63** |

The initial single-batch [pilot](pilot.csv) at 64 ticks favored hand code (1,190 µs) over lookup (1,572) and synthesis (1,937). To reduce noise, the follow-up times repeated batches with a compiler barrier and normalizes by repetitions. At 64 ticks, generated code won against both alternatives in each of five follow-up processes. The medians differ by 3.5% against hand code and 12.1% against lookup. Treat this as a local result. Conversion is amortized across ticks, hardware load varied, and the same inputs are reused. The two circuits are algebraically equivalent and most of the gain over scalar comes from the supplied parallel layout. This does not isolate a causal benefit of the learned formula or establish a general compiler speedup. Offline table acquisition, synthesis and compilation are excluded.

## Reproduce

From this folder with Node, Python 3 and Linux GCC, run

    node oracle.js | python3 synth.py
    python3 check.py
    g++ -std=c++20 -O3 -march=native bench.cpp -o /tmp/ug13
    /tmp/ug13 > /tmp/ug13-replay.csv
    python3 report.py

The report reads the committed pilot, times.csv and run2.csv through run5.csv. The current benchmark reproduces the repeated design. Pilot timing used one execution per round. Each CSV measurement records the whole timed block in nanoseconds. Divide by repeats for one batch where applicable.
