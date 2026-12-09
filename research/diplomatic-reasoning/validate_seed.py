"""Validate the development seed's exact evidence spans and review gates."""

import hashlib
import json
import pathlib

path = pathlib.Path(__file__).with_name("review_seed.jsonl")
rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
ids = set()
for row in rows:
    assert row["id"] not in ids
    ids.add(row["id"])
    assert row["text"][row["start"] : row["end"]] == row["evidence"]
    assert hashlib.sha256(row["text"].encode()).hexdigest() == row["text_sha256"]
    assert row["source_url"].startswith("https://www.gov.uk/")
    assert row["annotation_status"] == "model_proposed"
    assert not row["eligible_for_gold"] and not row["eligible_for_training"]
print(f"Validated {len(rows)} cases across {len({r['source_group'] for r in rows})} groups")
