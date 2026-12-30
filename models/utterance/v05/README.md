# Utterance v0.5 · The Mirror

Two learners developed signals for unfamiliar scenes despite seeing different coordinates. Both could change their vocabularies at the same time. **Grounding the intended example worked. Moving a word away from the mistaken guess added no clear benefit.**

## A conversation with no playlist names

Each round offers four new scenes. Each agent privately picks the scene it is asked to describe. Both send one signal before receiving feedback. Each guesses the other's target and then gets to see which scene the sender meant. The two targets can differ. The agents have no access to the other's coordinates, dictionary or predicted distances.

In [pair zero](example.txt), A introduced ten signals and B four. Both used all fourteen in testing. For the signal displayed as *penu*, B originated it, A subsequently sent it 17 times and B identified A's target all 17 times. In reverse A understood 13 of 14 uses. These are counts from a single pair. The sounds are readable labels assigned after training by the v0.1 generator. The agents exchange integers. The test measures reference, not similarity of subjective experience.

## What was supplied

This forks the task from [v0.4](../v04/README.md). Each scene is a random point on a three-dimensional unit sphere. Each learner has a fixed private orthogonal transform and unequal axis scales, followed by tanh and independent noise. Both views therefore retain related neighborhoods. There is no supplied category list or transformation dictionary. The common scene space, aligned pointing, distance metric and learning algorithm are substantial assumptions.

Each agent may mint up to 24 tokens in its own namespace. It uses its nearest prototype or coins if the nearest squared distance exceeds 0.55 and it has capacity. Both can reuse the other's tokens. Known outgoing prototypes move 7% toward the current use. Known incoming prototypes move 18% toward the demonstrated target. Unknown words start at that target. Guesses precede both updates. Both updates can affect the same word. No learning or coinage occurs at test time.

A wrong guess for a known signal in the correction arm also moves its prototype by 0.12 times the vector from the mistake to the target. The random comparison uses a uniformly sampled non-target on the same error trigger within its own run. These rules were supplied. No learner chose when to defer, invented syntax or learned the concept of correction.

## Paired results

64 independent simulated pairs each trained for 512 rounds and tested in 256 new four-choice scenes in both directions. Each row aggregates 32,768 guesses. Standard errors use variation across pairs.

| Training | Accuracy | Shift messages across test rounds | Mean dictionary size |
|---|---:|---:|---:|
| Demonstrate target | 86.30% | 24.83% | 14.53 |
| Also contrast actual error | 86.33% | 24.79% | 14.97 |
| Contrast random alternative on error | 86.69% | 24.87% | 15.38 |
| Freeze A halfway, contrast errors | 85.12% | 24.32% | 14.47 |
| Scramble scene alignment, contrast errors | 24.88% | 25.06% | 29.50 |

The correction advantage over grounding was 0.027 percentage points with a paired standard error of 0.243 points. It helped 30 pairs, tied two and hurt 32. Both adapting beat freezing A halfway by 1.21 points on average. Freezing also stops A from introducing words or learning new ones, so this comparison cannot isolate strategic adaptation.

When both learn, training messages can diverge. We therefore also trained three silent listeners on exactly the same A-to-B stream from the positive arm, including the original B's error events. Grounding alone reached 86.11%, contrast with B's error 85.75% and random contrast 85.83%. Feedback about another listener's mistake can be a poor guide to your own. The original guess is computed from available observations, so it need not supply independent evidence. These comparisons test specific update rules. They do not settle whether historical human corrections carry additional information.

## Reproduce

Python 3 and NumPy. [Protocol](protocol.md) · [Model](mirror.py) · [Simulation](experiment.py) · [Per-pair counts](results.json) · [Paired analysis](summary.txt) · [MusicTax audit and planned listening study](musictax.md)

```sh
python3 experiment.py > /tmp/mirror.json
cmp results.json /tmp/mirror.json
python3 analyze.py | diff summary.txt -
python3 check.py | diff example.txt -
```

The check replays pair zero with separate scalar nearest-neighbor calculations and checks the negative controls. The human listening study has no results.
