# TACITUS Research Data Lab — 100-point acceptance plan (v2.2)

Scope: UNGDC and its integration with the wider TACITUS research portfolio. Supersedes neither old release receipts nor the original 50-point plan. PASS = evidenced in this iteration; OPEN = not closed here; BLOCKED = external access or human/budget authorization required. Some OPEN items already have partial work. Workstreams are responsibilities, not independently spawned agents. P0 = scientific/release prerequisites; P1 = engineering/product/model execution. 25/100 checks passed cumulatively; 9 blocked; 66 open. One additional criterion closed in v2.2. Never promote provisional labels solely to meet volume targets.

| # | Workstream | Priority | Acceptance criterion | Status |
|---:|---|---|---|---|
| 1 | Release integrity | P0 | Inventory all nine historical archives | PASS |
| 2 | Release integrity | P0 | Recheck ZIP CRC on all nine archives | PASS |
| 3 | Release integrity | P0 | Verify all 110 historical checksum-manifest entries | PASS |
| 4 | Release integrity | P0 | Pin original archive SHA-256 and reject mismatch | PASS |
| 5 | Release integrity | P0 | Reproduce v1.9 diagnostic bytes in normal and optimized Python | PASS |
| 6 | Release integrity | P0 | Reproduce v1.9 scope-control bytes in normal and optimized Python | PASS |
| 7 | Release integrity | P0 | Publish complete 40-row scope pilot on Hub | PASS |
| 8 | Release integrity | P0 | Read back Hub rows and check count, identities and quarantine | PASS |
| 9 | Release integrity | P0 | Upload full corpus and 2,000-row diagnostic to immutable Hub revision | BLOCKED |
| 10 | Release integrity | P0 | Download remote full release and verify SHA-256 and dataset viewer | BLOCKED |
| 11 | Source acquisition and rights | P0 | Confirm official Dataverse V14 checksums for three input files | BLOCKED |
| 12 | Source acquisition and rights | P0 | Verify official source revision and license metadata in acquisition receipt | OPEN |
| 13 | Source acquisition and rights | P0 | Build resumable checksum-pinned downloader | OPEN |
| 14 | Source acquisition and rights | P0 | Implement bounded safe tar member parser with size limits | PASS |
| 15 | Source acquisition and rights | P0 | Publish canonical speech catalog and 80-session metadata | OPEN |
| 16 | Source acquisition and rights | P0 | Test deterministic compression with fixed gzip header | PASS |
| 17 | Source acquisition and rights | P0 | Register license and attribution per corpus and source field | OPEN |
| 18 | Source acquisition and rights | P0 | Add UN resolution sources after rights and version review | OPEN |
| 19 | Source acquisition and rights | P0 | Add treaty/peace agreement link-only sources when republication is restricted | OPEN |
| 20 | Source acquisition and rights | P0 | Automate source-change detection without silently replacing snapshots | OPEN |
| 21 | Historical entities and document quality | P0 | Reconcile 31 candidate code joins with primary records | OPEN |
| 22 | Historical entities and document quality | P0 | Verify seven equivalent speaker-row groups | OPEN |
| 23 | Historical entities and document quality | P0 | Adjudicate ten conflicting metadata groups | OPEN |
| 24 | Historical entities and document quality | P0 | Investigate 47 unresolved speaker records | OPEN |
| 25 | Historical entities and document quality | P0 | Map historical political entities with valid-from/to dates | OPEN |
| 26 | Historical entities and document quality | P0 | Separate state succession from UN membership continuity | OPEN |
| 27 | Historical entities and document quality | P0 | Record exact speaker role and uncertainty | OPEN |
| 28 | Historical entities and document quality | P0 | Audit country/session coverage and missingness | PASS |
| 29 | Historical entities and document quality | P0 | Stratify quality by written transcript, OCR, translation, and audio method | OPEN |
| 30 | Historical entities and document quality | P0 | Compare 2024–25 sample with official multilingual source records | OPEN |
| 31 | Evidence and evaluation controls | P0 | Generate 500 disjoint invariant-question coverage groups | PASS |
| 32 | Evidence and evaluation controls | P0 | Generate four authentic excerpt conditions per group, 2,000 rows | PASS |
| 33 | Evidence and evaluation controls | P0 | Balance coverage labels at 500 each | PASS |
| 34 | Evidence and evaluation controls | P0 | Keep two requested quotes and document identities fixed within group | PASS |
| 35 | Evidence and evaluation controls | P0 | Match supplied excerpt lengths across conditions | PASS |
| 36 | Evidence and evaluation controls | P0 | Verify all 4,080 evidence references directly against original archive | PASS |
| 37 | Evidence and evaluation controls | P0 | Reject altered quotation under optimized Python | PASS |
| 38 | Evidence and evaluation controls | P0 | Reject altered coverage label under optimized Python | PASS |
| 39 | Evidence and evaluation controls | P0 | Verify exact-membership oracle and 25% invariant-input ceiling | PASS |
| 40 | Evidence and evaluation controls | P0 | Run position-only, offset-only, lexical and claim-only leakage baselines with grouped holdouts | PASS |
| 41 | Scientific annotation | P0 | Construct 20 positive and 20 non-established scope proposals from v1.8 | PASS |
| 42 | Scientific annotation | P0 | Freeze explicit entailment versus real-world truth definitions | PASS |
| 43 | Scientific annotation | P0 | Build 200 balanced cross-document pilot groups including hard contradictions | OPEN |
| 44 | Scientific annotation | P0 | Build 500 double-reviewed actor/target/modality cases | BLOCKED |
| 45 | Scientific annotation | P0 | Add 1,000 implicit claims and uncued negative cases | OPEN |
| 46 | Scientific annotation | P0 | Create 1,000 commitment-versus-implementation pairs | OPEN |
| 47 | Scientific annotation | P0 | Create 1,000 institutional competence and legal-force cases | OPEN |
| 48 | Scientific annotation | P0 | Create 1,000 temporal and attribution hard negatives | OPEN |
| 49 | Scientific annotation | P0 | Build 5,000 cross-document synthesis proposals with citation sets | OPEN |
| 50 | Scientific annotation | P0 | Use active learning and error sampling to expand to 40,000 tasks only after quality gates | OPEN |
| 51 | Leakage, reviewer governance and reproducibility | P0 | Deduplicate source families across all TACITUS corpora | OPEN |
| 52 | Leakage, reviewer governance and reproducibility | P0 | Run full-document exact and approximate lexical overlap screens with measured recall | OPEN |
| 53 | Leakage, reviewer governance and reproducibility | P0 | Audit paraphrase and translation overlap with independent retrieval | OPEN |
| 54 | Leakage, reviewer governance and reproducibility | P0 | Group splits by event, document, source family and country-time as appropriate | OPEN |
| 55 | Leakage, reviewer governance and reproducibility | P0 | Keep 2024–25 method-shift reserve isolated | OPEN |
| 56 | Leakage, reviewer governance and reproducibility | P0 | Build anonymized reviewer packets with no answer leakage | OPEN |
| 57 | Leakage, reviewer governance and reproducibility | P0 | Authenticate two independent human reviewers and separate adjudicator | BLOCKED |
| 58 | Leakage, reviewer governance and reproducibility | P0 | Measure agreement and adjudicate ambiguous cases | BLOCKED |
| 59 | Leakage, reviewer governance and reproducibility | P0 | Freeze private independent evaluation and document version hash | BLOCKED |
| 60 | Leakage, reviewer governance and reproducibility | P0 | Enforce verified source hashes, review and rights gates at export | OPEN |
| 61 | Software architecture and CI | P1 | Consolidate versioned scripts into one maintained package | OPEN |
| 62 | Software architecture and CI | P1 | Define canonical versioned evidence and annotation JSON Schemas | OPEN |
| 63 | Software architecture and CI | P1 | Add stable migration scripts with round-trip tests | PASS |
| 64 | Software architecture and CI | P1 | Add typed interfaces and mypy coverage for research code | OPEN |
| 65 | Software architecture and CI | P1 | Add property tests for Unicode offsets, hashes and boundaries | OPEN |
| 66 | Software architecture and CI | P1 | Integrate v1.9 builders and tests into hosted CI | OPEN |
| 67 | Software architecture and CI | P1 | Run full green CI on Linux, Windows, macOS and supported Python versions | OPEN |
| 68 | Software architecture and CI | P1 | Pin transitive dependencies and CI action revisions; generate SBOM | OPEN |
| 69 | Software architecture and CI | P1 | Benchmark memory and latency for full-corpus rebuild | OPEN |
| 70 | Software architecture and CI | P1 | Package reproducible CLI and versioned release artifacts | OPEN |
| 71 | Retrieval and knowledge graph | P1 | Benchmark paraphrase and topic search against reviewed relevance labels | OPEN |
| 72 | Retrieval and knowledge graph | P1 | Add local BM25 and dense retrieval comparison | OPEN |
| 73 | Retrieval and knowledge graph | P1 | Evaluate hybrid fusion and reranking on identical held-out queries | OPEN |
| 74 | Retrieval and knowledge graph | P1 | Add exact quote search and span recovery for normalized matches | OPEN |
| 75 | Retrieval and knowledge graph | P1 | Support multi-document evidence packs with uncertainty markers | OPEN |
| 76 | Retrieval and knowledge graph | P1 | Define actor-claim-interest-constraint-event graph mapping | OPEN |
| 77 | Retrieval and knowledge graph | P1 | Implement source-linked claim nodes and temporal edges | OPEN |
| 78 | Retrieval and knowledge graph | P1 | Preserve historical identities and source-level contradictions | OPEN |
| 79 | Retrieval and knowledge graph | P1 | Export graph records with stable IDs and provenance checks | OPEN |
| 80 | Retrieval and knowledge graph | P1 | Test graph-backed retrieval against text-only retrieval | OPEN |
| 81 | Model development and measurement | P1 | Choose small open-weight base models with compatible licenses | OPEN |
| 82 | Model development and measurement | P1 | Freeze benchmark and define metrics before training | OPEN |
| 83 | Model development and measurement | P1 | Establish zero-shot, lexical and retrieval baselines | OPEN |
| 84 | Model development and measurement | P1 | Implement training export with source and authorization manifest | OPEN |
| 85 | Model development and measurement | P1 | Run authorized small adapter training on independently approved examples | BLOCKED |
| 86 | Model development and measurement | P1 | Compare general fine-tune, TACITUS fine-tune, structured context and combined variants | BLOCKED |
| 87 | Model development and measurement | P1 | Measure citation precision, evidence recall, macro-F1 and calibration | OPEN |
| 88 | Model development and measurement | P1 | Run task/corpus ablations, subgroup slices and bootstrap intervals | OPEN |
| 89 | Model development and measurement | P1 | Audit harmful overconfidence and evidence-free answers | OPEN |
| 90 | Model development and measurement | P1 | Publish model cards, reproducible configs and measured trade-offs | OPEN |
| 91 | Production integration and operations | P1 | Define versioned evidence API contract for Dialectica and DOXA | OPEN |
| 92 | Production integration and operations | P1 | Create typed clients and local integration fixtures | OPEN |
| 93 | Production integration and operations | P1 | Integrate with TACITUS cognitive analysis and conflict grammar pipeline | OPEN |
| 94 | Production integration and operations | P1 | Add authenticated access and rate limits before public deployment | OPEN |
| 95 | Production integration and operations | P1 | Implement resource limits and security regression tests | OPEN |
| 96 | Production integration and operations | P1 | Run production-representative load tests with explicit latency targets | OPEN |
| 97 | Production integration and operations | P1 | Add trace IDs, privacy-preserving metrics and error reporting | OPEN |
| 98 | Production integration and operations | P1 | Implement immutable release deployment and rollback drill | OPEN |
| 99 | Production integration and operations | P1 | Publish research documentation and independent audit instructions | PASS |
| 100 | Production integration and operations | P1 | Schedule recurring acceptance review and close only verified criteria | OPEN |

