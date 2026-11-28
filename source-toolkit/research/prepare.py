"""Build audited source manifests and private reconstruction rows."""

import collections
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import pyarrow.parquet as pq

from tacitus_nlp.data import few_nerd, maven, vitamin

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
EVENT_TYPES = {
    "Attack",
    "Arrest",
    "Protest",
    "Request",
    "Military_operation",
    "Sign_agreement",
    "Surrendering",
    "Supporting",
}


def source_rows(task, split):
    if task == "evidence":
        name = ("dev" if split == "validation" else split) + ".jsonl"
        with (ROOT / "vitamin" / name).open() as stream:
            for line in stream:
                yield json.loads(line), None
    elif task == "actors":
        file = pq.ParquetFile(ROOT / "few" / f"{split}.parquet")
        descriptor = json.loads(file.schema_arrow.metadata[b"huggingface"])
        names = descriptor["info"]["features"]["fine_ner_tags"]["feature"]["names"]
        for batch in file.iter_batches(batch_size=4096):
            for row in batch.to_pylist():
                yield row, names
    else:
        name = ("valid" if split == "validation" else split) + ".jsonl"
        with (
            zipfile.ZipFile(ROOT / "maven" / "MAVEN-Arg.zip") as archive,
            archive.open(name) as stream,
        ):
            for line in stream:
                yield json.loads(line), None


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def entities(row, task):
    if task == "actors":
        return collections.Counter(mention["type"] for mention in row["mentions"])
    if task == "events":
        return collections.Counter(event["event_type"] for event in row["events"])
    return collections.Counter({row["label"]: 1})


def build(task):
    splits = ["validation", "train"] if task == "events" else ["test", "validation", "train"]
    converter = {"evidence": vitamin, "actors": few_nerd, "events": maven}[task]
    root = OUT / task
    root.mkdir(exist_ok=True)
    group_split = {}
    seen = {}
    audit = {}
    roles = collections.defaultdict(collections.Counter)
    for split in splits:
        stats = collections.Counter()
        labels = collections.Counter()
        with (
            (root / f"{split}.jsonl").open("w") as private,
            (root / f"{split}.manifest.jsonl").open("w") as public,
        ):
            for source_index, (raw, names) in enumerate(source_rows(task, split)):
                stats["read"] += 1
                try:
                    row = converter(raw, names) if task == "actors" else converter(raw)
                except (ValueError, KeyError, TypeError, IndexError):
                    stats["invalid_annotation"] += 1
                    continue
                check = digest(json.dumps([row["text"], row.get("claim", "")], ensure_ascii=False))
                if any(
                    group in group_split and group_split[group] != split for group in row["groups"]
                ):
                    stats["overlapping_group"] += 1
                    continue
                if check in seen:
                    stats["duplicate_input"] += 1
                    continue
                for group in row["groups"]:
                    group_split[group] = split
                seen[check] = split
                counts = entities(row, task)
                labels.update(counts)
                row.update(source_index=source_index, split=split, input_sha256=check)
                if task == "actors":
                    row["tokens"] = raw["tokens"]
                elif task == "events" and split == "train":
                    for record in raw["events"]:
                        if record["type"] in EVENT_TYPES:
                            roles[record["type"]].update(
                                role for role, args in record["argument"].items() if args
                            )
                manifest = {
                    "source_index": source_index,
                    "split": split,
                    "input_sha256": check,
                    "annotation_count": sum(counts.values()),
                    "label_counts_json": json.dumps(counts, sort_keys=True),
                }
                # Hash provenance payloads rather than republish source text, official annotations, or wiki titles.
                manifest["provenance_sha256"] = digest(
                    json.dumps(row["provenance"], sort_keys=True)
                )
                public.write(json.dumps(manifest) + "\n")
                private.write(json.dumps(row, ensure_ascii=False) + "\n")
                stats["accepted"] += 1
        audit[split] = {"counts": dict(stats), "label_counts": dict(labels)}
        print(task, split, audit[split], flush=True)
    if roles:
        audit["train_role_counts"] = roles
    (root / "audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True))


if __name__ == "__main__":
    for selected_task in sys.argv[3:] or ["evidence", "actors", "events"]:
        build(selected_task)
