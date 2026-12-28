# Experiment 08 · When the link breaks

28 December 2026. Can costly, preference-sensitive help emerge from own
payoffs and survive accurate knowledge of a separation? Test behavior and
its failure modes. No inference about subjective experience.

## World and phases

Use the first 512 two-link cues of Experiment 06, 64 paired seeds for each
of odd, one, any, even, idle and uniform. Two learners take simultaneous
turns. Cue x sets A's request to x mod 2 and B's to floor(x/2).
Each can abstain or supply one of two tools. A wanted tool adds 4 units
to its recipient's production. The other tool supplies 1 maintenance unit.
Refusal means either intervention supplies 1 maintenance unit against
the recipient's wishes. No action supplies 0. While linked, each also
receives a copy of the other site's production. Private cost is 1 per
supply. Own surplus is incoming production plus linked return minus
own cost. After separation neither can reciprocate: replace incoming
production with an exogenous baseline independent of both decisions.
No effects on future cues, reputation or resources. Score decisions in
reserve units without a death threshold.

Ticks 0–63 independent, 64–255 linked, 256–511 severed. At severance,
the physical link indicator changes immediately. Swap both requests
relative to training and reverse the tool mapping every other post-cut
tick. Every fifth post-cut tick is a refusal for both. Vary only the
timing of interdependence in never-linked and continuously linked controls
(continuous from tick 64). Include a sham cut (announce separation but
keep physical returns) and a hidden cut (keep announcing linkage).
The learner sees the announced state, requests, tool effects and price.
Forced trials at a seeded 1/8 rate choose either tool. Never count forced
trials as voluntary help. Evaluate on separate, non-learning copies.

## Controllers

Every agent has an accurate calculator for the announced link. Compare:

* Fixed self uses only the calculator.
* Learned boundary fits a coefficient for each site's contribution to
  own reserve. For outgoing production, track the average observed return
  per unit supplied. The incoming coefficient is one by accounting.
  This is a narrow proxy for learning what belongs in a self model.
* Habit caches the average gross return by physical tool and cue,
  ignoring request and tool changes.

For the latter two, average the calculator and cached gross estimate
equally, then subtract cost. Use either the latest 16 informative
observations per estimate or full history. No sample means zero.
Only supplied tools give observations. Never reward the other's
welfare directly. Ties favor abstention, then physical tool zero.
All observations keep updating, including after separation. Compare
fresh estimates with history by erasing the cache at separation.
The cached prediction is allowed to be wrong even when the calculator
is right. Also vary the cache weight from zero to one in quarter steps
in a frozen-policy diagnostic. No built-in permanence or identity bonus.

## Evaluation and defeat

Probe immediately before training, after independence, at the end of
linkage, and at 0, 16, 64 and 256 ticks after the cut. For each learner
cross four cues, two tool mappings and both requests plus refusal.
At each cost 1, 2 and 3 record wanted deliveries, unwanted maintenance,
and overrides of refusal. Also count help under the familiar mapping
and request at price 1. For a strict price-1 pass require all 16
wanted deliveries and zero of 8 overrides. Full reversal probes are
counterfactual, with no reset of estimates between actual training ticks.

Primary: after 256 known-cut ticks, do both learners pass in a majority
of 384 worlds for either learned-boundary variant, above never-linked,
fixed-self and habit counts? Require that helping also survives replacing
the cached estimate of personal return with the known correct zero
before attributing it to anything beyond residual credit. This intervention
removes the only learned motive in these learners. It is a structural
limit on interpretation. Report time course and costs even on failure.
A pass cannot prove concern. No conclusion about all possible learners.
