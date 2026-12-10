# TACITUS research portfolio v2.2 — independent reproduction

Scope: the two complete, previously generated diagnostic corpora published to the Hub in this release. They are not new human annotations or approved training data.

## Reproduce locally
Requires Node.js 20+ (no npm dependencies). From a clone of the repository, run:

```sh
node research/diplomatic-reasoning/release-v2.2/audit-release.mjs
node research/diplomatic-reasoning/contrast-v1/baseline.mjs research/diplomatic-reasoning/contrast-v1/part-01.jsonl research/diplomatic-reasoning/contrast-v1/part-02.jsonl research/diplomatic-reasoning/contrast-v1/part-03.jsonl research/diplomatic-reasoning/contrast-v1/part-04.jsonl
```

The first command checks nine pinned Git blobs, prints SHA-256 for each file, checks group sizes, unique IDs, exact Unicode spans, metadata answer equality and zero training/gold eligibility. To compare byte-for-byte with the immutable published Hub revisions, append `--hub` (requires internet). The second command reproduces six lexical baseline configurations. Neither command accesses model APIs or trains a model.

## Verify claims independently
- Contrast: [Hub dataset](https://huggingface.co/datasets/tacitusme/diplomatic-contrast-diagnostics), immutable revision 5f02387a6167de7d0fed80df69071e105d064358; all 1,200 rows present. Premise-only 100% grouped, 57% leave-one-family-out; joint 100% / 55.67%; claim-only 33.33% in both settings. These are lexical shortcut diagnostics, not political intelligence scores.
- Security Council: [Hub dataset](https://huggingface.co/datasets/tacitusme/security-council-vote-diagnostics), immutable revision ced888beb24f95e7417281f34d731eb11f51acb1; all 210 documents / 1,656 nested annotations present. All answers match imported metadata; not independently checked against official UN records.
- All nine shard contents were compared directly through connected GitHub and Hub tools. Both dataset viewers returned complete splits (1,200 and 210 rows), pending=0, failed=0. The published source revision is 68ddaa480d471d2f843567ad77d17425967b0f5d.
- The UNGDC complete archive and main 500-group index are still not uploaded. Prior UNGDC public pointers can be reconstructed using the v2.1 CLI with the pinned source archive.

## Scientific gates
Fictional templates require leave-family-out testing and authentic independent evaluation. Vote metadata require official UN verification, meeting-group partitioning, adopted counterparts and historical identity review. Do not infer underlying motives, actual policy change, or legal validity from a vote or text alone. Neither corpus is approved for training. Follow source-specific rights registry; do not apply one blanket license across the portfolio.

This release does not certify the upstream publisher's rights, external expert judgment, a private holdout, production deployment or model improvement. 
