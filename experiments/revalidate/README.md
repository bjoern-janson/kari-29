# Experiment 17 · Which observations deserve another check?

On the five-site one law, a greedy schedule built from past failures covered all twenty familiar changes with a median of **four distinct probes** from 256 archived observations. The same specialization left most changes in one unfamiliar family undetected.

## Decision and cost

Experiment 16 combined a verification schedule with an evolving learner. Here the archive and number of verification opportunities are fixed to isolate probe selection. The Experiment 15 learner first chooses 256 inputs. Each prior change is replayed across this archive. The selector sees only which inputs disagreed in each episode. It chooses the input catching the most uncovered past episodes, removes those episodes from consideration and repeats. When all detectable episodes have been covered the cycle restarts. Ties follow archive order. This greedy set-cover rule is supplied. The chosen probes are learned.

In the [seed-zero example](example.json), the selected masks are 1015, 511, 763 and 1017. The first catches ten historical changes. The next three add six, three and one respectively. Frequency ranking can choose multiple inputs that expose the same failure.

Every schedule gets 32 live verification slots. The first changed slot ranges over 1–16 and is hidden. Until the first disagreement the stationary and changed histories produce identical observations. It is therefore exact to score the first mismatch along the no-alarm schedule. We do not measure subsequent relearning. This is a changed monitoring setup, so its slot delays cannot be compared directly with Experiment 16's total query delays.

Full historical replay costs **5,120 additional answers per archive**, assuming those past regimes can be queried. No historical answers are charged to the fixed baselines. There is no demonstrated overall compute saving. Even saving eight live calls per episode would require 640 episodes to amortize this cost. The primary metric measures detection latency under fixed budgets. It does not imply saved calls. If old failures are already logged, their marginal collection cost may differ.

## Primary results

Each historical change toggles one output when its endpoints have two or three common neighbors. Familiar tests reuse these twenty changes. Pairs combine two distinct trained mechanisms in 190 ways. Unfamiliar tests use ten individual links at each of two new neighbor counts. The singleton sweep tests one changed input at each of 1,024 possible locations. Controls leave all answers unchanged. Seeds 0–31, all 16 switch slots, equal weight within each family. Repeated cases share histories and are not independent samples.

| Family | Coverage hit by 8 | Random hit by 8 | Coverage mean delay | Best fixed mean delay |
|---|---:|---:|---:|---:|
| Familiar | 100% | 41.57% | 2.216 | 3.702, dense first |
| New pairs | 100% | 64.80% | 1.553 | 2.095, dense first |
| One common neighbor | 65.00% | 98.89% | 4.808 | 1.241, most active outputs |
| Zero common neighbors | 22.50% | 99.14% | 7.634 | 2.310, random |
| Uniform singleton | 0.45% | 0.78% | 8.973 | 8.965, any distinct sequence |

Delay starts at one and costs nine for misses within eight slots. Fixed comparators use archive order, random permutation, input density or output popcount. Frequency alone caught 78.32% of familiar changes within eight. Scrambling the historical correspondence reduced the coverage strategy to 27.19%. No monitor raised a stationary alarm. Every coverage cycle was at most eight probes, so its misses remained misses through slot 32. For uniformly located singletons, only the number of distinct probes matters.

## Exploratory follow-up

After seeing the primary failures, alternate learned and random probes. Test on new seeds 32–63 with the same change families. Restrict historical replay to a seeded subset of the archive in the reduced-cost variants. These seeds do not supply a new distribution of laws.

| Policy | Historical answers | Familiar | Pairs | One neighbor | Zero neighbors |
|---|---:|---:|---:|---:|---:|
| Random | 0 | 41.78% | 64.64% | 98.83% | 99.08% |
| Dense first | 0 | 76.99% | 93.96% | 96.46% | 16.68% |
| Coverage | 5,120 | 100% | 100% | 69.06% | 28.44% |
| Alternating, 16 inputs | 320 | 59.39% | 83.59% | 97.89% | 92.77% |
| Alternating, 64 inputs | 1,280 | 76.23% | 93.73% | 97.30% | 90.90% |
| Alternating, 256 inputs | 5,120 | 91.50% | 98.48% | 96.41% | 89.49% |

All percentages are hits within eight slots. The mix is a hand-set safeguard. No policy here learns when to stop trusting past experience. How to price an unknown future mix of failures remains open.

## Reproduce

Run from this directory using Node and Python 3. No third-party packages are needed.

    python3 run.py
    python3 followup.py
    python3 check.py

[Protocol](protocol.md) · [Policies](policies.py) · [Primary counts](results.json) · [Follow-up counts](followup.json) · [Verification](check.py)

Each results array stores cases, hits by eight, hits by end and summed capped delay. The verifier regenerates the same archives and schedules, independently reconstructs answers with neighbor sets and checks all counts by forward simulation or direct first-visit counting for singletons.
