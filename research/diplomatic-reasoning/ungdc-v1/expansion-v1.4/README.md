# TACITUS UNGDC v1.4 — engineering audit and 50-point plan

35 checks verified locally; 15 remaining. Scope is UNGDC pipeline only. No independent expert validation, fine-tuning, production integration or full dataset upload is claimed. Full local engineering package supplied to owner separately; this directory documents executed receipts and a boundary regression patch. Previous releases preserved.

| # | Workstream | Acceptance criterion | Status |
|---:|---|---|---|
| 1 | Release | Inventory four previous archives | PASS |
| 2 | Release | Check ZIP CRCs | PASS |
| 3 | Release | Verify v1.1 checksums | PASS |
| 4 | Release | Verify v1.2 checksums | PASS |
| 5 | Release | Verify v1.3 checksums | PASS |
| 6 | Data | Full speech hashes | PASS |
| 7 | Data | 25,924 source spans | PASS |
| 8 | Data | 24 semantic seed links | PASS |
| 9 | Data | v1.2 contrast/counterfactual structural audit | PASS |
| 10 | Data | v1.3 1,200 attribution records | PASS |
| 11 | Retrieval | Reproduce four misses | PASS |
| 12 | Retrieval | Identify clipped-word root cause | PASS |
| 13 | Retrieval | Repair Unicode word boundaries | PASS |
| 14 | Retrieval | Preserve parent IDs and source text | PASS |
| 15 | Retrieval | Exact spans and normalized absence | PASS |
| 16 | Retrieval | Same 600-document cohort comparison | PASS |
| 17 | Retrieval | Fix generator | PASS |
| 18 | Retrieval | Regenerate 600 pairs | PASS |
| 19 | Retrieval | Read-only connections | PASS |
| 20 | Retrieval | Reject invalid queries/filters | PASS |
| 21 | Retrieval | Reject tampered source | PASS |
| 22 | Retrieval | Prevent index overwrite | PASS |
| 23 | Retrieval | Failed build cleanup | PASS |
| 24 | Retrieval | Full index rebuild | PASS |
| 25 | Retrieval | 11,141 matching identities and hashes, SQLite integrity | PASS |
| 26 | Retrieval | Search/citation smoke tests | PASS |
| 27 | Training | Validate real source hashes | PASS |
| 28 | Training | Validate excerpts and metadata | PASS |
| 29 | Training | Normalize reviewer identities | PASS |
| 30 | Training | Explicit CLI manifest errors | PASS |
| 31 | Training | Bind manifest to DB checksum | PASS |
| 32 | Training | Validate real queue; zero exported | PASS |
| 33 | QA | 42 tests normal | PASS |
| 34 | QA | 42 tests optimized | PASS |
| 35 | Release | Publication checksum dry run | PASS |
| 36 | Release | Authenticated full bundle upload and download verification | BLOCKED |
| 37 | Release | Hosted CI verified green | OPEN |
| 38 | Release | OS compatibility matrix | OPEN |
| 39 | Release | Dependency lock and SBOM | OPEN |
| 40 | Data | Publisher file checksum verification | OPEN |
| 41 | Data | 95 ambiguous/missing speaker joins | OPEN |
| 42 | Data | Full-document and cross-corpus leakage | OPEN |
| 43 | Data | Historical state/actor identity mapping | OPEN |
| 44 | Data | Multilingual and transcript-method audit | OPEN |
| 45 | Research | Cross-document and paraphrase relevance gold | OPEN |
| 46 | Research | Independent reviewer agreement | BLOCKED |
| 47 | Research | Independent held-out evaluation | BLOCKED |
| 48 | ML | Authorized adapter training and ablations | BLOCKED |
| 49 | Integration | Production Dialectica/DOXA API | OPEN |
| 50 | Operations | Security/load tests, monitoring and rollback | OPEN |

## Findings
Four missed queries were clipped inside source words. Repair at original speech boundaries preserved the document cohort and label pair. R@10 improved from 99.33% to 100% on corrected known-quote queries. This is not independent evidence of model improvement. All 6,000 training candidates were verified against pinned source text and rejected by default. Preserve CC0 V14 DOI https://doi.org/10.7910/DVN/0TJX8Y and requested academic citations. See prior README and license. External reviewer identities and authorization remain external controls. No paid compute used.
