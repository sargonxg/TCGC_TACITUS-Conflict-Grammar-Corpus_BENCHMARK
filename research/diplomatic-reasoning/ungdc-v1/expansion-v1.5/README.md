# TACITUS UNGDC v1.5 — local evidence service and corpus integrity

The v1.4 50-point plan remains the master acceptance register (35 previously passed). This iteration advances items 37–39, 42, 49 and 50 without claiming that any unfinished gate is fully closed.

## Quick start
Use the v1.4 rebuilt SQLite database, or build from the complete CC0 V14 source transformation with retrieval.py.
```sh
python -m unittest -v test_evidence_api
python -O -m unittest -v test_evidence_api
python evidence_api.py --db /path/to/rebuilt.sqlite --port 8765
```
Then open http://127.0.0.1:8765/health or http://127.0.0.1:8765/v1/evidence?query=peacekeeping&country=ITA&limit=3 . GET /v1/cite accepts document and quote. Loopback development server only; no public deployment, authentication or production concurrency guarantees. Responses distinguish exact original Unicode spans from index-only matches. Search is not entailment. Data source: UNGDC V14, DOI https://doi.org/10.7910/DVN/0TJX8Y, CC0 1.0. Cite original corpus and papers as in parent README. 

## Measured tests
13/13 local regression tests in normal and optimized Python; full corpus in-process WSGI smoke: 32 requests (8 queries ×4), four workers, 96 results and 96 exact citations verified. Median 52.3 ms, maximum 1128.1 ms in this environment, not an SLA. Source data and model eligibility unchanged.
Full-document lexical screen: 11,141 speeches, 64 bottom-k hashes of five-token shingles, cross-reserve nominations, 146,779 pairs with at least one shared retained hash; only one reached nomination cutoff 16. Exact Jaccard 0.1052, zero flagged at 0.80, positive control passed. Approximate screen, not full leakage clearance. Frequent postings ignored; semantic/paraphrase/translation and cross-corpus duplication remain unresolved.

## Next acceptance gates
- Release: fully upload and re-download source-derived bundle at an immutable Hub revision, check bytes; never announce absent files.
- CI: six jobs across Linux, macOS, Windows and Python versions; require recorded successful runs; supply dependency lock, SBOM and pinned action revisions.
- Data: obtain publisher checksum metadata; resolve speaker ambiguity with original evidence; historical actor mapping; transcription-method audit. Extend lexical screen with independent methods and exact candidate scoring; cross-corpus review.
- Research: build blinded cross-document and paraphrase retrieval tasks; two genuine independent reviewers, adjudication and private external evaluation.
- Integration: adapt Dialectica/DOXA clients to explicit evidence objects; test production authentication, rate limits, schema/version compatibility, monitoring and rollback. No production deployment yet.
- ML: require frozen external test and authorized budget before adapter training; report ablations, calibration and error slices; no model performance claim.
No actual independent subagents or external reviewers participated; workstreams are internal review perspectives. No paid compute.

## Hosted CI status (9 December 2026)
The new six-job OS/Python API regression workflow was committed at daa3384e545093468975356783186f8c5297bd04 and queued on first checks ([run 48356546223](https://github.com/sargonxg/TCGC_TACITUS-Conflict-Grammar-Corpus_BENCHMARK/actions/runs/48356546223)). The separate repository-wide CI run [48356546549](https://github.com/sargonxg/TCGC_TACITUS-Conflict-Grammar-Corpus_BENCHMARK/actions/runs/48356546549) failed at `ruff check .`: 297 lint diagnostics across seven versioned research Python files (including older v1.3/v1.4 scripts and new v1.5 scripts). Docs succeeded. No subsequent global format, type, or test gate is claimed for that run. Next priority: format and lint the research files, preserve historical release packages and their checksums, rerun all tests and require green CI; do not weaken global lint checks to conceal failures. The actual loopback HTTP smoke also passed locally (11,141 documents, three filtered evidence results), without public deployment. Publisher checksum API was inaccessible during this iteration; gate 40 remains open.
