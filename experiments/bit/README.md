# Experiment 09 · How much memory does prediction need?

A one-bit world has four fixed deterministic laws. One more bit of memory lets a single observer eventually predict every one of them perfectly. The observer simply repeats the previous observation.

## What counts as a bit?

Each run fixes one law f and one initial bit x. At each tick a fixed table reads (memory, x), simultaneously emits a forecast for f(x) and selects its next memory. The world then advances to f(x). The observer starts in state zero, sees neither the law nor a clock and cannot change the world during the census. Forecasts are transient outputs. There is no feedback register.

This is a census of possible observers. The search, scoring, timekeeping and test harness are external. No observer evolves or trains here. This small system replaces the graph universe of earlier experiments.

For n memory states there are 2n joint states. A binary implementation uses one world bit and ceil(log2 n) memory bits. For n=2, storing the law explicitly would add two fixed bits and the observer table eight fixed bits (four entries of two bits each). A writable law selector would count as additional mutable state. The two-bit result counts persistent changing state only.

## Exact census

Each of 2n table entries has 2n choices. Enumerate all (2n)^(2n) labeled tables, including unreachable entries. The entry at index 2m+x encodes twice the new memory plus the forecast. Run both starts for each law. Reject any table with a recurring error. Delay is the earliest tick from which all forecasts are right across all starts and laws, counting from tick zero.

| Memory states | Tables | Perfect eventually, all laws | Worst delay among winners |
|---:|---:|---:|---|
| 1 | 4 | 0 | — |
| 2 | 256 | 2 | 2 ticks |
| 3 | 46,656 | 356 | 282 at tick 2, 74 at tick 3 |

Under just identity and inversion, the same two binary tables win after one tick. The two tables store and read the previous bit directly or in complemented form. Both start in state zero, so their first guesses differ.

## Why this is tight

A memoryless observer seeing zero must eventually predict zero under identity and one under inversion. Zero recurs under both. No fixed answer works.

For all four laws, starting at zero, constant-one and inversion both produce 01. The next bit differs. Even unlimited passive memory cannot guarantee success at tick one.

Every trajectory is constant after at most one transition or alternates forever. Consequently x[t+1] = x[t-1] for every t ≥ 2. Storing x[t-1] attains the lower bound. On the reversible subset the equality already holds at t = 1.

## The intervention that breaks it

Observe 000, then force the current bit to 1. Constant-zero and identity have identical histories up to and including the forced input. Both winning observers predict zero. Identity returns one. No passive history of zeros could have settled this question. An observer that remembers the response to the probe can now distinguish the two laws.

## Reproduce

Run from this directory with Python 3. No packages required.

    python3 census.py > replay.json
    diff -u results.json replay.json
    python3 check.py

The census detects cycles exactly. The independent check simulates 4n steps per trace, enough for a transient and a full cycle in a space of 2n joint states. It verifies the delay histograms, witness tables and intervention.
