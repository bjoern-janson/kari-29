# Experiment 34 · The death of a convention

**Announcing the norm usually reinforced it. Updating the announcement sometimes helped a challenger stick.** The effect of higher-order beliefs was small compared with the effect of getting the report itself.

This is a symbolic signaling game with simulated beliefs. It borrows the sound generator from [Utterance](../../models/utterance/README.md). The five sounds are fixed and there is no sentence planner here. A convention means a sound reliably distinguishes genuine amusement from polite acknowledgment. The experiment measures changes in that association. It does not measure moral norms or establish how humans use emoji.

## Main test

Each seed has two groups of eight, 40 warm-up rounds and 48 follow-up rounds. Contacts, speaker styles, intentions and sampling draws match across arms. A uses private exchanges. B adds group frequencies. C also uses global frequencies. D, E and F have the same history as C through warm-up. Every agent in D, E and F gets the identical report on the word with the highest usage gap in the previous 12 rounds. The gap is the fraction of genuine messages using it minus the fraction of polite messages using it. For example, 70% versus 20% gives a gap of 0.50.

| Arm | Believed probability a peer got the report | Probability attributed to deeper levels |
|---|---:|---:|
| D · private | 25% | 25% |
| E · public | 100% | 100% |
| F · partial awareness | 100% | 25% |

D models mistaken uncertainty about delivery. E approximates public knowledge through at most four levels. E minus F isolates the extra modeled levels while keeping direct beliefs about peer receipt fixed. This is a finite approximation with assigned beliefs. The model does not infer a delivery process or establish literal infinite common knowledge.

Mean gap of the original leader in the final 12 rounds, with confirmed replacements out of 128 trials per setting.

| Arm | Cooperative gap | Replaced | Imitation gap | Replaced |
|---|---:|---:|---:|---:|
| A | .702 | 4 | .030 | 26 |
| B | .728 | 2 | .021 | 22 |
| C | .725 | 3 | .021 | 24 |
| D | .806 | 0 | .063 | 18 |
| E | .811 | 0 | .064 | 17 |
| F | .808 | 0 | .064 | 16 |

Under imitation, E minus C was +.0430 (paired standard error .0060). E minus D was +.0014 (.0050), and E minus F rounded to .0000 (.0026). With cooperation E minus F was +.0029 (.0012). The evidence for a substantial independent effect of deeper awareness is weak. Only 3 of 128 public imitation trials ended with persistent divergence between groups. In C through F, 23 imitation seeds already had a starting gap below .10. Selecting a recent leader also permits regression to the mean. Comparisons against C address this better than a before/after drop.

Replacement requires a different word to lead by usage gap with gap at least .10 in both final six-round windows. Retention uses the same standard for the original word. Many runs satisfy neither. Divergence requires different persistent local leaders. We do not equate loss of meaning with replacement.

## Exploratory feedback test

After inspecting the main results, we switched imitation on at round 41 to start from a strong cooperative convention. The mean starting gap was .743. Every 12 rounds the system can now report on the language produced under earlier reports.

| Public reporting policy | Final gap | Retained | Replaced |
|---|---:|---:|---:|
| No bulletin, frequencies only | .070 | 25 | 15 |
| Single initial report | .142 | 52 | 6 |
| Repeat initial word and strength | .324 | 119 | 0 |
| Update word and strength | .212 | 88 | 12 |
| Keep initial word, replay updated strength | .223 | 92 | 6 |

The final control reuses each seed's exact sequence of evidence weights from the update arm. Six paired trials had a confirmed replacement only when the word could change, zero only under the fixed name. This is an exploratory comparison. Repetition and refreshing alter both salience and learning. The fixed-name control is an artificial intervention.

**Seed 29** shows the mechanism. Across five successive 12-round windows including the last warm-up window, the leader under refreshed reports was zune, zune, zune, kari, kari. The matched-strength control had zune, zune, zune, kari, zune. The fourth window's new leader appeared in both. The next bulletin helped determine whether the switch lasted. The last window is an outcome and receives no subsequent bulletin.

## Mechanism and limits

- Each round agents exchange one sound with a random partner, usually within their group. Every eighth round uses global matching. Intents are fair independent bits. All agents learn their partner's actual intent afterward. Private counts decay toward one per meaning and sound by a factor of .90. Extra initial counts favor zune for genuine and pora for polite.
- A speaker scores sounds by six times predicted genuine probability, negated for polite speech, plus private style and .55 times log familiarity. Half the agents in the imitation setting use the genuine goal for both intentions. No direct novelty bonus or popularity penalty exists. The reporting rule itself favors the announced sound by adding 12 times its gap to the genuine count, decaying by .93 per round. Reinforcement therefore has a built-in mechanism.
- At depth zero use the empirical posterior. Each further level anticipates a peer's posterior by blending informed and unaware beliefs, then predicts word choices and adds four expected examples per intent to the base counts. The model uses its own counts as a proxy for peers and assumes unaware peers reason without a report. It blends beliefs before the nonlinear choice function. It is not a full Bayesian game.
- Depths 0–4 are weighted by discounted log likelihood of the partner's labeled word, with a .025 penalty per level per round and .94 discount. These are learned weights over a supplied menu. All levels are computed. No computational saving is claimed. At depth zero D/E/F coincide. At depth one E/F coincide. At identical delivery beliefs all three coincide. [Checks](check.py) test these controls.
- [Results](results.txt) include the 75% private prior, early and late paired differences with Monte Carlo standard errors and positive/negative seed counts. These describe simulation variation only. Ties use the first sound. The rare empty intent class uses a zero frequency. A and B have different histories from C and are descriptive comparisons.

## Reproduce

Run in this directory with Python 3 and NumPy.

```sh
python3 run.py > runs.json
python3 feedback.py > feedback.json
python3 analyze.py > results.txt
python3 check.py
```

[Protocol](protocol.md) · [Game](game.py) · [Main trials](runs.json) · [Feedback trials](feedback.json)
