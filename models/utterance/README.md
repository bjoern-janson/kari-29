# Utterance · A first model for inventing language

[Utterance v0.5 · The Mirror](v05/README.md) tests simultaneous learning with private views and includes a MusicTax ledger audit.
[Utterance v0.4 · The stranger without a name](v04/README.md) removes partner identities and tests anonymous adaptation.
[Utterance v0.3 · Babel](v03/README.md) tests stranger adaptation and partner memory.
[Utterance v0.2 · Before language](v02/README.md) tests communication without the shared transformation class.
Two agents must tell each other how to change a scene. They see the same four lamps through different private wiring and polarity. They can demonstrate a change in a jointly observed scene. They start without shared words or a translation between their displays.

Run with Python 3.12 and no packages.

```sh
python3 speak.py
python3 speak.py 0110 bona tesu
python3 run.py > /tmp/utterance.json
python3 dialect.py > /tmp/dialect.json
python3 check.py
```

## The first conversation

In seed zero A coined **tesu**. B coined **bone**. Together these two changes can express all 384 possible rearrangements and independent inversions. The agents learned each other's order in two more lessons. On B's display, starting from 0000, A's message *tesu bone* gives 1011 and *bone tesu* gives 1101. In a later compression task, A defined **bona** as *bone tesu bone*. The meaning holds across all 16 starting scenes.

## What was supplied

The model is symbolic. I supplied the 384 candidate transformations in local coordinates, an inventory of possible sounds, turn taking, shared attention, a reliable demonstration channel, and the idea that sentences apply transformations in one of two orders. Each speaker's order is randomly fixed. Each listener infers it. The model learns the lexicon, conventions for interpretation, and a useful abbreviation. It does not discover the category of verbs or the idea of composition. The spellings are random labels and have no intended English meaning.

[model.py](model.py) chooses examples that minimize the largest surviving set of readings. The speaker sees effects on requested scenes and selects the unique consistent transformation. Breadth-first search finds a shortest utterance for each expressible effect. If no utterance exists, the speaker coins a word. The listener asks for examples on its own display to identify a new meaning or disambiguate word order. The arena supplies effects, never an action ID. The empty message means identity. Planning can enumerate the full space, a substantial built-in advantage.

## First test

[Protocol](protocol.md) · [Arena](run.py) · [Seed-zero transcript and all scores](results.json) · [Checks](check.py)

Across 32 seeds the agents coined 2–4 words, median 3. Teaching took 4–9 lessons. The median costs were 15 speaker observations and 11 listener demonstrations. Testing began only after full coverage and agreement on order. The exact score is expected given these assumptions. Every test meaning was omitted from the lesson sequence but available in the prior and the completed planning table.

| Interpretation | Exact directional meanings out of 24,228 |
|---|---:|
| Learned | 24,228 |
| Reverse each phrase | 3,320 |
| Rotate dictionary labels by one | 146 |
| Allow at most one word, including silence | 64 |

A meaning passes only if all 16 scene outputs match. These are exhaustive checks within each held-out set, with repeated meanings across seeds. The single-word baseline counts expressibility. It abstains on longer phrases.

The exception test swaps scenes 0 and 1 while leaving every other scene unchanged. Three probes lead to a confident identity guess and two wrong outputs. The learned language has no way to express this exception. Recognizing when its assumptions fail remains open.

## Follow-up · Do repeated conversations change the vocabulary?

[dialect.py](dialect.py) samples 64 messages from eight previously untrained meanings. A selects one recurring contiguous phrase of length 2–5 by estimated nonoverlapping savings, charging 12 units plus the definition length. B interprets the definition with the existing language. Both replan. Future traffic consists of 64 fresh draws from the same eight meanings. A control defines a uniformly selected distinct observed phrase of matching length. Both pay the same fee.

| Cost across 32 runs | Future words | Teaching | Total |
|---|---:|---:|---:|
| Original | 12,527 | 0 | 12,527 |
| Random abbreviation | 9,702 | 484 | 10,186 |
| Learned abbreviation | 8,978 | 484 | 9,462 |

The learned choice beat the random control in 21 runs and saved 24.5% overall versus the original. On all other held-out meanings the word count fell from 72,783 to 55,137 before fees. At a prohibitive fee no word was coined. Costs measure communication alone. The extra computation for replanning is unpriced. [All follow-up runs](dialect.json)

The next harder test would remove the shared transformation class and require the agents to discover which operations can be composed from experience.
