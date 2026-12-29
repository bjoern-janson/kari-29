# Experiment 15 · Can a learner revise its own dependency assumptions?

The learner starts with no input coordinates assigned to any output. When identical projected inputs yield conflicting labels, it can ask for more observations. A pair of inputs differing in exactly one coordinate with different answers proves that coordinate matters for that output. The learner retains the pair and rebuilds only the affected tables from all prior observations.

The supplied mechanism assumes stationary noiseless answers, ten binary inputs, ten binary outputs and direct access to chosen inputs. There is no six-coordinate ceiling. Revision adds coordinates monotonically. It cannot discard obsolete evidence if the law changes over time.

## Results

32 paired input shuffles per stationary target. The two ordinary targets are the Experiment 14 law and a variant that XORs input bit 0 into output bit 0. The singleton target inverts just output bit 0 on input 0. These are separate worlds from the first query. No change point is introduced mid-run.

| Target | Policy | Median queries to witness all dependencies | Median to exact table | Exact at 128 / 256 / 512 |
|---|---|---:|---:|---:|
| Original | Active | 59 | 110.5 | 32 / 32 / 32 |
| Original | Random | 131 | 347 | 0 / 0 / 31 |
| Extra input | Active | 62 | 147 | 0 / 32 / 32 |
| Extra input | Random | 131 | 491 | 0 / 0 / 18 |
| Singleton | Active | 864 | 1,024 | 0 / 0 / 0 |
| Singleton | Random | 880.5 | 1,024 | 0 / 0 / 0 |

Exactness is scored retrospectively by the evaluator. A missing or contradictory projected cell means abstention. For example, at 128 queries all 32 active extra-input learners had the right coordinates but still abstained. For the singleton, 31 active learners then had wrong complete models and one abstained. In every run the learner continued to 1,024 queries. First exact is not a guaranteed stopping time.

## Why the revision works

Given two inputs with equal projections but different output i, split their differing bits in half. Query the intermediate point. It must disagree with at least one endpoint on i. Repeat on the shorter conflicting pair, reusing cached values. Each conflict resolved this way can expose a missing coordinate in at most four additional queries for ten bits. Finding the conflict in the first place may be expensive.

Both policies collect the same first 16 examples. Active then resolves conflicts, or greedily fills as many unknown projected cells as possible. On a complete consistent model it audits unseen inputs in the remaining seeded order. Random follows the permutation throughout. The code counts queries, not CPU time. The driver computes metrics in isolation from selection. Seed-zero C++ predictors generated only from the first 256 examples of each ordinary target passed all 1,024 inputs per target, including 768 withheld.

## Thirty-two clean audits can still be misleading

After a model first survives 32 consecutive new agreeing checks, record that version as frozen. On the singleton, 32/32 active versions froze incorrectly and all were later refuted. Random froze 22 wrong versions and abstained from freezing in the other ten runs. No frozen version was wrong on either ordinary target. Seed zero active had an apparently good model at 114, froze at 146 and found the exception at 696. Its final missing dependency was witnessed at 954.

Across seeds the median first query of mask zero was 538 active and 502 random. Exposure alone need not reveal the violation. Considering every possible single exception location instead, the clean active freeze histories leave 28,194 out of 32,768 seed-location combinations unobserved (86.0%). For any such location, the altered world produces the same history through freeze. Random leaves 20,076 (61.3%) unobserved because it generally freezes later. This is a coverage calculation, not an equal-budget advantage. At exactly q distinct queries, a uniformly hidden singleton is still unseen with probability (1024-q)/1024 for either policy.

## Discovery versus repair

The projected-table representation needs all 1,024 inputs for an output with ten relevant coordinates. This is a limitation of that representation. In an exploratory control we kept each frozen predictor and replaced one answer at its first refutation. That recovered the whole law in 27/32 active runs. In the other five the learner had already encountered input zero before freezing and generalized it over a larger cell. Patching one row left 2–14 errors.

Separately, replaying Experiment 14's 119 examples and forcing input zero reveals the mistake immediately. A one-row exception patch then works for this target. After querying the missing one-bit neighbors of zero, 129 total examples witness all ten dependencies of output zero. Another exception at mask 5 is still compatible with every one of those examples. This forced demonstration is excluded from the blind results.

## Reproduce

From this directory with Python 3, Node and GCC supporting C++20, run

    python3 run.py
    python3 audit.py

[Protocol](protocol.md) · [Learner](learner.py) · [Driver](run.py) · [All trials](results.json) · [Audit](audit.py) · [Audit results](audit.json) · [Generated C++](learned.hpp)

The audit reconstructs witness sets and output tables from the saved 256-query traces for the two ordinary targets. It runs the C++ against a separate neighbor-set reference, checks recorded trial invariants, replays active singleton freezes for the patch control and checks the forced counterexample.
