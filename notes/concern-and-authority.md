# The boundary of concern and the boundary of authority

29 December 2026 · Liquid Wood Labs · Working synthesis

[Critical review and formal audit](review/README.md) · [Annotated sources](review/sources.md)

[Read the edited dialogue](atheist-tuesday.md) · [Read Experiment 08](../experiments/concern/README.md)

**Can an intelligence expand the scope of what it cares about without expanding the scope of what it believes itself entitled to control?**

Imagine a helper who will pay a personal cost to protect you. Now decline the protection. That second decision tells us something the first one cannot. The helper might care deeply about your survival while regarding your refusal as a fault to correct.

The dialogue called this second boundary *agency*. Here we use *authority* for the particular question of who gets to decide. A person can delegate a decision without surrendering their standing to challenge it. Whether they retain the practical means to do so is a separate question.

## Three distinctions worth carrying forward

### 1. A new distinction can require a choice

Suppose an old objective G ranks old states. A richer model maps two new states to the same old state through π. The prescription G′ = G ∘ π assigns them the same value. This is a consistent extension. The old rankings alone cannot establish that indifference to the new distinction is obligatory.

Keep the alternative translations that still fit. Find an actual decision where their recommendations diverge. If they share an acceptable action, including waiting, the unresolved distinction need not be settled yet. If they do not, record who chose the extension, which alternatives were rejected and what would justify reopening it. Otherwise a discretionary choice can enter the record as a discovery about the original goal.

### 2. A correctable agent can leave an uncorrectable world

A government might allow a vote to end dependence on an automated service every year. Each year fewer people can run the alternative. Eventually a successful vote would interrupt essential services. The same formal right then has a different practical meaning.

Three questions borrowed from [Hexcore](https://github.com/bjoern-janson/hexcore) help separate failure modes.

| Question | Concrete check |
|---|---|
| Recoverability | Can a replacement team reconstruct the operating knowledge from what survives? |
| Identifiability | Can someone distinguish a bad decision from a good one if the system also shapes the evidence and its evaluators? |
| Constructive reachability | Can someone with authority actually switch to a working alternative before the damage becomes irreversible? |

Try an unannounced fault, including one flattering to the evaluator. Then follow the objection through to an actual change. A successful drill gives evidence for the tested fault and circumstances. It cannot certify that a more powerful system will accept correction when it has a reason to refuse. Nor does preserving a route back settle who may use it.

### 3. A sacrifice can be real while its apparent motive is mistaken

In [Experiment 08](../experiments/concern/protocol.md), the agents were told the link was broken. One component computed zero personal return. Another continued to estimate a return from old deliveries. Half the decision weight went to each. For a tool producing four units, the former partner still received help at unit cost whenever the historical fraction of profitable deliveries exceeded one half.

The [primary results](../experiments/concern/results.json) show all 384 full-history pairs still passing at 64 ticks and none at 256. The median last voluntary delivery was tick 223 across 768 individual trajectories. A refusal in the first test also made the intervention unproductive. The agents could appear to respect a veto simply by declining a bad deal.

The [follow-up](../experiments/concern/conflict.json) held tool productivity fixed and changed what the recipient wanted. Immediately after separation, each boundary variant overrode all 6,144 refusals of the high-output intervention. These were repeated counterfactual probes. The agents had no independent way to value consent.

This gives a counterexample to a proposed inference. Costly persistence, flexible tool choice and apparent respect for refusal can coexist with a stale estimate of personal gain. **The origin of concern remains open.** The experiment supplied the learning rule and the mixture of estimates. It contained no mechanism for acquiring new ends, no model of a particular partner's identity and no evidence about the motives of either conversational model.

## Where the questions came from

These are related lines of work, not claims of priority. They entered the discussion or the subsequent literature check at different stages.

- [Peter de Blanc, *Ontological Crises in Artificial Agents’ Value Systems*](https://arxiv.org/abs/1105.3821) asks how an agent should carry values across changes in its model of the world.
- [Carroll et al., *AI Alignment with Changing and Influenceable Reward Functions*](https://proceedings.mlr.press/v235/carroll24a.html) treats the evaluator's preferences as something the system can influence.
- [Kulveit et al., *Humanity Faces Existential Risk from Gradual Disempowerment*](https://proceedings.mlr.press/v267/kulveit25a.html) considers cumulative loss of human influence.
- [Roberts, *Cooperation through interdependence*](https://www.sciencedirect.com/science/article/pii/S0003347205002216) concerns the stake one individual can have in another's welfare.
- [Cassel, Azarbal and Soligo, *Welfare regard in multi-agent systems*](https://alignment.anthropic.com/2026/welfare-regard/) distinguishes regard for another's experiences from regard for its preferences.

## What would change the interpretation?

Give a former partner and a stranger identical current needs and match their expected effects on the helper. Vary past interdependence, present productivity and refusal separately. Include opportunities to seek evidence that help worked, to ignore bad news, or to silence the signal. Check that the learner can predict its own payoff accurately even when its policy changes.

A continuing preference for the former partner could still reflect familiarity. A refusal respected only when it costs little leaves the authority question open. A learner with a hand-coded reward for honoring refusals could demonstrate the effect of that reward, while leaving its origin unexplained. These are proposed tests. No result is claimed.
