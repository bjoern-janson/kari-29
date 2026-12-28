# Experiment 07 · Do different goals lead to the same skill?

28 December 2026 · [Protocol](protocol.md) · [Results](results.json) · [Memory probe](probe.json) · [Reversal](reverse.json)

**Broad transfer failed the planned test.** A follow-up found that agents trying to avoid ore often learned something that could help collect it. Reusing the skill took a specific change to both actions and feedback. The agents did not discover that change themselves.

## What evolved

Two links in an eight-site graph select one of four locations each tick. An agent chooses a side and learns whether ore was there. Eight agents with different payoffs rotate partners every 32 ticks. Each can read and overwrite four memory bits using the mutable instructions from [Experiment 06](../learning/README.md). Every bit change costs 1/16 of a reward unit. The graph supplies cues. Resource placement, interactions, memory and evolution are external additions.

We used 64 seeds across five graph laws and a uniform random cue control. Six sources reuse each seed's other inputs, including the exam, so the 384 cases per role are paired across sources. The primary condition changes deposit maps every 16 ticks and splits scarce ore between two successful claimants. Each role accepts mutations that preserve or improve its payoff against the current peers. A round compares both versions in the same 224 ticks. Updates take effect together.

Freeze each genome and score it on four fresh traces with uniform cues, changing maps and random partners. Each payoff win requires a margin of at least 0.05 reward units per tick above the best of 16 memoryless policies on those traces and above the same genome with writes disabled. The latter is itself one of those 16. A broad pass requires wins on at least three other payoffs. Native wins use the original payoff on the new traces.

## Primary results

Each count below is out of 384. Drift accepts every mutation. Solo removes the partner. Restart and replacement are separate interventions below.

| Training payoff | Native wins | Broad at 128 | Broad at 256 | Drift at 256 | Solo at 256 |
|---|---:|---:|---:|---:|---:|
| Gather | 160 | 72 | 137 | 6 | 162 |
| Explore | 384 | 3 | 0 | 6 | 0 |
| Defend | 169 | 0 | 1 | 12 | 1 |
| Compete | 179 | 74 | 139 | 24 | 139 |
| Cooperate | 80 | 62 | 101 | 0 | 179 |
| Reproduce | 1 | 77 | 150 | 6 | 172 |
| Conserve | 0 | 3 | 1 | 12 | 1 |
| Random | 0 | 1 | 4 | 18 | 4 |

We required at least five roles to pass in a majority of cases and beat drift. **Zero did.** Four payoffs tied to collection accounted for 527 of 533 passes. They are correlated tests. Exploration rewards changing sides, so even an unreliable response to changing deposits can beat a fixed policy there. Conversely, conservation and the fixed random reward table have optimal memoryless solutions by construction. A perfect score on these two cannot beat the baseline. Reward scales also differ, particularly for births. The threshold is absolute. These facts limit the interpretation of the count as breadth.

### How the environment mattered

| Condition | Broad passes out of 3,072 at 256 |
|---|---:|
| Changing, scarce, mixed | 533 |
| Changing, abundant, mixed | 658 |
| Changing, scarce, solo | 658 |
| Static, scarce, mixed | 122 |
| Static, abundant, mixed | 121 |
| Drift in each condition | 84 |

Scarcity reduced transfer in the mixed runs. In abundance the partner never affects a mutation's advantage, so the mixed and solo outcomes are identical. In competition, a split changes both players' collections equally. Subtraction cancels the effect even under scarcity. That role cannot test an arms race here. Cooperation rewards joint collection but agents cannot send messages. This design does not establish a uniquely collective capability.

### Does the skill come back?

Among 533 original broad passes, **255** passed again after all agents were replaced. **274** passed when replacing only that role against frozen survivors. **194** passed under both interventions. The new founders used opposite constant actions and fresh proposals matched between interventions. Frozen peers can change payoffs, but the experiment provides no way to copy their memories. The 19-case difference does not establish cultural transmission. See [counts by role and source](results.json).

## Exploratory follow-ups

**What information survived?** We presented one visit to each location for every four-bit map in all 24 orders. A lookup table fitted separately for each genome predicted each ore position from final memory alone. We fitted on even permutations and evaluated on odd ones, with half credit for ties. This tests new orders of the same maps. Defenders averaged 69.0% and gatherers 68.8%. Their drift controls already reached 65.3% and 64.6%. Storage alone is weak evidence here. No selected genome decoded all four positions perfectly in this test.

**Can the opposite objective use it?** For each policy we manually inverted the choice at every location. In a two-sided world that also reverses every hit. Swapping the two feedback instructions per cue therefore restores exactly the original memory trajectory, including cost. No new mutation or fitting is involved.

| Source → target | Unchanged | Invert action only | Invert action and feedback | Drift with both |
|---|---:|---:|---:|---:|
| Defend → gather | 1 | 1 | 176 | 12 |
| Gather → defend | 2 | 1 | 154 | 0 |

Among the 169 successful defenders, 161 became successful gatherers with the full change. Among 160 successful gatherers, 150 became successful defenders. This transformation exploits an exact symmetry of the supplied sensor. The payoffs themselves differ because defense rewards streaks and gathering depends on scarcity. The result shows how a useful behavior can be hidden by the way actions and observations are encoded. It does not show autonomous goal switching or general intelligence.

## Reproduce

From the repository root with Node 20+ and, for the independent exam check, Python 3.10+ and NumPy.

```sh
cd experiments/instrumental
node test.js --full
python3 check.py
```

The JS suite replays training and both interventions. The Python check independently scores the saved genomes and both reversal variants. It does not replay selection. To regenerate all records and reports:

```sh
for law in odd one any even idle coin; do node run.js "$law"; done
node summarize.js > results.json
node probe.js > probe.json
node reverse.js > reverse.json
```

Each compressed JSON Lines file contains [seed, setting, arm, proposal count, cells]. Each cell holds the genome in hex, the eight-bit exam win mask and the number of changed bits across 896 exam ticks. Cells and mask bits follow the role order above, gather first and least significant. In results.json the matrix is training role by exam payoff. Drift is repeated across conditions because it ignores the training environment. The full record count includes these repeats and both checkpoints.
