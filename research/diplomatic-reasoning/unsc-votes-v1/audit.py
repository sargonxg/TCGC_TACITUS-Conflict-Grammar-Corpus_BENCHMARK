import json
import pathlib

EXPECTED_ROWS = 210
EXPECTED_ANNOTATIONS = 1656
EXPECTED_INELIGIBLE_TOTALS = 8

p = pathlib.Path(__file__).parent
rows = [
    json.loads(line)
    for f in sorted(p.glob("part-*.jsonl"))
    for line in f.read_text(encoding="utf-8").splitlines()
    if line.strip()
]
assert len(rows) == EXPECTED_ROWS
assert len({r["id"] for r in rows}) == EXPECTED_ROWS
qa = [a for r in rows for a in r["annotations"]]
assert len(qa) == EXPECTED_ANNOTATIONS
assert len({a["id"] for a in qa}) == EXPECTED_ANNOTATIONS
assert sum(not r["vote_totals_eligible"] for r in rows) == EXPECTED_INELIGIBLE_TOTALS
for r in rows:
    assert r["partition"] == "quarantine"
    for a in r["annotations"]:
        value = r["metadata"]
        for key in a["evidence_field"].split("."):
            value = value[key]
        assert a["answer"] == value
        assert not a["eligible_for_training"] and not a["eligible_for_gold"]
print("PASS: metadata consistency, IDs, counts, quarantine")
