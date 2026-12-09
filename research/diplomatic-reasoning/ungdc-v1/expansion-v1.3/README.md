# TACITUS UNGDC v1.3 — evidence retrieval and quotation attribution

Expanding development release. An offline Python/SQLite FTS5 index built and checked against all 11,141 source speeches. Source hash verification and FTS integrity checks passed. The full local package contains an executable search/citation CLI, attribution builder, independent verifier, all 1,200 annotated rows (600 balanced pairs, 1,200 distinct documents, 186 source country codes), SHA256SUMS, and receipts. This GitHub directory contains the search/citation CLI, one public pair, and executed local receipts; the complete dataset package is provided separately. No fine-tuned model improvement is claimed.

## Reproduce retrieval
Use the v1 `speeches.jsonl.gz` from the local source transformation. Python 3.10+ with SQLite FTS5.
```sh
python retrieval.py build --speeches /path/to/speeches.jsonl.gz --db corpus.sqlite
python retrieval.py search --db corpus.sqlite --query 'peacekeeping operations' --country ITA --start 2010 --end 2025 --limit 3
python retrieval.py cite --db corpus.sqlite --document ungdc-v14:PRT:39:1984 --quote 'this will be possible only if the countries with the necessary means increase their financial support'
```
Index generated locally (~288 MB); no external API. Search previews are highlighted and truncated; exact citations use original Unicode offsets and source hashes.

## Scientific scope
Same quote in both members, genuine nearby speeches by same source-country code, same reserve, different year within 3 years. Present = exact quote found, absent = normalized quote not found in full document. Absence is not contradiction or policy change. All cases remain quarantined. No secret test or human gold. Purposive English corpus; no generalization claim. Known-item phrase retrieval over 600 queries: unfiltered R@1 98.5%, filtered 99%, both R@10 99.33%. Four misses remain for analysis. See receipt.json. No independent annotation or training approval. Full-corpus leakage checks remain pending.

## Rights
UNGDC V14, Harvard Dataverse, DOI https://doi.org/10.7910/DVN/0TJX8Y, CC0 1.0 upstream and derived data to extent rights held; retain academic citation to Jankin, Baturo and Dasandi and both publications specified by upstream. See parent data license; no UN endorsement or unrelated code rights.

Next: analyze retrieval misses, add topic/paraphrase queries with expert relevance judgments, compare BM25, embedding retrieval and structured TACITUS graph retrieval on frozen authentic data. 
