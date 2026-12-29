# Experiment 14 · How many observations buy an exact circuit?

For the five-site one law, the main active learner needed **110 of 1,024 force queries at the median**. A query returns all ten output bits of a chosen ten-bit input. The learner knows that each output uses at most six input coordinates. This bound comes from Experiment 13. It receives no wiring diagram, pairing, number of neighbors, or expression for the law.

[Protocol](protocol.md) · [Learner](learner.py) · [Primary runs](results.json) · [Follow-up](followup.json) · [Sample transcript](trace.json) · [Recovered C++](learned.hpp)

## Observations

32 paired seeds per row. Min, median and max count distinct queried frames at certification. Every run had zero errors on all its unqueried inputs. The seeds change ordering on one fixed function. They are not independent laws.

| Maximum inputs per output | Selection | Min | Median | Max | Certified by 128 | By 256 |
|---:|---|---:|---:|---:|---:|---:|
| 6 | Random | 259 | 347 | 677 | 0 | 0 |
| 6 | Active after unique support | 104 | 110 | 122 | 32 | 32 |
| 7 | Random | 604 | 700.5 | 801 | 0 | 0 |
| 7 | Active after unique support | 604 | 700.5 | 801 | 0 | 0 |
| 6 | Early coverage, exploratory | 98 | 101.5 | 110 | 32 | 32 |
| 7 | Early coverage, exploratory | 245 | 252 | 260 | 0 | 29 |

## Why stopping is justified within the model

For each output bit, enumerate every size-k subset of the input positions. Any function of fewer bits can ignore extra coordinates, so this covers every dependency set of size at most k. A subset survives if all training rows with the same projected input have the same output bit. Reject it on the first conflict.

Any empty cell on any surviving subset permits two different completions. Once every cell is filled, compare the survivors on all possible inputs, with no additional queries. Stop only when they agree for every output. This proves uniqueness under the bound. The learner can construct two distinct valid hypotheses before coverage and has no distributional confidence parameter.

The main active policy waits for a single surviving subset per output. It then chooses the frame that fills the most empty projected cells across outputs. With seven permitted bits, the six true inputs can always be padded with any of four extra bits. Uniqueness of the subset is impossible even though the function becomes unique. So the primary policy makes precisely the random choices.

After seeing this failure, the [second policy](followup.py) scored missing cells across the union of all surviving subsets from the start, counting each subset once. This separates deciding what the system does from deciding which representation to use. It was designed using this law's results and requires fresh targets before claiming generalization.

## End-to-end audit

The seed-zero six-input active transcript contains 119 frames. The check independently reconstructs all ten coordinates from the samples, rejects every five-input explanation, and regenerates the source via Experiment 13. It is byte-identical to the full-table source. The C++ test recomputes ground truth from adjacency, verifies 905 withheld frames and checks 1,048,576 ordered state transitions. Pair checks repeat each force under 1,024 previous masks. They do not constitute additional unique force inputs.

The evaluator stores the ground truth and serves only point queries to the learner. The learner enumerates the input space internally and feeds its *inferred* completion to the earlier synthesizer. Only the representative trial is compiled. This saves oracle calls, with no claim of lower total compute or faster compilation.

## Failure outside the assumption

Change just output bit zero at the first unqueried frame (mask 0) in the representative run. The altered law produces the identical query transcript and the learner issues the same conditional certificate. It is now wrong at that frame. This adversarial exception is outside the six-input class. Without a restriction on the unknown function, every unqueried row allows such a change.

## Reproduce

From this directory with Python 3, Node, GCC supporting C++20 and NumPy for the exploratory run only, use

    python3 check.py
    python3 run.py
    python3 followup.py
    python3 check.py

The first command audits committed evidence without reading the full oracle. The middle two regenerate the records.