## Delivery sequence
First close publication and data lineage; then balanced authentic semantic pilot and reviewer agreement; then model/retrieval evaluation; finally production integration and rollback. Targets: 40,000 proposed substantive tasks, 500 independently double-reviewed pilot cases, 2,000 private independently adjudicated test cases, then scale training only if ablations show benefit. No paid model training without authorization. Existing daily TACITUS Research Data Lab can use this backlog; no additional automation created.

## v2.0 acceptance evidence
- #16: fixed gzip mtime=0, same-environment byte equality, decompression round trip for both repaired cohorts.
- #28: all 80 session aggregates and 200 source-code profiles independently reconciled to 11,141 local catalog records; missingness counts 78 missing, 17 ambiguous, 11,046 unique.
- #40: five-fold grouped position, offset, offset modulo, length, quotation-only and excerpt-only baselines executed. Original grid shortcut 99.1%; repaired rule 24.7%; residual excerpt-only 36.45%. Completion means diagnostics run, not all shortcuts cleared.
- #42: development textual-entailment and truth-scope protocol frozen in ANNOTATION_PROTOCOL.md. Independent validation remains blocked.
- #62/#63: partial only: strict diagnostic input JSON Schema and local projection validation (2,084 records, 9 normal and optimized tests), not portfolio-wide canonical schemas/migrations.
- #9/#10 remain blocked: published 21 reconstructible cue-matched groups, not full text corpus; #11 publisher manifest still unverified. No model training or expert adjudication.

