# TACITUS Diplomatic Reasoning — development seed

This is a source-linked review seed of 24 AI-proposed annotations across eight real GOV.UK document groups reused from [TACITUS Civic Benchmark](https://huggingface.co/datasets/Giuliocc/tacitus-civic-benchmark), not new independent evidence. Seven groups concern government/civic processes and one diplomacy (Lebanon). All cases are ineligible for training and gold evaluation; the existing civic pilot is not an independent test for these derived cases. The exact Unicode code-point evidence offsets were checked when creating the seed. Original source URLs, publisher, date, attribution and hashes are preserved. Contains public sector information licensed under [OGL 3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/); source exclusions apply.

## Expansion status — 9 December 2026

**New authentic corpus:** [UNGDC v1](ungdc-v1/) — full 11,141-speech CC0 V14 local build, 25,924 exact-span lexical review candidates, 24 model-proposed semantic judgments; structural audit passed. [Hugging Face staging](https://huggingface.co/datasets/tacitusme/ungdc-diplomatic-reasoning) contains reproduction code and documentation, not yet the complete data. Zero training-admitted records.

This is an expanding development program, not a finished validated benchmark. The original 24 source-linked review cases remain quarantined.

| Release | Actual size | Intended capability | Admission |
|---|---:|---|---|
| [Contrast suite v1](contrast-v1/) | 1,200 fictional cases; 400 contrast groups, 20 template families | modality, conditionality, attribution, evidence entailment and abstention | diagnostic only, pending independent review |
| [UNSC voting QA v1](unsc-votes-v1/) | 210 upstream records; 1,656 deterministic metadata QA annotations; 191 meeting groups | retrieval, vote attribution, dates and evidence-grounded QA | quarantine; official record verification pending |

Neither release has independently reviewed gold labels or training-admitted rows. The two suites contain 2,856 new annotations, not 2,856 independent political documents. No fine-tuning or performance improvement is claimed.

## Simulated multidisciplinary review and release gates

These are internal critical-review perspectives, not actual professors' reviews or endorsements.

| Review perspective | Main criticism | Release gate / mitigation |
|---|---|---|
| NLP / evaluation | Template leakage and shortcuts inflate scores | Equal label per identical hypothesis, exact-span checks implemented; require claim-only and premise-only baselines, whole template/topic holdouts, independent authentic test |
| Political science | Vote is not preference; speech is not commitment | Scope labels to explicit source text or metadata; do not infer motives or compliance; require codebook, double annotation and contested cases |
| International law | Operative language does not establish binding force without instrument context | Require instrument type, adoption status, operative paragraph, legal context; abstain where not established |
| Data engineering | Unpinned viewer, duplicate events, rights and missing fields | Record observed upstream head, group by meeting/date, field validation, counts and source links implemented; require pinned parquet reproduction and cross-dataset near-duplicate audit |
| Applied ML | More rows do not prove better models | Freeze authentic expert test, compare unchanged baseline and data-ablation variants; use identical budget, macro-F1, contrast consistency, selective risk, calibration, latency, cost and group bootstrap intervals |
| Research ethics | Model labels may reproduce framing bias | Separate model proposals, deterministic labels and human gold; record individual judgments and adjudication; report coverage and uncertainty by region/language |

Methods: [CheckList](https://aclanthology.org/2020.acl-main.442/), [Contrast Sets](https://aclanthology.org/2020.findings-emnlp.117/), [FEVER](https://aclanthology.org/N18-1074/), [Datasheets for Datasets](https://doi.org/10.1145/3458723). Authentic expansion priority: [UNGDC v14](https://doi.org/10.7910/DVN/0TJX8Y), then adopted Security Council records to balance the veto-only slice, official vote cross-checks, source-specific rights clearance and real document-level reasoning. Do not train on quarantine. No external endorsement or benchmark score is claimed.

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
