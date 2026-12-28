# Experiment 06 · Frozen design · 28 December 2026

Can selection repeatedly produce an update rule that acquires new cue–answer
mappings within a lifetime? This is associative memory. We provide storage,
feedback, task boundaries for scoring, an instruction set and selection.
The graph is an external source of cues. It neither evolves agents nor
contains the feedback mechanism.

## Selection

Use the first 512 observations of links 0–1 and 0–2 as a two-bit cue
in each Experiment 05 eight-site start (128 seeds per law). Also use 128
independent uniform four-symbol streams. Match mutation proposals across
environments by seed and founder. An answer key is a four-bit number, one
bit per cue. Cycle through the eight even-popcount keys in ascending order
four times, 16 observations per key. No boundary signal or memory reset.
Score all 512 predictions before revealing their respective answers.

Two founders always answer 0 or always 1 and never write. Each cue has
a two-bit register address and a polarity bit for reading. Each cue and
revealed answer selects an instruction with a four-bit write mask and
four value bits. Unmasked bits survive. All 76 genome bits can mutate.
Each candidate starts with zero memory. Make 512 uniform single-bit
proposals per founder. Accept nondecreasing score. Compare accepting
everything (drift) and selecting on the same cues with a constant key 6.
Use final genomes only.

## Acquisition test

Freeze each genome. Cross all eight unseen odd-popcount keys with every
initial memory (16) and every order of four cues (24). Present each cue
and its correct answer once, then query all four without feedback. Require
all 12,288 predictions correct for a strict pass. Also report >=90%.
Repeat with writes blocked and with complemented feedback. Check that
a hand-wired four-slot learner passes. Count distinct cues in training.

Primary outcome per environment is the number of paired seeds where both
founders strictly pass. Call recurrence frequent only if a majority of 128
pairs pass and the count exceeds both controls. No advantage over either
control defeats evidence for selection there. Count all seeds, including
those missing cues. Compare successful genomes after renaming registers
and reversing their bit conventions. Distinguish equivalent storage from
genuinely different behavior. Do not extrapolate to general intelligence.
