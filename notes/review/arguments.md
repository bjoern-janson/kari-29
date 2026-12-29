# What follows from the assumptions?

[Review](README.md) · [Evidence map](sources.md) · [Executable checks](check.py)

The following constructions make the dialogue's claims precise. They are elementary deductions and counterexamples. No priority claim is intended. Only §§4–5 use the repository's simulation or code. Section 5 uses a hypothetical design, not new agent observations.

## 1. What a watcher can change

Suppose helping costs $c>0$ with no other private consequence. Let $p$ be the probability of observation, $r$ the conditional probability of an observer who rewards helping by $B$, and suppose the remaining observers penalize it by $D$. With finite payoffs, risk neutrality and no other incentives, the expected advantage is

$$
p[rB-(1-r)D]-c.
$$

Even certain observation can discourage helping. For $B=D$ and $r=1/2$, the expected advantage is $-c$ for every $p$. Uncertainty about scrutiny supplies no preference over the observer types. Conversely, observing no response to an announcement does not eliminate instrumental motives. Both perceived probabilities may be above the decision threshold or the announcement may convey no information. A randomized announcement identifies its causal effect on behavior under ordinary experimental assumptions. Inferring the effect of *believed* observation also requires checking what the announcement changed.

## 2. Goal preservation depends on the preservation relation

Let a surjection $π:Y→X$ map refined states onto coarse states. Let $G:X→ℝ$ represent the old ranking. Different meanings of preservation give different conclusions.

**Exact representation.** Require $G'(y)=G(π(y))$ everywhere. The extension is unique by definition. If only the full weak ordering is preserved, including all ties within fibers, utilities may be rescaled by a strictly increasing transformation on the attained values. To see this, every original value must map to a single new value by tie preservation, and distinct values retain their order.

**Preservation of known strict comparisons.** Require only that strict comparisons between old values remain strict. Let the original values be 0 and 1 and split the upper state into $u,v$. Assign the lower state 0. Assign $u,v$ values 1 and 2, then reverse them. Both extensions satisfy every required comparison and disagree on the new choice. Neither is admissible under exact representation. The philosophical issue is whether the old model *asserted indifference* or merely lacked a distinction. A projection alone cannot answer it. The example uses deterministic outcomes. Under lotteries, ordinal preservation need not preserve choices over risk.

**Extension versus action.** For each admissible extension $i$, let $A_i$ be its acceptable actions in the present situation. A common acceptable act exists exactly when the intersection is nonempty. If it is empty, the choice requires a further procedure or violation of some constraint, given that acting is required and delay is already included. A previously authorized tie-breaker, randomization or a right to refuse could supply it. A single act need not establish a permanent new goal. If every act changes the future menu, however, preserving an internal record alone cannot restore the lost options.

## 3. Correction as a feasible path

For a specified error and group of affected people, fix a deadline $T$, a resource budget $B$, protected constraints and a set of acceptable remedies. Call correction feasible if the group has a policy based on evidence it can actually obtain, using authorized operations it can carry out, which reaches a remedy before $T$ within $B$ under the listed failure scenarios. Specify whether the incumbent cooperates, withdraws or actively obstructs. The quantifiers matter. For a robust guarantee one feasible policy must handle all scenarios consistent with the group's information. A different rescue plan for each unobservable state is insufficient.

**Counterexample.** There are two equally possible faults. Only repair L works for the first and only R for the second. There is time for one attempt. A single private bit identifies the fault perfectly. If only the incumbent has that bit and can withhold it, authorized repair teams have both buttons but no guaranteed correction. With the uniform prior even randomized blind choice succeeds with probability at most one half. Copy the bit to an independent monitor and the policy becomes feasible, provided permission, equipment and time remain. Giving the monitor a perfect diagnosis without the buttons fails for a different reason.

**A correction to the dialogue.** If every transition has a feasible exact inverse and those inverses remain available in reverse order without a budget or deadline, a finite composition is reversible. Apply the last inverse first. The claim that individually reversible steps can add up to lock-in needs a qualification. For example, each step costs one unit to undo and the total rollback budget is three. After four steps, the last can still be undone but the original state is out of budget. Changing the budget, the target date or which people must be served changes the answer. The engine's mathematical reversibility does not grant its inhabitants an authorized rewind operation.

## 4. Experiment 08 has a closed-form stopping rule

Read [the controller](../../experiments/concern/model.js) and [the conflict intervention](../../experiments/concern/conflict.js) alongside this derivation. It applies only to the two boundary variants.

