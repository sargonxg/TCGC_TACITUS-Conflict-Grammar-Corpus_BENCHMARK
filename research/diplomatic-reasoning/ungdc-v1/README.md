# TACITUS UN General Debate Corpus v1 — expanding data program

**Full source transformation built and structurally audited in local staging on 9 December 2026. This GitHub directory records the methodology and receipts, not the complete compressed data.** 11,141 authentic speeches (1946–2025), 25,924 exact-span lexical review nominations across 12 cue families, 24 contextual model-proposed semantic judgments (subset of nominations), zero independent human reviews, zero training-admitted records. No measured model improvement yet.

## Source and rights

Jankin, Slava; Baturo, Alexander; Dasandi, Niheer, 2017, “United Nations General Debate Corpus 1946-2025”, https://doi.org/10.7910/DVN/0TJX8Y, Harvard Dataverse, V14. Upstream declares [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Keep attribution and citations per Dataverse Community Norms. Data fields and proposed annotations of the derived release are dedicated to CC0 to the extent TACITUS holds rights. This does not relicense unrelated code, OGL data or CC BY data; no UN endorsement or third-party marks are granted.

Also cite Jankin, S., Baturo, A., & Dasandi, N. (2025), *Words to unite nations: The complete United Nations General Debate Corpus, 1946–present*, Journal of Peace Research 62(4), 1339–1351, https://doi.org/10.1177/00223433241275335; Baturo, A., Dasandi, N., & Mikhaylov, S. (2017), *Understanding State Preferences With Text As Data: Introducing the UN General Debate Corpus*, Research & Politics, https://arxiv.org/abs/1707.02774.

## Method

Retain exact UTF-8 speech bytes decoded to Unicode, source path, SHA-256, country code as supplied, session and year. Join workbook exactly on country/session/year; no guessed aliases or speaker identities. 11,046 unique matches, 17 ambiguous and 78 missing; 54 workbook-only keys. 200 distinct filename codes (not necessarily 200 political entities). No byte-identical or empty speeches. Preserve 2024 mixed PDF/OCR/translation and 2025 audio transcription method flags. Temporal reservations: through 2018 historical pool; 2019–2021 development; 2022–2023 evaluation; 2024–2025 method-shift. These are not approved train/test splits.

Lexical cue candidates: at most one exact match per cue family per speech, hash-selected, with exact surrounding source excerpt and zero-based Unicode code-point offsets. These are nominations, not verified semantic labels. Contextual review of 24 examples includes negation, generic conditional claims, reported quotations, and public commitments that do not establish implementation. Source statements are attributed positions rather than proof of factual truth, behavior or legal obligation.

## Objective and expansion

TACITUS/DIALECTICA: actor, position, modality, commitments, requests, conditionality, temporal comparison, source-grounded retrieval and abstention. DOXA: quote attribution and discourse analysis. Target 5,000 contextual source-grounded proposals followed by 20,000 cross-source/contrastive tasks. Independently adjudicate a stratified sample, including no-cue and false-positive cases; freeze new private external evaluation; verify near-duplicates across corpora, rights, event and country holdouts before any training. Report agreement and uncertainty, lexical-only baseline, per-task performance and ablations. Public speeches are not a secret evaluation benchmark. See [receipt.json](receipt.json). Full package was supplied to the owner separately; upload to HF must be verified before announcing publication.
