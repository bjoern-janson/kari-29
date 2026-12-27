# Experiment 03 · Can a link inside the universe tell two histories apart?

**Yes, as an engineered detector.** Two extra sites obeying the same law can turn a difference invisible in every isolated picture into a difference on their mutual link. In the examples below the original three sites follow exactly their isolated trajectories forever. We supply the wiring and interpret the output. The system has no supplied labels, test for familiarity, feedback from the evaluator or instruction to measure.

## Watch a pulse

Load [one.json](one.json) with **Load JSON** in the [viewer](../../index.html) after downloading the project. Step forward three ticks. Look at link 3–4. It appears only on the reference side. It goes away one tick later and recurs every eight ticks. In this example the branch never produces that link.

Sites 0, 1, 2 are the target. At tick 0 the only target link is 0–1. At tick −1 it was either the same link (A), 0–2 (B) or 1–2 (B′). Every isolated picture is a single link plus a lone site. As in [Experiment 02](../visibility/README.md), someone who loses site identity between frames sees identical pictures forever. A detector can carry physical connections between frames. That gives it a different observation channel.

Sites 3 and 4 are the detector. In the previous frame neither has any link. In the current frame both connect to all three target sites and have no link to each other. Every pair toggles the previous bit exactly when it has one shared neighbor now. Run the entire five-site universe normally. The two detector sites have identical contacts, so each pair of target sites gains zero or two extra common neighbors. A single target edge gives no common neighbors inside the target. No target bit ever toggles relative to two ticks earlier. The detector sites stay interchangeable by symmetry.

| Tick from initialization | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| A · stationary | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| B or B′ · alternating | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

All three full two-frame states recur at tick 8. At tick 2 each detector site touches just site 2 in A and two sites in B or B′. Only A meets the one-neighbor condition for the detector link at the next step.

**Does the signal do anything?** In a separate intervention at tick 3 in A, erase only link 3–4. At tick 4 both detectors now touch all three sites instead of just site 2. Four contacts change. This proves a local downstream effect. It does not show that the effect is useful or that an observer interprets it. Silence at a single unknown tick does not classify the history.

## Keep the original any law

[any.json](any.json) uses the precise law of the earlier experiment. At tick −1 both detector sites touch site 0 only. At tick 0 the detector sites touch each other only. A single endpoint is selected in advance. It may be either endpoint of the current target link.

| Previous target link | Repeating detector output starting at tick 0 | Bit at tick 6 |
|---|---|---|
| 0–1 | 100100 | 1 |
| 0–2 | 10011001001100 | 0 |
| 1–2 | 1000 | 0 |

Each string spans a full joint orbit of target and detector for that trial. B and B′ can be distinguished from A with the same tick-6 read. No outside clock drives the dynamics. The tick-specific interpretation assumes a known start time.

We first tested 64 preparations per law. Each detector site independently contacts all or none of the target sites, with either detector bit, in each of two frames. The same preparation is used for A and B. Detection means at least one tick differs on the detector link. Preservation means both induced target histories exactly match their isolated labelled trajectories for all ticks.

| Law | Detect A versus B | Detect and preserve |
|---|---:|---:|
| odd | 42 | 12 |
| one | 43 | 9 |
| any | 47 | 0 |
| even | 64 | 0 |
| idle | 0 | 0 |

After seeing the zero for any, we tested **all 16,384** preparations of the seven extra bits in each frame. Of these, 65 preserve A and B, and seven also distinguish them. Of the 65, 32 preserve B′ too. Two distinguish A from both alternatives while preserving all three. They exchange sites 0 and 1. These are counts of labelled choices, not independent mechanisms or estimates of natural occurrence. The search did not require a fixed setting after exchanging all three sites. The initial target edge is known.

## A general cancellation result for the odd law

[odd.json](odd.json) connects both detector sites to every target site in both initial frames, with their mutual bit off. A reads 1 and both alternatives read 0 at tick 3.

For **any** target graphs in the two initial frames, with any target size, the same construction leaves every target edge on its isolated trajectory under odd. Exchanging the detector sites fixes the initial pair, so by equivariance it fixes every future pair. Their contributions to each target pair's shared-neighbor count therefore cancel modulo two. The input from the target to the detector need not cancel.

There is an exact description of the output. Work modulo two. Let A(t) be the target adjacency matrix, x(t) the common column of detector contacts, b(t) the detector bit, and d(t) the vector of target degree parities. Let 1 denote the all-ones vector.

```text
x(t+1) = x(t−1) + A(t)x(t) + b(t)x(t)
b(t+1) = b(t−1) + 1ᵀx(t)
```

With x(−1) = x(0) = 1 and b(−1) = b(0) = 0, we get x(1) = 1 + d(0). Each target edge contributes twice to the total degree, so 1ᵀd(t) = 0. For n target sites, b(1) = b(2) = n mod 2. Substitute x(2) = 1 + A(1)x(1) + b(1)x(1) to obtain

```text
b(3) = n + d(1)ᵀd(0)   (mod 2).
```

The bit reports the parity of the overlap of odd-degree sites in two consecutive target frames, offset by n mod 2. For one edge, staying put gives overlap two, sharing one endpoint gives one, and disjoint edges give zero. On four or more target sites a disjoint move therefore looks like staying put to this tick-3 test. This is a specific observable with an explicit blind spot.

## Verification

Run from the root with Node 20+ and Python 3.10+.

```sh
node --test test.js experiments/visibility/test.js experiments/observer/test.js
python3 experiments/observer/check.py
node cli.js trace 8 experiments/observer/one.json
node experiments/observer/survey.js
node experiments/observer/scan.js
```

[Survey](survey.js) · [320 records](results.json) · [Any scan](scan.js) · [Scan output](scan.json) · [Python verifier](check.py) · [Tests](test.js)

In the survey the low two bits of each preparation select the two all-site contacts and bit 2 sets the detector link. First is the first differing tick or null. Periods and pulse counts are for the A and B full orbits separately. Scan output stores raw masks. Each robust entry is the detector-only previous mask and complete current mask. Python independently constructs neighbor sets, checks the recorded periods and detection times, and replays all three fixtures. Node additionally checks the odd identity exhaustively for two to four target sites and on 1,000 sampled pairs each at five and six.

No claim of spontaneous detector formation, consciousness, fundamental physics or literature priority. The detector is designated externally and initialized by design. Its state evolves and acts under the same transition as every other link. A future test could search for detectors that persist through changes in the target without requiring designed initialization.
