# Experiment 07 · Instrumental convergence · 28 December 2026

Does selection for different ends produce memory that pays off outside the
original objective? This is a finite test of behavior with a shared sensor,
not a test of intelligence in general. Register hardware and mutation are
supplied. No fitness term rewards memory, prediction or transfer.

## Environment and selection

Reuse Experiment 06's 76-bit policies. A cue (two graph links) indexes one
of four locations. Choose side 0 or 1. One side has ore and the other is
safe. After acting, observe one bit: whether your chosen side had ore, even
if somebody else took a share. A register bit that changes costs one point.
No action reveals a preferred answer or the other player's objective.

64 independent seed indices per condition. Use the first 224 cues from
the odd, one, any, even, idle and uniform random streams of Experiment 06.
Cross fixed vs changing deposits with scarce vs abundant supply. Use a
seeded random four-bit map, redrawn every 16 ticks if changing. Two agents
at the ore each collect 1 when scarce, 2 when abundant. A lone hit earns 2.
Partners rotate in a round robin every 32 ticks through all seven peers.
Use one agent per role. At each tick reward 16 times the following quantity,
minus own changed bits.

| Role | Quantity |
|---|---|
| Gather | Own collection |
| Explore | Visit a side different from the last visit to this location, first visit counts |
| Defend | Safe visits, doubled for two consecutive safe visits after the first |
| Compete | Own collection minus partner collection |
| Cooperate | Sum of both collections |
| Reproduce | Births from banking four collected units per birth, carrying the remainder |
| Conserve | Avoid changing side from the previous tick, first tick counts |
| Random | A seeded table of 0–3 for each cue and chosen side |

Roles are payoff proxies. Births do not change population size. No shared
register, cultural archive or learned communication. In isolation there is
no partner, including for collection and score. Use identical seeds and
mutation proposals for mixed, isolated and drift runs. Start with constant
actions and no writes. At each of 256 rounds each agent proposes one bit
flip. Compare mutant and incumbent against the same current peer genomes
over the full trace from blank memory. Accept ties and improvements
simultaneously. Drift accepts all. Record policies halfway and at the end.

## Transfer and failure conditions

Freeze each policy. Evaluate all eight payoffs on fresh changing maps and
uniform cues, with a scripted independent fair partner. Pool four 224-tick
traces, two per supply level, resetting memory between traces. Compare
against (a) the best of 16 fixed cue-to-side policies separately per payoff
over the pooled traces and (b) the same genome with writes disabled. A win
requires 0.05 reward units per tick above BOTH, after costs. Exclude the
training role. A broad pass requires wins on at least three other roles.
Also report native wins, individual transfer cells and blocked-write costs.
Payoffs are correlated, especially those derived from collection.

Primary setting: mixed, changing, scarce. Pool six cue sources equally.
Require at least five of eight roles to pass on a strict majority of their
384 runs and beat drift in pass count. Otherwise reject frequent broad
convergence here. Report static, abundant and isolated comparisons, plus
halfway counts for competition and cooperation. Same seed across conditions
means paired cases, not independent samples. Do not select policies on tests.

## Removal

For primary worlds replace all agents with fresh opposite constant founders
and new mutation streams, replaying the same world. Also replace one role
at a time with the same fresh founder and evolve it against frozen survivors.
Count recovery only where the original passed, retaining all denominators.
Frozen peers carry behavior across the intervention. A difference can be
due to altered selection pressures, not necessarily knowledge transmission.