## v2.1 acceptance evidence
- #14: hash-pinned archive reader never extracts paths to disk; rejects traversal, links, duplicate paths, count/size violations and mismatched identities. Full pinned archive read and adversarial fixtures passed. Limits apply to this known archive, not arbitrary untrusted archive sandboxing.
- #63: stable migration from existing v2.0 coverage records to portable source pointers and back: all 2,084 inputs and labels match by group/label, both cohorts byte-identical in normal and optimized execution. This closes the migration criterion for the current coverage diagnostic only; future schemas need their own migrations.
- #54/#62/#66/#67/#70: partial progress; shared group splitting, pointer/input schemas, seven hosted fixtures on six OS/Python combinations, and verified local CLI package. Portfolio-wide event grouping, canonical schemas and all-code cross-platform CI not yet closed. No new gold or training records.

## v2.2 acceptance evidence and dependency review
- #99 PASS: published independent reproduction instructions, dependency-free Node audit CLI and executable six-configuration lexical baseline reproducer. See [README](README.md), [audit-release.mjs](audit-release.mjs) and [rights-registry.json](rights-registry.json). Scope: current diplomatic diagnostic releases, not certification of every TACITUS product.
- #9/#10 still BLOCKED for UNGDC full speech corpus and 500-group index; however two complete previously generated corpora now published and verified: diplomatic-contrast-diagnostics (1,200 rows) and security-council-vote-diagnostics (210 document records, 1,656 nested QA). All nine shard contents match pinned GitHub originals, both Hub viewers complete with zero failed/pending entries. This removes a separate portfolio publication gap, not the UNGDC blocker.
- #17 partial: field-specific rights registry for the three diplomatic diagnostic families; broader DOXA, Wind Tunnel and other dataset rights not audited here.
- #18 partial: complete veto metadata publication and upstream license-card confirmation; official UN record verification and adopted counterparts remain open.
- #40 and #83 additional evidence: six measured lexical configurations, 100% grouped premise-only vs 57% leave-family-out. Claim-only 33.33% in both. No zero-shot model run, no independent semantic evaluation, no paid compute.
- #66/#67 partial: new Node audit workflow added; no portfolio-wide CI completion claimed. See [workflow run](https://github.com/sargonxg/TCGC_TACITUS-Conflict-Grammar-Corpus_BENCHMARK/actions/runs/48631856145).
- #100 still OPEN: existing daily research task could not be retrieved in this session; no duplicate automation or schedule change made.

### Next execution order (P0)
1. Obtain authenticated full UNGDC transfer and publisher checksum access (#9–#13, #15).
2. Verify Security Council metadata against official meeting records; add adopted source metadata with independent review (#18).
3. Build balanced real-document semantic comparisons, commitment/implementation and legal-force cases (#43–#49), not more template variants for their own sake.
4. Build authenticated independent review and private evaluation processes (#44, #57–#60).
5. Consolidate the evidence schema, graph export and typed client (#61–#65, #75–#79, #91–#93).
6. Evaluate open-weight baselines only under source rights and approved compute constraints (#81–#89).
