"""Export a small demo subset of the pinned civic benchmark for browser use."""

import argparse
import hashlib
import json
from pathlib import Path

SELECTION = {
    "evidence": [
        ("data/evidence.jsonl", "permit-hearing", "Fictional · Hearing notice", 1),
        ("data/real/evidence.jsonl", "govuk-northwest-city-deal", "GOV.UK · Announced signing", 1),
    ],
    "actors": [
        ("data/actors.jsonl", "two-requests", "Fictional · Two requests", 0),
        ("data/real/actors.jsonl", "govuk-bradford-flood-plan", "GOV.UK · Flood planning", 0),
    ],
    "events": [
        ("data/events.jsonl", "duplicate-protest", "Fictional · Repeated protests", 0),
        ("data/real/events.jsonl", "govuk-local-ethics-review", "GOV.UK · Call for evidence", 0),
    ],
}
DATASET = "Giuliocc/tacitus-civic-benchmark"


def build(root):
    lock = json.loads((root / "reproduce/civic.lock.json").read_bytes())
    if lock["dataset"] != DATASET:
        raise ValueError("Unexpected civic benchmark identifier")
    samples = {}
    for task, cases in SELECTION.items():
        samples[task] = []
        for path, scenario_id, title, ordinal in cases:
            raw = (root / path).read_bytes()
            if hashlib.sha256(raw).hexdigest() != lock["files"][path]["sha256"]:
                raise ValueError(f"Benchmark checksum differs for {path}")
            rows = [json.loads(line) for line in raw.splitlines()]
            row = [row for row in rows if row["scenario_id"] == scenario_id][ordinal]
            if row["annotation_status"] != "author_provisional":
                raise ValueError(f"Unexpected annotation status for {scenario_id}")
            samples[task].append({**row, "title": title})
    return {"dataset": DATASET, "revision": lock["revision"], "cases": samples}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset_checkout", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    examples = json.dumps(build(args.dataset_checkout), ensure_ascii=False, indent=2)
    args.output.write_text(f"const civicBenchmark = {examples};\n", encoding="utf-8")
