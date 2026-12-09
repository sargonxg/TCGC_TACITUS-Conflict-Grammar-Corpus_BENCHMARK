import json, pathlib, collections, subprocess, shutil
base=pathlib.Path(__file__).parent
rows=[json.loads(line) for path in sorted(base.glob("part-*.jsonl")) for line in path.read_text(encoding="utf-8").splitlines()]
assert len(rows)==1200 and len({r["id"] for r in rows})==1200
assert len({(r["text"],r["claim"]) for r in rows})==1200
assert collections.Counter(r["label"] for r in rows)=={"supported":400,"contradicted":400,"insufficient_context":400}
groups=collections.defaultdict(list)
for r in rows:
    groups[r["contrast_group"]].append(r)
    assert r["source_type"]=="original_fictional_template"
    assert not r["eligible_for_training"] and not r["eligible_for_gold"] and r["partition"]=="quarantine"
    if r["label"]=="insufficient_context": assert r["evidence"] is None and r["start"] is None and r["end"] is None
    else: assert r["text"][r["start"]:r["end"]]==r["evidence"]
assert len(groups)==400
assert len({r["template_family"] for r in rows})==20
for group in groups.values():
    assert len(group)==3 and len({r["claim"] for r in group})==1 and len({r["label"] for r in group})==3
if shutil.which("node"):
    generated=subprocess.check_output(["node",str(base/"generate.mjs")],text=True)
    assert [json.loads(x) for x in generated.splitlines()]==rows
print("PASS: 1200 rows, 400 groups, 20 families, exact spans and quarantine gates")
