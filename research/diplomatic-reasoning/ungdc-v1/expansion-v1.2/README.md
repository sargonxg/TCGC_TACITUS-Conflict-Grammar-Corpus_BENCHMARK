# UNGDC v1.2 — expanding diplomatic entailment research

Actual local release: 147 provisional contrast judgments from 49 distinct authentic UN General Debate speeches (49 per label), 27 controlled diagnostic cases in nine overlapping source groups (18 fictional edits). All 49 exact source hashes and spans checked, no independent review or training admission. Public subset: eight source-linked groups / 24 claims at [Hugging Face](https://huggingface.co/datasets/tacitusme/ungdc-diplomatic-reasoning). Full local package supplied separately; it contains source excerpts, all proposals, generation/validation scripts, baseline code, and receipts. This repository contains the public index, receipt and research plan, not the complete bundle.

## Executed diagnostic
5-fold GroupKFold by speech, TF-IDF word 1–2 grams and logistic regression: claim-only 74.15%, excerpt+claim 57.14%, excerpt-only 33.33%. Small purposive sample: evidence of annotation artifacts, not independent model evaluation. Keep this batch quarantined. Identical hypotheses across three controlled evidence variants constrain deterministic claim-only accuracy to 1/3, but synthetic edits require review and may introduce premise artifacts.

## Executed leakage screen
6,000 v1.1 review excerpts, 8,993,125 cross-partition pairs, NFKC/casefold word-trigram TF-IDF cosine >=0.80: zero flagged pairs; positive control passed. Not full-document, semantic or cross-corpus clearance.

## Review gates and research objective
Expand source-grounded political reasoning by shared hypotheses across authentic independent documents, hard negatives matched by actor/time/topic, independent review, explicit source attribution and calibrated abstention. Test claim-only, premise-only and structured-context baselines. No model gain claim without a frozen independent test and controlled fine-tuning. Preserve original sources and CC0 dedication (upstream UNGDC V14, DOI https://doi.org/10.7910/DVN/0TJX8Y; cite Jankin, Baturo & Dasandi 2025 and Baturo, Dasandi & Mikhaylov 2017). No historical attribution of synthetic edits. No paid compute or training release authorized.
