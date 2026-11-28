"""Validate the pinned TACITUS civic reference files, grouping, and exact offsets."""

import argparse
import collections
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "contracts/civic.lock.json"
LABELS = {"supported", "contradicted", "insufficient_information"}


def check(condition, context):
    if not condition:
        raise ValueError(context)


def spans(task, row):
    if task == "actors":
        yield from row["mentions"]
    if task == "events":
        for event in row["events"]:
            yield event["trigger"]
            yield from event["participants"]


def verify(directory, *, verbose=True):
    record = json.loads(LOCK.read_text())
    base = f"https://huggingface.co/datasets/{record['dataset']}/resolve/{record['revision']}/"
    groups = collections.defaultdict(lambda: collections.defaultdict(dict))
    cohorts = collections.defaultdict(dict)
    for name, details in record["files"].items():
        if directory is None:
            with urlopen(base + name, timeout=30) as response:
                raw = response.read()
        else:
            raw = (directory / name).read_bytes()
        check(hashlib.sha256(raw).hexdigest() == details["sha256"], f"{name}: SHA-256 mismatch")
        rows = [json.loads(line) for line in raw.splitlines()]
        check(len(rows) == details["records"], f"{name}: count drift")
        task = Path(name).stem
        split = "govuk" if "/real/" in name else "fictional"
        cohorts[split][task] = rows
        identities = set()
        for row in rows:
            scenario, text = row["scenario_id"], row["text"]
            check(row["annotation_status"] == "author_provisional", f"{scenario}: review status")
            expected = hashlib.sha256(text.encode()).hexdigest()
            check(row["text_sha256"] == expected, f"{scenario}: source checksum")
            identity = row["claim_id"] if task == "evidence" else scenario
            check(identity not in identities, f"{name}: duplicate {identity}")
            identities.add(identity)
            if task == "evidence":
                check(row["label"] in LABELS, f"{scenario}: unexpected label")
            for item in spans(task, row):
                start, end = item["start"], item["end"]
                check(
                    0 <= start < end <= len(text) and text[start:end] == item["text"],
                    f"{scenario}: invalid exact span",
                )
            tasks = groups[split][scenario]
            keys = tasks.setdefault(task, {"hashes": set(), "labels": set()})
            keys["hashes"].add(expected)
            if task == "evidence":
                keys["labels"].add(row["label"])
        if verbose:
            print(f"{name}: {len(rows)} verified")
    for split in groups.values():
        for scenario, tasks in split.items():
            check(
                set(tasks) == {"evidence", "actors", "events"},
                f"{scenario}: task coverage mismatch",
            )
            union = set().union(*(task["hashes"] for task in tasks.values()))
            check(
                len(union) == 1 and tasks["evidence"]["labels"] == LABELS,
                f"{scenario}: grouping or label balance",
            )
    check(
        groups["fictional"].keys().isdisjoint(groups["govuk"]),
        "Scenario IDs overlap between pilots.",
    )
    if verbose:
        print("Six files verified, with exact spans and consistent scenarios across tasks.")
    return cohorts


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--directory", type=Path, help="Read local pinned dataset checkout instead of the Hub."
    )
    verify(cli.parse_args().directory)


if __name__ == "__main__":
    main()
