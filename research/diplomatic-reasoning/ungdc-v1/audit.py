"""Check all output records, source hashes, partitions and cue spans."""

import collections
import gzip
import hashlib
import json
import pathlib

EXPECTED_SEED_COUNT = 24

p = pathlib.Path(__file__).parent
r = json.loads((p / "receipt.json").read_text())


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()


for name, h in r["output_sha256"].items():
    assert digest(p / name) == h, name
with gzip.open(p / "speeches.jsonl.gz", "rt", encoding="utf-8") as f:
    docs = {}
    for d in map(json.loads, f):
        assert d["id"] not in docs and not d["training_eligible"]
        assert hashlib.sha256(d["text"].encode()).hexdigest() == d["source_sha256"]
        docs[d["id"]] = d
assert len(docs) == r["speech_count"]
assert dict(collections.Counter(d["partition"] for d in docs.values())) == r["partition_counts"]
with gzip.open(p / "review_candidates.jsonl.gz", "rt", encoding="utf-8") as f:
    cs = {}
    for c in map(json.loads, f):
        d = docs[c["document_id"]]
        t = d["text"]
        a, b = c["excerpt_start"], c["excerpt_end"]
        x, y = c["cue_start"], c["cue_end"]
        assert (
            c["id"] not in cs
            and c["source_sha256"] == d["source_sha256"]
            and c["partition"] == d["partition"]
        )
        assert 0 <= a <= x < y <= b <= len(t) and t[a:b] == c["excerpt"] and t[x:y] == c["cue"]
        assert c["semantic_label"] is None and not c["training_eligible"] and not c["gold_eligible"]
        cs[c["id"]] = c
assert len(cs) == r["candidate_count"]
assert (
    dict(collections.Counter(c["cue_family"] for c in cs.values())) == r["candidate_counts_by_cue"]
)
seed = [json.loads(x) for x in (p / "semantic_seed.jsonl").read_text().splitlines()]
assert len(seed) == EXPECTED_SEED_COUNT and len({s["id"] for s in seed}) == EXPECTED_SEED_COUNT
for s in seed:
    c = cs[s["candidate_id"]]
    assert (
        s["excerpt"] == c["excerpt"]
        and s["source_sha256"] == c["source_sha256"]
        and s["semantic_label"]
        and not s["training_eligible"]
        and not s["gold_eligible"]
    )
report = {
    "speech_hashes_verified": len(docs),
    "exact_excerpt_and_cue_spans_verified": len(cs),
    "semantic_seed_links_verified": len(seed),
    "training_eligible": 0,
    "gold_eligible": 0,
    "status": "passed_structural_checks_only",
    "semantic_correctness_independently_verified": False,
}
(p / "audit_receipt.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
