# Utterance v0.4 · The stranger without a name

A learner can recover how to communicate with a stranger while remaining unable to identify them. Across 60 successful v0.2 partners per role, the model recovered **four conventions**. Even an observer with the complete physical behavior table can identify a uniformly drawn individual with probability at most **4/60** from these behaviors alone.

## What the learner sees

One side adapts at a time. Both roles take turns being the learner in separate runs. Each episode supplies a boundary, six fresh interactions, and one shared score per interaction. The opposite agent runs its frozen v0.2 policy. The learner gets no address, individual feedback or notice of a change within a meeting. Its underlying controller uses the private reading. Its adaptive layer sees only its own choice and the score.

The four available choices pass both wires through, invert the incoming pulse, invert the outgoing pulse, or invert both. The learner records scores for these choices. It starts every contact at pass-through. Compatible memories suggest which intervention to try next. With multiple candidates it prefers a choice that minimizes the largest remaining group, breaking ties by expected reward and then index. With one candidate it exploits the predicted best action. Without a match it tries untested actions in order. A contradiction at a repeated action clears local evidence. A complete new score row enters the book. Old entries are never removed.

This is a supplied deterministic consistency rule with at most 81 possible four-entry rows. The number of useful rows, scores and names of the corresponding people are not supplied. There is no model of persons inside the learner. It can miss changes that never affect its chosen actions.

## Two anonymous tours

Each of 64 observers per role sees all 64 opposite-role policies in a private random order, then again in a new order. The tours include the original partner. A separate clean run uses only the 60 successful source pairs per role. Identities are used by the evaluator to route encounters. No roster or elimination strategy is available to the learner. All trials reuse agents. The counts describe this population.

| Clean encounters | Turn 1 | Turn 2 | Turn 3 | Turn 4 | Turn 5 | Turn 6 |
|---|---:|---:|---:|---:|---:|---:|
| Memory, first tour | 1,876 | 5,166 | 6,901 | 6,840 | 7,200 | 7,200 |
| Memory, second tour | 1,876 | 5,408 | 7,200 | 7,200 | 7,200 | 7,200 |
| Fresh book, second tour | 1,876 | 1,792 | 1,792 | 1,740 | 7,200 | 7,200 |
| Frozen, second tour | 1,876 | 1,876 | 1,876 | 1,876 | 1,876 | 1,876 |

All 120 learners stored exactly four rows after the first tour. On the second tour, a score of zero or two identifies the required convention immediately. One leaves two candidates and a further probe separates them. All 7,200 final choices also succeed on all 256 joint readings. Memory saves exploration. The first turn still starts blind. The fresh control explores all four actions even if an early action works, so the timing advantage depends on that baseline. The [v0.3 rule](../v03/README.md) already repaired perfect pairs by turn three from fresh state.

## Why individual identity is unavailable

For each role, map the private sensor labels back to physical readings. Among the 60 successful agents only four distinct complete send/response tables remain, with multiplicities 10, 15, 17 and 18. Two agents with the same table produce identical pulses and actions on any common scene and received pulse. Induction therefore gives the same transcript under any adaptive interrogation through this interface. With equal priors, at most one correct guess per class is possible on average. The bound assumes a uniform independent draw without side information. It is not a bound for an observer given an identifying schedule or additional sensors.

The stronger test changes the original partner's outgoing bit after turn six, without telling the learner. In all 7,200 cases there is a different real partner whose unchanged table exactly equals the modified table. The audit checks all four interventions at every joint reading. No sequence of probes can distinguish those two explanations. In a balanced forced choice, expected accuracy is 50%. The learner makes no identity guess.

In the saved example A64 meets B64. After B64 flips its outgoing convention it behaves identically to B66. The score drops from two to one. Inverting the incoming pulse restores two on the next interaction. Across all cases, success after the switch was 0, 3,668 and 7,200 on the first three turns. This challenge begins with a book built from a full clean tour.

## When memory hurts

The full cohort includes four imperfect source lineages. Some choices now have context-dependent outcomes, violating the profile assumption. Only 7,200 of 8,192 meetings admit a fixed wire setting that works everywhere. After the second tour, fresh exploration reached this ceiling. Persistent memory reached 7,101. A profile seen in one context can mislead another meeting.

Two exploratory checks followed the [initial protocol](protocol.md).

- Require matching complete profiles in two separate meetings before trusting them. The full-grid count rises to 7,154. Three confirmations give the same total. This checks corroboration across meetings, without knowing if the people differ.
- Both agents learn simultaneously using the same rule and the clean cohort. After six rounds 2,214 of 3,600 pairings (61.5%) have a joint recommendation that succeeds everywhere. Changing both policies makes the other side's response less predictable. This additional schedule uses different pairings and memory histories, so the size of the drop cannot be assigned solely to simultaneous adaptation.

## Reproduce

Use Node.js, Python 3 and NumPy from this directory. The physical arena and frozen policies come from [v0.2](../v02/README.md).

```sh
python3 experiment.py > /tmp/anonymous.json
cmp results.json /tmp/anonymous.json
python3 followup.py > /tmp/anonymous-extra.json
cmp followup.json /tmp/anonymous-extra.json
python3 audit.py
```

[Learner](learner.py) · [Arena](experiment.py) · [Counts](results.json) · [Follow-up](followup.py) · [Additional counts](followup.json) · [Checks](audit.py)
