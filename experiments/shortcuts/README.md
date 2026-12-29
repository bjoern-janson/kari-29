# Experiment 19 · Can a build learn to skip time?

For **241 of 256** elementary cellular automata, the search found a finite machine that answers any single cell query directly. The initial state is always one black cell at the origin on an otherwise white infinite line. This restriction matters. The 241 rules generate exactly **128 distinct histories**. Their first 64 by 64 paired samples already distinguish 128 histories, and the saved machines have only 128 different serializations.

## Census

| Training grid side | Certified rules | Center training ticks | Center candidates passing all 4,096 unseen ticks |
|---:|---:|---:|---:|
| 64 | 210 | 256 | 240 |
| 256 | 237 | 1,024 | 246 |
| 1,024 | 241 | 4,096 | 246 |

The full search missed 30, 45, 73, 75, 86, 89, 101, 110, 124, 135, 137, 149, 169, 193 and 225. At the largest size 13 ran out of sample depth and two failed reconstruction. Of those 15, rules 73, 110, 124, 169 and 225 passed the separate center test on ticks 4096 through 8191. Only the full search has a proof step.

Rules 0 and 204 took two states each. Rules 90 and 150 took four each. The largest saved machine has 62 states. These are upper bounds. The census including training, simulation, verification and reflection checks took about 36 seconds on this host. Once built, a query takes max(bit_length(t), bit_length(|x|)) transitions, so tick one trillion at the origin takes 40. This counts digit transitions and excludes loading, integer handling and the initial build.

## Why the certificate covers all times

The [protocol](protocol.md) supplies a binary representation. Each machine starts in state zero and reads paired digits of time t and distance k from low to high. Symbol 2i+j encodes time bit i and distance bit j. The output encodes the cell at +k in bit zero and at −k in bit one. Training merges subgrids with matching leading samples and follows the four even/odd subgrids recursively.

[The checker](prove.py) first verifies that extra high zero pairs preserve outputs. It then explores all reachable combinations of five copies reading (t,k), (t,k+1), (t,k+2), (t+1,k+1) and (t+1,k), tracking addition carries and whether each input is zero. Every pair of nonnegative integers has a padded encoding long enough to finish the additions.

At every reachable combination with finished additions it checks the seed when t is zero, the origin update when k is zero, and both updates at distance k+1 with the correct neighbor order. This covers every site. Induction on t gives the unique history. Exchanging output bits also passed the checker for every corresponding reflected rule.

## Rule 30 · exploratory follow-up

The grid search encountered 85, 1,365 and 21,845 sample patterns before exhausting depth. Those counts describe search work. A separate [distinguishability test](bound.py) gives actual lower bounds on the number of states for a deterministic finite automaton reading the canonical binary time once and returning the center bit from its final state.

| Center ticks starting at zero | Low bit first | High bit first |
|---:|---:|---:|
| 256 | 31 | 15 |
| 1,024 | 127 | 63 |
| 4,096 | 508 | 253 |
| 16,384 | 1,985 | 1,014 |
| 65,536 | **7,269** | **3,983** |

Let c(t) be the center bit. For each d from 0 through 12 and every d-bit prefix p read low bit first, record c(p + 2^d u) for u from 1 through 15. Each u supplies the same continuation to every prefix and ends in a genuine high one. If two records differ, the two states reached after those prefixes must differ, since the same continuation would otherwise give the same output. There are 7,269 distinct records among 8,191 prefixes. In the opposite direction use positive prefixes 1 through 4,095 followed by all 16 four-bit continuations. Smaller rows truncate the prefix sets to stay within the sample.

A fixed finite witness excludes small machines even for an infinite solution. It cannot establish unbounded growth. The low-first test itself saturates at 2^15 possible records. Larger machines, other representations and other algorithms remain possible. None of the three Rule 30 questions about eventual periodicity, limiting balance or sublinear computation is settled.

## Reproduce

Run from this directory with Python 3 and NumPy, assertions enabled.

```sh
python3 run.py
python3 bound.py
python3 check.py
python3 query.py 90 1000000000000 0
```

[Results](results.json) record every search. [Machines](machines.json) stores the first certified machine per rule as transition rows and outputs. [Bounds](bounds.json) stores both witness counts. The query arguments are rule, time and signed position. The example returns 0.

The audit checks all rules against direct neighborhood simulation for 64 ticks, rechecks certificates and reflections, injects a wrong seed, tests distant Rule 90 cells against binomial parity and independently recounts signatures. The bounds run compares two implementations of all 65,536 center bits and checks the first 32 updates against Experiment 18.
