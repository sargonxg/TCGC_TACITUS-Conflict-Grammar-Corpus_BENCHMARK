# TACITUS Diplomatic Reasoning — development seed

This is a source-linked review seed of 24 AI-proposed annotations across eight real GOV.UK document groups reused from [TACITUS Civic Benchmark](https://huggingface.co/datasets/Giuliocc/tacitus-civic-benchmark), not new independent evidence. Seven groups concern government/civic processes and one diplomacy (Lebanon). All cases are ineligible for training and gold evaluation; the existing civic pilot is not an independent test for these derived cases. The exact Unicode code-point evidence offsets were checked when creating the seed. Original source URLs, publisher, date, attribution and hashes are preserved. Contains public sector information licensed under [OGL 3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/); source exclusions apply.

## Annotation protocol
Two blinded independent reviewers label each proposition and select evidence spans, answer the question, supply rationale, and indicate ambiguity. Preserve individual judgments and adjudicate disagreement before any gold admission. Separate intent, request, normative claim, support, reported completed action, commitment, projection, constraint, condition, and unknown. Never infer bindingness, motive or implementation from silence. Report macro-F1 by class, exact span F1, abstention and calibration, with document-level uncertainty. Freeze train/dev/test by document, event, source family and time; no tuning on held-out cases.

## Roadmap: 90-day target (not actual counts)
- Audit all 19 datasets: actual counts, provenance, rights, duplication, missing text, split leakage, human review status and reproducible metrics. Preserve existing artifacts.
- 5,000 diplomatic reasoning cases from UN speeches, 10,000 conflict grammar annotations, 50,000 source-linked UN records, 3,000 peace agreement cases with permissions, 2,000 matched narrative dossiers and 10,000 human survey aggregate observations.
- 1,000 independently adjudicated difficult cases before claiming flagship benchmark validity; 1,000 Atlas relevance judgments; two independent reviewers and documented adjudication. No simulated human labels.
- DOXA matched coverage: label materiality, comparability, timing, availability and non-bias explanations; preserve rights. Wind Tunnel: hold out whole survey waves, countries and question families; score against real human aggregate responses and simple baselines.
- Integrate TACITUS ontology, Source Lab, DOXA, Wind Tunnel; evaluate structured context against raw LLM baselines on the same frozen cases. Report cost, accuracy, calibration and errors separately.
- Publish manifests, cards, versioned splits, baseline code, rights notices, evaluation Space, and replication paper after gates pass.

## Source acquisition registry
| Source | Status | Use |
|---|---|---|
| [UN General Debate Corpus v14](https://doi.org/10.7910/DVN/0TJX8Y) | CC0 declared; planned pinned import | positions, modality, temporal reasoning |
| [UNGA Resolutions Text v1](https://doi.org/10.7910/DVN/WSWMMP) | file-level rights review before import | normative/operative clauses and references |
| [PA-X v10](https://www.peaceagreements.org/downloads/) | reference-only pending rights; no substantial republication | conditions, implementation |
| [POLECAT documentation](https://doi.org/10.7910/DVN/LMFPIP) | verify data release terms separately | event ontology |
| [UN Digital Library](https://ask.un.org/faq/432839) | source-specific rights review | votes, documents, statements |

External bulk imports have not run. Start with fetch_dataverse.py after reviewing the pinned release manifest. The Hugging Face institutional dataset write was rejected by the connector; this GitHub directory is the staging source of truth.
