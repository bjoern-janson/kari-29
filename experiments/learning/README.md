# Experiment 06 · Can learning itself evolve?

28 December 2026 · [Protocol](protocol.md) · [Primary runs](results.json) · [Exploratory extension](longer.json)

Experiment 05 let evolution change a predictor. Here we stop evolution before asking a predictor to learn something new. The test asks whether **two lineages independently acquire a working rule for storing and replacing answers**.

## A four-question world

Two graph links supply a cue numbered 0 to 3. Each cue has a one-bit answer that changes with the current answer key. Founders answer either always zero or always one and leave all four memory bits untouched. A mutation can change which bit a cue reads, whether that read is inverted, and which bits get overwritten when the correct answer arrives. The underlying graph never sees the learner.

Selection rewards correct predictions across 32 blocks of 16 observations. The key changes between blocks without warning. The learner sees the answer after predicting. Mutation can change its genome between evaluations. Its memory starts blank for each evaluation.

After selection, **freeze the genome**. Give the learner one demonstration of each cue under an unfamiliar key. Ask for all four answers without any more feedback. Repeat for every ordering, every starting memory including stale answers, and all eight unseen keys. One error in 12,288 predictions fails the strict test. These are exhaustive checks of a tiny task, not independent samples.

## Results

Each row has 128 pairs of opposite founders. The same mutation streams are reused across rows. The last row has uniform random cues, with structured answers like every other row.

| Cue source | Perfect individuals / 256 | Perfect pairs / 128 | Pairs ≥90% | Perfect individuals at 4,096 | Perfect pairs at 4,096 | Pairs ≥90% at 4,096 |
|---|---:|---:|---:|---:|---:|---:|
| odd | 8 | 0 | 4 | 34 | 9 | 64 |
| one | 2 | 0 | 3 | 8 | 1 | 40 |
| any | 8 | 0 | 2 | 69 | 22 | 49 |
| even | 3 | 0 | 7 | 32 | 7 | 58 |
| idle | 0 | 0 | 0 | 0 | 0 | 0 |
| random | 6 | 0 | 4 | 42 | 12 | 45 |

**The primary test failed.** At 512 proposals, 27 of 1,536 selected lineages passed individually and no pair passed together. The paired success count had to exceed both control counts in an environment, with a majority required for frequent recurrence. No environment met either criterion. Neither drift nor fixed-key selection produced a single perfect individual at either budget.

**Exploratory follow-up.** We continued the same mutation sequences to 4,096 proposals after seeing the primary outcome. Perfect individuals rose to 185 and perfect pairs to 51. Even the strongest row reached only 22/128. Under idle, the two frames simply exchange places so no training stream presents all four cues. The random row shows that complicated graph dynamics are unnecessary when the experimenter supplies changing answers.

## What did the learners discover?

Every perfect genome implements the same rule after renaming bits and reversing polarities. Store each cue's latest answer separately. Blocking writes drops each perfect score to 50%. Complementing all feedback drops it to zero. Under any, seed 6, both longer-run genomes pass despite different physical storage layouts.

There is a structural reason for agreement. Each pair of cues can have equal or unequal answers across held keys, so they cannot share a read bit with fixed polarity. All four bits must be used. Because any cue can be presented last, it must set its own answer and leave the other three intact. For a fixed demonstrated answer the other three answers each vary, so a constant overwrite of any of them would fail. **The test forces the successful strategy within this architecture.** Frequency of finding it is informative. Agreement among perfect solutions is built in.

**More search also lost skills.** Of the 27 early winners, 17 stayed perfect and 10 lost perfection. Six of those ten improved their training scores and four tied. For example, odd seed 7, founder zero, rose from 435 to 438 correct during training while falling from 12,288 to 11,904 on the exam. Selection can reward exploiting the training sequence at the expense of reliable overwriting.

This experiment supplies memory, instructions, feedback, mutation, selection and a narrow task family. It demonstrates acquisition of new associations within one lifetime. It leaves the origin of those ingredients and general learning open.

## Reproduction

From the repository root with Node 20+ and Python 3.10+.

```sh
cd experiments/learning
node test.js          # regenerate the primary trials and check winners
node test.js --long   # also regenerate the extended trials
python3 check.py      # independently count last writers for every saved genome
node compare.js       # show which early winners regressed
```

To regenerate the files, run `node run.js > results.json` then `node longer.js > longer.json`. Each row stores the seed ID and two [hex genome, correct count] tuples per arm, ordered by founder. The first four bytes each hold a three-bit read instruction. The remaining eight hold write masks and values indexed by cue then answer. The first 512 proposals are a prefix of each longer walk. Drift always accepts mutations. Fixed selects with unchanging key 6. Both use the same proposals as the changing-key arm.
