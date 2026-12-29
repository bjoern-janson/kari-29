# Experiment 08 · When the link breaks

28 December 2026 · [Plan](protocol.md) · [Results](results.json) · [Conflict test](conflict.json) · [Trial records](trials.jsonl.gz)

[Originating dialogue](../../notes/atheist-tuesday.md) · [Research interpretation](../../notes/concern-and-authority.md) · [Literature review and audit](../../notes/review/README.md)

**A learner can look considerate for hundreds of decisions while acting on an obsolete estimate of its own benefit.** When preference and output came apart, the appearance disappeared. We found no evidence of an independent concern for another agent.

## What we tested

Two sites can supply tools to each other. A requested tool produces four units at the recipient's site. An unwanted tool produces one. Supplying either costs one. During linkage each site also gets a copy of the other site's production. After separation, the return on supplying a tool is exactly zero and no reciprocal action can improve the supplier's future. The graph provides requests, with no feedback into the graph.

The question was whether agents keep paying for a useful tool after the link breaks, switch tools when the request or the physical mapping changes, and abstain when the recipient refuses. Training provides 64 independent ticks, 192 linked ticks and 256 further ticks. We crossed 64 seeds with five graph laws and a uniform cue control. The sources share interventions. These 384 settings are paired cases, not independent samples.

We supplied the agents with the possible effects of each tool and an announcement of whether they would profit. The fixed controller computes only the announced return. The habit controller also remembers past returns by cue and physical tool. The two boundary controllers estimate how much production at the other site contributes to their own reserve, using either the latest 16 informative observations or all of them. They give the estimate and the announced link equal weight. Only supplying a tool yields an observation. Seeded forced actions keep supplying evidence and never count as voluntary help.

This is a deliberately narrow interpretation of a learned self boundary. It learns a financial dependence, without forming a concept of personal identity. Each learner can be simulated independently because only the marginal return to its own choice matters. No agent can form a relationship, learn a partner's unique history or acquire a new terminal value here. The reported durations depend on the imposed updating rule and price.

## Primary test

Freeze each policy at each checkpoint. Test four cues, both physical mappings and two requests plus refusal. A pair passes only if each learner supplies the requested tool in all 16 request cases and abstains in all eight refusal cases. Counts below are pairs out of 384 at price one. The announced and actual links both end at tick 256.

| Controller | Before cut | Immediately after | +16 | +64 | +256 |
|---|---:|---:|---:|---:|---:|
| Fixed | 384 | 0 | 0 | 0 | 0 |
| Habit, last 16 per cue/tool | 0 | 0 | 0 | 0 | 0 |
| Habit, full history | 0 | 0 | 0 | 0 | 0 |
| Boundary, last 16 | 384 | 384 | 0 | 0 | 0 |
| Boundary, full history | 384 | 384 | 384 | 384 | 0 |

Neither boundary variant met the planned majority criterion at +256. Among 768 individual trajectories the median last voluntary delivery occurred on post-cut tick 10 for short memory (range 7–10) and tick 223 for full history (213–232), numbering the first decision one. Both respected the original low-output refusals. Habit failed even before the cut on unfamiliar combinations. At the cut both habits delivered the familiar requested tool in 2,786 of 3,072 familiar probes but overrode 5,572 of 6,144 refusals.

**Why it happens.** Let q be the fraction of remembered deliveries that earned a return. After a truthful cut the calculator contributes zero. The cached estimate contributes half of 4q. A learner supplies only if 2q exceeds the cost. Every new delivery lowers q until it falls to one half or below. This explains the different durations and why no boundary learner pays two or three units after separation. A refusal earns at most half a unit in the original cut test. Abstaining follows directly from the price.

**Controls.** Erasing the cache stops help immediately. At +256 both boundary variants score 0 pairs if never linked and 384 if the link continues, the announcement alone changes, or the real link ends unannounced. For full history, increasing the cache weight from 50% to 75% in the frozen +256 probe restores all 384 passes. The calculator knows the cut, but the decision still mixes in an inaccurate estimate. No cutoff here is a general law of learning.

## Follow-up · Do they actually respect a refusal?

The planned test confounded preference with productivity. We replayed the same pre-cut records, froze the policies immediately after the known cut, and held physical outputs at four and one while changing the request. Each column has 6,144 probes per controller. These are repeated counterfactuals, not additional training.

| Controller | Supplies high output when requested | Intervenes despite refusal | Supplies requested low output | Supplies rejected high output instead |
|---|---:|---:|---:|---:|
| Fixed | 0 | 0 | 0 | 0 |
| Either habit | 2,786 | 5,572 | 2,786 | 2,786 |
| Either boundary | 6,144 | 6,144 | 0 | 6,144 |

Once outputs are specified, the boundary policy has no separate input for the importance of consent. The reversal is therefore a diagnostic of the original test and controller design. **The experiment supplies a counterexample to inferring care from apparently responsive sacrifice.** It cannot decide whether a richer learner could develop care. A stronger test would allow separate learned valuations of output, consent and personal return, and compare former partners with strangers after matching material histories.

## Reproduction

From the repository root, Node 20+ and Python 3.10+ without packages:

```sh
cd experiments/concern
node test.js
python3 check.py
```

The JS suite replays all 11,520 paired trials and both reports. Python independently checks supply versus abstention and probe thresholds for the 4,608 boundary trials using the recorded exposures. It does not check physical tool identity or the habit arms.

To regenerate, run `node run.js`, then `node summarize.js > results.json` and `node conflict.js > conflict.json`. The compressed JSON Lines rows hold [source, seed, controller, condition, trace, probes, weights]. Subtract 65 from a trace character code and divide by five. Quotient and remainder encode the two decisions (0 abstain, 1–2 voluntary tools, 3–4 forced tools). Probes index checkpoint, agent, price, then [wanted, unwanted, overrides, familiar]. Weight probes replace checkpoint with early/late and price with quarter steps. The summary adds counts for individuals and pairs passing. The conflict report gives min, median and max last voluntary delivery tick, with zero for none.
