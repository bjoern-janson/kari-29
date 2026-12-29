# Experiment 31 · Can we forget histories that cannot threaten the bound?

**We can classify the part of the search that stays above −7 for arbitrarily long runs.** If the center alternates forever and the score of every left prefix stays at least −6, the center starts white and the initial left half must be the seven-site pattern. Any first departure forces a score of −7 or less within 18 sites counting the departure itself. Before the first crossing the score is at most 8, attained at length 190. This is a computer-assisted result using the width-20 necessary condition from [Experiment 25](../support/README.md).

The unrestricted question is whether a history that has crossed down can recover. Through 585 flips, after a visit to −7 or lower the score stays at or below −3. The unrestricted peak through 596 flips is exactly 8, and the proposed ceiling of 14 holds through 600. We did not prove a recovery bound for all lengths.

## Score and scope

Read the initial sites from −1 leftwards. Write d(n) = n − 7w(n) for a single row with w(n) black sites in its first n left cells. A white cell adds 1, a black cell subtracts 6. The maximum over all rows producing n center flips is D(n). These results allow any initial right half. They do not assume that a tested row occurs in the single-seed evolution.

## Why the first exit is forced at any distance

1. The reference row has black sites at positions congruent to −1 modulo 7. Its center begins at zero and flips every tick. Its score cycles through −6 to 0. If the first departure inserts a black cell where the reference is white, the score immediately falls to at most −7. The only other option is to omit the black site after m = 7k matching cells.
2. With the center fixed, the nearest left neighbor L at tick m depends bijectively on the initial bit at site −(m+1) once nearer sites are fixed. The difference propagates at unit speed through the left input of Rule 30. Thus the first m neighbor labels match the reference and the next label is opposite.
3. [transfer.py](transfer.py) follows this reference path in the deterministic strip graph. At multiples of seven, the pair of graph state and time modulo four first repeats at m = 70, returning to m = 42. Departures have possible 18-label continuations only at m = 0, m = 14 and m = 42 + 28k for k ≥ 0. There are 20, one and one continuations respectively. All graph states have an outgoing edge, so shorter prefixes are covered. An initial center of one is checked separately. All 49 length-18 neighbor words in that phase cross by the third site.
4. To avoid extrapolating in k, propagate the 18-bit difference between the candidate and reference columns. Let T(j,t) denote the reference at site −j and time t. Define e(j,u) as the difference there at time m+1−j+u, for 0 ≤ u < 18. Differences before the front are zero. With A = T(j,m−j+u) and B = T(j−1,m−j+u), solving Rule 30 one site to the left gives

       e(j+1,u) = e(j,u) XOR (A OR B)
                  XOR ((A XOR e(j,u−1)) OR (B XOR e(j−1,u−2))).

   Initial data are the zero center difference and the neighbor difference word. Once j = m+1, the initial bit to score is the u = 0 entry, followed by u = 1 one column farther left and so on. Only entries at nonnegative physical times affect those outputs.
5. For the recurring branch, increasing m by 28 preserves the reference phase and adds exactly the same 28-column map to the difference pair at the front. That pair returns to its starting value after 256 applications. The entire family therefore reduces to 256 cases, with period 7,168 in the departure position. The longest survival after departure is 17 scored sites before crossing. The peak before crossing is 8. [audit.py](audit.py) independently reconstructs whole columns for one complete orbit and the repeated endpoint, without the difference recurrence. Both checks use the same strip graph.

Thus the only infinite **left** row staying above the cutoff is the tile. This does not imply the right row is unique. The result concerns the first departure, not later attempts to climb back.

## What merging buys and what it costs

[guard.cpp](guard.cpp) explores both phases with the inverse diagonal recurrence, without dropping branches at −7. At horizon H, all histories satisfying d(n) + H − n ≤ 14 can safely share a terminal state. Even all white cannot exceed 14. For H = 600 this first happens at 84 black sites. The search expanded 165,815,724 prefixes. Among visited nodes the peak was 8, and the peak after falling to −7 or below was −3. Every hidden descendant at length t has score at most t − 588. This yields the stated limits at 585 and 596. A genuine 190-flip row from [Experiment 27](../inverse/README.md) attains 8.

The restricted 585-step search expands only 675 prefixes, with at most three active at any depth. That count excludes the work needed to certify safe removal of the other branches. The 32,768-step probe also omits those branches and cannot certify the unrestricted ceiling.

## Why simply clipping the score fails

Replacing every score below −B by −B gives a clipped score at n equal to the larger of d(n) and the greatest gain on a segment ending at n minus B. This follows by induction on the update. A 31-white segment from Experiment 29 causes a false alarm at B = 16. In the 8,192 reused trials of 4,096 updates, B = 0 caused 517 false alarms, B = 4 caused 28, B = 16 caused one and B = 17 caused none. No universal safety follows from the sample.

## Reproduce

From this directory use Python 3, NumPy and C++17 with assertions enabled. The exploratory finite-orbit proof followed the [initial protocol](protocol.md).

```sh
test -f ../support/graph.txt || (cd ../support && python3 build.py)
(cd ../potential && g++ -O3 -std=c++17 samples.cpp -o /tmp/u29 && /tmp/u29 > /tmp/rows29)
g++ -O3 -march=native -std=c++17 guard.cpp -o /tmp/u31
for n in 64 128 256 384 511 560 600; do /tmp/u31 "$n" 14 || exit 1; done > survey.txt
python3 frontier.py
python3 probe.py
python3 transfer.py
python3 audit.py
```

[Orbit records](orbits.json) · [Restricted search](frontier.json) · [Probe](probe.json) · [Clipping](clipping.json) · [Unrestricted search](survey.txt)

Survey columns give horizon, ceiling, phase, expanded and closed prefixes, maximum visited score, its first depth, and maximum visited scores after reaching depths below zero of at least 1, 7, 14, 21, 28, 42, 70, 105, 140, 210, 280, 350, 420 and 490. −9999 means no visit. This is a computational argument, without Lean formalization or a novelty claim.
