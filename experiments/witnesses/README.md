# Experiment 20 · Can we force unbounded memory?

We obtained **exact finite minima** for two predictors of the center bit from a positive time index. We did not prove unbounded growth for Rule 30. The single black cell at time zero initializes the simulation. Queries cover 1 through N−1.

| N | Rule 30 low first | Rule 30 high first | Seeded random low / high | Squares low / high |
|---:|---:|---:|---:|---:|
| 256 | 55 | 54 | 55 / 51 | 12 / 15 |
| 1,024 | 154 | 161 | 155 / 160 | 21 / 27 |
| 4,096 | 511 | 512 | 507 / 511 | 45 / 51 |
| 16,384 | 2,003 | 2,004 | 1,998 / 2,000 | 88 / 101 |
| 65,536 | 7,509 | 7,507 | 7,486 / 7,490 | 177 / 202 |
| 262,144 | 24,237 | 24,176 | 24,150 / 24,197 | 355 / 406 |
| 524,288 | **40,365** | **40,330** | 40,450 / 40,299 | 409 / 578 |

Rules 90 and 150 required one state each for their respective constant positive-time center sequences. Thue–Morse required two throughout. The random comparison is one Python pseudorandom stream seeded with 20, a scale reference only. Experiment 19's fixed tests on the largest sample gave 28,392 and 25,710. The new tests use all available continuations and have no fixed signature-length ceiling.

## Exactly what was minimized

Write each positive index in canonical binary. Its most significant bit is always 1. **Remove that bit** and read the rest in the indicated order, returning a binary output from the final state. The empty input represents time 1. The machine is deterministic, has no external clock, and must answer every word of length at most log₂(N)−1. Longer words are unconstrained. This convention was chosen to construct matching upper bounds after the [protocol](protocol.md).

Both numbers remain **lower bounds** for ordinary machines reading the full canonical input. High first, absorb the initial 1 into the start state. Low first, replace the output at each state by the output after a final 1. Neither change adds states. The reverse conversion may cost states.

## Proof for any finite sample of this shape

At each input prefix write the outputs of all allowable continuations in order of length and then binary lexicographic order, including the empty continuation. For low first, order equal-length continuations by their numerical value read low first. This order is shared across prefixes. After d low bits with value p the record is exactly the sequence at indices p + 2^d u for consecutive u starting at 1. High first, after reading the implicit 1 and d further bits giving total value q, append the blocks from q·2^j through (q+1)·2^j−1 for j starting at zero. Stop at N.

1. Collapse equal records and discard every record that is a proper prefix of another. Any two survivors disagree on a continuation available to both. A machine therefore needs at least one state per survivor.
2. Give each survivor a state, with its first bit as output. For either next digit, extract the subrecord for continuations beginning with that digit. Transition to any survivor extending this subrecord. Such a survivor exists because each nonempty subrecord occurs at a child prefix. The empty record permits any target.
3. Start with the record of the empty prefix. After reading any allowed prefix the current record extends its required record, by induction on the digits read. Thus the lower bound is attained.

[check.py](check.py) constructs these machines and checks every allowed word for every row and control. It also enumerates literal string continuations and checks pairwise conflicts through N = 256.

## The gap to infinity

For the square indicator there is a uniform witness. Choose d and each integer a with 1 ≤ a and a² < 2^d. Read a² in d low bits including zeros. Append the same positive high part u = 2^d + 2a to distinguish this prefix from every other b² in the family. The first index is (2^d + a)². The other differs by the nonzero amount b²−a² of magnitude below 2^d, less than either neighboring square gap. It cannot be square. The family grows without bound. Removing the last high 1 from each continuation gives the same argument under our convention.

Yet testing whether a binary number is square takes polynomial time in its bit length by integer binary search. Even a successful unbounded-state proof by itself would leave the linear-time prize open.

For Rule 30, if periodicity starts at tick T ≥ 0 with period P ≥ 1, a high-first machine can store the exact value below T and its residue modulo P thereafter. Updating the value by doubling and adding a digit never takes it back below T. Hence **T + P ≥ 40,330**. This weak necessary condition allows arbitrarily late periodicity. An unbounded family of distinguishable prefixes would rule out every such pair and settle nonperiodicity. We found no proof that the observed differences persist at arbitrary scales. These counts give no limiting frequency result.

## Reproduce

From this directory with Python 3 and NumPy, assertions enabled, run

```sh
python3 generate.py
python3 run.py
python3 check.py
```

The generator compares two packed implementations from Experiment 19 at every tick and writes a disposable center.bin. [Results](results.json) include both the fixed and growing tests. [run.py](run.py) computes the counts. No novelty claim is made for the minimization argument.
