# MusicTax · Can another listener inherit a distinction?

## Ledger audit

[Snapshot](https://github.com/bjoern-janson/musictaxonomy/blob/699bb43bb857e4395dd3cd7ba079b01c8955f407/examples/second_parse.json) · [Aggregate counts](ledger.json) · [Existing evaluation plan](https://github.com/bjoern-janson/musictaxonomy/blob/699bb43bb857e4395dd3cd7ba079b01c8955f407/docs/PROSPECTIVE_EVALUATION.md)

There are 573 records and 513 approved placements at this snapshot. Of 507 approvals with both playlist fields populated, 120 have different initial and final destinations. Of those 120, 47 have a nonempty listener_evidence field and 15 have an initial ranked list. These fields are incomplete. A move can reflect a category split, a new option or an assistant revision. A difference alone is not a listener correction.

| Playlist provenance on approved records | Both fields present | Different |
|---|---:|---:|
| explicit_user | 68 | 54 |
| implicit_approval | 383 | 36 |
| Other provenance | 56 | 30 |

Explicit judgments concentrate among changed decisions. Treating every unchallenged suggestion as independent ground truth would reward imitation of previous classifiers. A model's own mistaken guess in The Mirror differs from a human supplying a reason, such as a transition that belongs with the following recording. A test of correction histories must keep these apart.

To repeat, use the exact ledger at the snapshot above. The checker verifies its Git blob ID before extracting aggregate counts. No audio or individual ledger rows are stored here.

```sh
python3 ledger.py /path/to/second_parse.json | diff ledger.json -
```

## Prospective extension · unrun

Keep MusicTax's existing comparison intact. Add a separate paired study with fresh isolated sessions. Freeze a common training snapshot, artist and recording-family exclusions, audio access, model version, context budget and response format. Use a chronological pilot of 20 new families, one recording per family. No previously classified mixes, derivative versions or known targets. Save a listener's choice before revealing predictions. If unavailable, record missing adjudication. Keep new-category requests separate.

1. Give one condition anonymous categories and the same approved examples as every other condition. Remove names, definitions, rationales, file ordering clues, earlier answers and neighboring records that leak decisions. Keep a private codebook for scoring.
2. Add verified prior rejected alternatives for those same examples in the second condition. Avoid treating a change of destination as rejection without evidence.
3. Add the listener's own explanations in the third. Keep assistant rationalizations out. Compare with a control that permutes explanations among corrections within destination, matching length and case mix where possible. If there are too few matched records, report the limitation.
4. Keep a names-and-definitions baseline. Evaluate an unconstrained vocabulary separately by whether pairs of tracks are grouped together, allowing different counts and names. Never select a mapping using held-out answers.

Primary outcome is paired top-choice agreement with the listener on adjudicated cases. Report abstentions, coverage, label changes, confidence and listening access. A small pilot is descriptive. Separately test sequencing by holding a recording fixed and changing its predecessor, counterbalancing order. That asks whether context changes its function. None of these tasks identifies shared subjective experience. To measure whether showing predictions changes the listener's own judgment, a separate randomized disclosure study is needed.
