# Experiment 11 · Where should the simulator spend precision?

A link whose corruption would cause the most damage can be a poor place to spend the next unit of computation. All results are exact finite counts for this model. Links are candidate regions. No agent boundaries are inferred.

## A counterexample you can replay

Under the even law take the complete state (3,5). Compare two decisions. First, flip just one bit of the true first output and evolve exactly. Second, compute just one link exactly at every tick and give the others the default force. Sum disagreements over eight new frames.

| Link | Damage from forcing one error ↑ | Error when only this link gets precision ↓ |
|---|---:|---:|
| 01 | 25 | 21 |
| 02 | 16 | 15 |
| 03 | 18 | 17 |
| 12 | 20 | 17 |
| 13 | 16 | **13** |
| 23 | **27** | 21 |

The all-default rollout loses 17 bits. Protecting 23 increases error by four. Protecting 13 saves four. Site 2 is isolated in mask 5, so 23 has no common neighbor. Its default force is already correct on the first step. Link 13 has a common neighbor at site 0. Precision there immediately corrects a mistake. Subsequent interactions determine the final totals.

Across all 4,096 states per law, count a miss only if every maximally damaging link loses to some other link for precision. Odd and one miss 1,766 each, any misses 1,592, even misses 2,144. Restricting to unique influence maxima gives 1,032/2,076, 936/2,496 and 1,212/2,028 respectively. This diagnostic uses the exact future. It is unavailable to the allocator. Damage from one forced error and usefulness over eight ticks answer different questions.

## Allocation from the snapshot

See [protocol](protocol.md) for the design and [census](run.js) for the cost schedule. These totals count errors across 196,608 bit predictions per row, lower is better. The primary budget is 120 abstract units for eight ticks. The law and pair of masks are given at the start. All methods use their own evolving inputs.

| Law | Fixed first three | Rotation | Random mean | Degree free | Degree charged | Best static | Cached degree | Future oracle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| odd / one (each) | 59,016 | 64,960 | 58,659.6 | 56,016 | 60,552 | 58,176 | 55,648 | 37,686 |
| any | 68,682 | 71,126 | 69,098.4 | 65,676 | 72,554 | 68,016 | 65,583 | 47,434 |
| even | 75,648 | 78,268 | 75,645.6 | 71,268 | 75,320 | 72,704 | 71,404 | 48,510 |

Idle has zero error everywhere. Odd and one coincide because two sites can have at most two common neighbors here. The future oracle scores all 42 fixed subsets of size zero through three per snapshot. Best static picks one subset across the entire population separately for each law. Neither is an online search. Random averages all 20 three-link choices. Rotation advances a three-link window through lexicographic link order.

A degree score counts incident links other than the candidate. At four sites its ordering also gives the first-order fan-out proxy. For parity laws this counts potential next-force changes exactly for a flip of the current link. For any, another common neighbor can block propagation. Identical current graphs can have different futures due to the other mask.

## Cost and limitations

Prices describe a hypothetical scalar circuit. They do not measure runtime. Static wiring and the common advance are outside the comparison. A 15-comparator stable sort costs 45 units. Six scores cost another 6 for volatility, 18 for degree, 6 for single-wedge risk, or 36 for combined benefit. Charging degree leaves 57 units, enough to protect only one link throughout (40) with 17 stranded. Prices and the restriction to whole eight-tick commitments matter. [Results](results.json) include half, double and zero overhead, budgets of two, three and four, and unused units. Unaffordable methods are omitted. JS evaluates the loss of each candidate with a shared table for tractability. The charged scalar implementation is checked against that evaluator on every mask. No real-time acceleration is claimed.

### Exploratory follow-up

After inspecting the main result, we compared best static and [two caches](compiled.js). A 64-byte degree table maps the current frame to three links. Pay one lookup and one final mask adjustment, drop the lowest selected bit on the last tick and spend 115 units on 23 link evaluations. This changes both timing and scheduling freedom. The cache beats best static by 4.35%, 3.58% and 1.79% respectively. Setup is excluded for both caches. They assume repeated use.

The decisive control is a 64-byte force table per known law. Index it by the current frame on every tick and XOR with the other frame. Eight lookups and eight XORs give **zero errors** across every snapshot. Thus selection is unnecessary here if that memory is available. The force table grows as 2^(n(n−1)/2) entries. This study leaves open whether selective precision pays beyond the lookup regime. [Cache results](compiled.json).

## Reproduce

From this directory run the following commands. No dependencies are required beyond Node and Python 3.10+.

    node run.js > /tmp/fidelity.json
    node compiled.js > /tmp/fidelity-compiled.json
    node test.js
    python3 verify.py

The JS checks replay all saved data, verify budgets and compare the local masked force to the table. The separate Python implementation uses adjacency matrices and checks the primary degree, static, random, oracle, cache and diagnostic counts. No fitted parameters or stochastic trials.
