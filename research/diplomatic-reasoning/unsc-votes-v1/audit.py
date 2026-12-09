import pathlib,json
p=pathlib.Path(__file__).parent
rows=[json.loads(line) for f in sorted(p.glob("part-*.jsonl")) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]
assert len(rows)==210
assert len({r["id"] for r in rows})==210
qa=[a for r in rows for a in r["annotations"]]
assert len(qa)==1656 and len({a["id"] for a in qa})==1656
assert sum(not r["vote_totals_eligible"] for r in rows)==8
for r in rows:
    assert r["partition"]=="quarantine"
    for a in r["annotations"]:
        value=r["metadata"]
        for key in a["evidence_field"].split("."): value=value[key]
        assert a["answer"]==value
        assert not a["eligible_for_training"] and not a["eligible_for_gold"]
print("PASS: metadata consistency, IDs, counts, quarantine")