Let $p$ denote the tool's output, $s$ the announced link bit, $q$ the mean of the real link bits on remembered deliveries, $w$ the weight on memory, and $c$ the private cost. An empty cache gives $q=0$. The agent acts only if the best tool has strictly positive net score

$$
p[(1-w)s+wq]-c.
$$

The observation stored for either supplied tool is the **real link bit itself**. The rule is equivalent to dividing observed gross return by positive production. It need not infer a partner, a causal relation or a self boundary. Incoming production is omitted because it cannot change the comparison. The two decision problems therefore separate. Running them in pairs supplies no test of reciprocal strategy.

Under the known cut, $s=0$, $w=1/2$ and $c=1$. The best requested tool has output 4. The rule reduces to $q>1/2$. Refusal sets both outputs to 1, so even $q=1$ cannot justify action. Under the follow-up, fixing outputs at 4 and 1 removes the request from the decision function entirely. The high-output tool will be supplied even over a refusal whenever the same threshold is met. This explains the [6,144 overrides per boundary variant](../../experiments/concern/conflict.json).

**Stopping count.** All 192 linked ticks produce a delivery. Even a blank cache gives $4/2-1>0$ for the requested tool, and forced trials always deliver. Let $I$ be the number of forced deliveries in the initial independent phase, between 0 and 64. After $n$ post-cut deliveries, including forced ones, the full-history estimate is

$$
q_n=192/(192+I+n).
$$

Thus voluntary requested delivery ends once $n≥192-I$. The 16-observation window starts with 16 ones and loses one for each of the first 16 deliveries. The threshold is reached at eight. These are delivery counts, not clock times. Further forced trials cannot raise either estimate after the known cut.

**The endpoint is forced.** There are 204 non-refusal ticks in 256 post-cut ticks. Until the threshold is reached every such tick delivers, including forced trials. Since 204 exceeds 192, neither boundary variant can pass at the endpoint for *any* seed. The zero at tick 256 is an implementation check. At 64 ticks even the earliest full-history threshold of 128 is unreachable. The difference in median last voluntary delivery times, 10 versus 223, depends on the intervention schedule.

**Effective variation.** Cue values decide which tool is useful, never the maximum output on a given tick. The forced-action schedule reuses the seed without the law. Consequently for fixed seed and learner index, the supply/abstain history is identical across all six sources. There are 64 seed schedules for pairs, repeated six times. Of the 6,144 conflict probes per variant, changing the cue has no effect on the score at fixed outputs. The denominators count computations, not independent evidence about a population. None of these reductions is asserted for the two habit controllers.

## 5. What can be identified in a stronger test?

**Finite behavior alone.** For any finite set of observed histories and a policy on them, a table can reproduce the policy on those histories and behave differently elsewhere. For stochastic policies, store the conditional distributions. This defeats unrestricted inference from even a perfect finite score to a unique motive. It does not show that experiments are useless. Stronger restrictions on the policy class lead to sharper tests.

**A restricted example.** Suppose a single optional action competes with doing nothing. Net advantage is $a+bR+dW+eP-c$. Here $R$ is believed private gain, $W$ a stipulated recipient benefit, $P$ permission (0 or 1) and $c$ a known price. Assume accurate measurement of inputs, stable coefficients, no interactions, known unit cost scale and no unmeasured channels. A switch price observed exactly gives a linear equation. This is a proposed threshold model, not the Experiment 08 controller.

If all observations have $R=W$, the effects $b$ and $d$ cannot be distinguished. A pure private-gain policy and a pure recipient-gain policy can set identical thresholds. In the illustrative two-row design $(1,4,4,1),(1,1,1,0)$ the rank is two. Independently vary each of $R,W,P$ over zero and one and the rank becomes four. Subtract the all-zero input row from the three single-change rows to obtain the coordinate directions. With exact thresholds, the coefficients are then unique. [The check](check.py) verifies both ranks and the example.

**Limits.** With finite prices each yes gives a strict lower bound on the threshold and each no an upper bound. Report coefficient ranges rather than pretending to observe an exact switch. Nonnegative prices cannot locate a negative threshold without a subsidy. A refusal that blocks the action categorically may fit a large penalty over the observed range. Strategic compliance can mimic any finite pattern. Full rank in this model supports identification of its coefficients, never an unrestricted conclusion about subjective concern.

## Reproduce

From the repository root with Python 3.10+ and Node 20+:

```sh
python3 notes/review/check.py
(cd experiments/concern && node test.js && python3 check.py)
```

The first script independently checks timing, all primary boundary checkpoints after the cut and the illustrative ranks. It reads stored actions and probes. The original suite regenerates the data and independently checks the threshold decisions. No original trial or score has been changed.
