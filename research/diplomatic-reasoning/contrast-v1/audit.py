import collections
import json
import pathlib
import shutil
import subprocess

EXPECTED_ROWS = 1200
EXPECTED_GROUPS = 400
EXPECTED_FAMILIES = 20
GROUP_SIZE = 3

base = pathlib.Path(__file__).parent
rows = [
    json.loads(line)
    for path in sorted(base.glob("part-*.jsonl"))
    for line in path.read_text(encoding="utf-8").splitlines()
]
assert len(rows) == EXPECTED_ROWS and len({r["id"] for r in rows}) == EXPECTED_ROWS
assert len({(r["text"], r["claim"]) for r in rows}) == EXPECTED_ROWS
assert collections.Counter(r["label"] for r in rows) == {
    "supported": 400,
    "contradicted": 400,
    "insufficient_context": 400,
}
groups = collections.defaultdict(list)
for r in rows:
    groups[r["contrast_group"]].append(r)
    assert r["source_type"] == "original_fictional_template"
    assert (
        not r["eligible_for_training"]
        and not r["eligible_for_gold"]
        and r["partition"] == "quarantine"
    )
    if r["label"] == "insufficient_context":
        assert r["evidence"] is None and r["start"] is None and r["end"] is None
    else:
        assert r["text"][r["start"] : r["end"]] == r["evidence"]
assert len(groups) == EXPECTED_GROUPS
assert len({r["template_family"] for r in rows}) == EXPECTED_FAMILIES
for group in groups.values():
    assert len(group) == GROUP_SIZE
    assert len({r["claim"] for r in group}) == 1
    assert len({r["label"] for r in group}) == GROUP_SIZE
if shutil.which("node"):
    generated = subprocess.check_output(["node", str(base / "generate.mjs")], text=True)
    assert [json.loads(x) for x in generated.splitlines()] == rows
print("PASS: 1200 rows, 400 groups, 20 families, exact spans and quarantine gates")
