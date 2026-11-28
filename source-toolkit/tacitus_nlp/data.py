"""Convert upstream records without distributing upstream text."""

import argparse
import json
import unicodedata
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

from . import EVENTS, sha, source_span

EVIDENCE_MAP = {
    "SUPPORTS": "supported",
    "REFUTES": "contradicted",
    "NOT ENOUGH INFO": "insufficient_information",
}
ACTOR_MAP = {
    "person-politician": "politician",
    "person-soldier": "military_person",
    "organization-government/governmentagency": "government_institution",
    "organization-politicalparty": "political_party",
    "organization-company": "company",
    "organization-media/newspaper": "media_organization",
    "location-GPE": "geopolitical_location",
}


def vitamin(row):
    text, claim = row["evidence"], row["claim"]
    if not text.strip() or not claim.strip():
        raise ValueError("Evidence and claim are required.")
    provenance = {
        key: row[key]
        for key in ("case_id", "unique_id", "page", "wiki_revision_id", "revision_type", "FEVER_id")
        if row.get(key) not in (None, "")
    }
    if not any(key in provenance for key in ("case_id", "unique_id")):
        raise ValueError("Missing upstream identity.")
    return {
        "text": text,
        "claim": claim,
        "label": EVIDENCE_MAP[row["label"]],
        "provenance": provenance,
        "groups": [
            f"{key}:{_group_value(provenance[key])}"
            for key in ("page", "case_id", "FEVER_id")
            if key in provenance
        ]
        + ["claim:" + sha(_group_value(claim))],
    }


def _group_value(value):
    return " ".join(unicodedata.normalize("NFKC", str(value)).casefold().split())


def few_nerd(row, names=None):
    tokens = row["tokens"]
    labels = [names[i] if isinstance(i, int) else i for i in row["fine_ner_tags"]]
    if len(tokens) != len(labels) or not tokens or any(not token for token in tokens):
        raise ValueError("Expected aligned non-empty tokens and fine labels.")
    text = " ".join(tokens)
    offsets = [0]
    for token in tokens:
        offsets.append(offsets[-1] + len(token) + 1)
    mentions = []
    start = 0
    while start < len(labels):
        label = labels[start]
        end = start + 1
        while end < len(labels) and labels[end] == label:
            end += 1
        target = ACTOR_MAP.get(label)
        if target is None and label.startswith("organization-"):
            target = "other_organization"
        if target is not None:
            span = source_span(text, offsets[start], offsets[end] - 1, " ".join(tokens[start:end]))
            mentions.append({**span, "type": target, "source_label": label})
        start = end
    return {
        "text": text,
        "mentions": mentions,
        "provenance": {"spacing": "single-space token reconstruction"},
        "groups": ["tokens:" + sha(_group_value(text))],
    }


def maven(row):
    text = row["document"]
    if "events" not in row:
        raise ValueError("This split has no gold event or argument annotations.")
    entities = {entity["id"]: entity["mention"] for entity in row["entities"]}
    events = []
    for event in row["events"]:
        if event["type"] not in EVENTS:
            continue
        participants = []
        for role, arguments in event["argument"].items():
            for arg in arguments:
                entity_id = arg.get("entity_id")
                if entity_id:
                    for mention in entities[entity_id]:
                        span = source_span(text, *mention["offset"], mention["mention"])
                        participants.append(
                            {
                                **span,
                                "role": role,
                                "entity_id": entity_id,
                                "source_mention_id": mention["id"],
                            }
                        )
                else:
                    span = source_span(text, *arg["offset"], arg["content"])
                    participants.append({**span, "role": role})
        for mention in event["mention"]:
            trigger = source_span(text, *mention["offset"], mention["trigger_word"])
            events.append(
                {
                    "event_type": event["type"],
                    "source_event_id": event["id"],
                    "source_trigger_id": mention["id"],
                    "trigger": trigger,
                    "participants": participants,
                }
            )
    negatives = [
        {
            **source_span(text, *mention["offset"], mention["trigger_word"]),
            "source_trigger_id": mention["id"],
        }
        for mention in row.get("negative_triggers", [])
    ]
    return {
        "text": text,
        "events": events,
        "negative_triggers": negatives,
        "provenance": {"source_document_id": row["id"], "title": row["title"]},
        "groups": ["document:" + str(row["id"]), "title:" + _group_value(row["title"])],
    }


def convert(task, inputs, output, names=None):
    converter = {"evidence": vitamin, "actors": few_nerd, "events": maven}[task]
    split_by_group = {}
    counts = Counter()
    temporary = None
    try:
        with NamedTemporaryFile(
            mode="w", dir=output.parent, encoding="utf-8", delete=False
        ) as stream:
            temporary = Path(stream.name)
            for split, file in inputs:
                with Path(file).open(encoding="utf-8") as rows:
                    for line_number, line in enumerate(rows, 1):
                        try:
                            raw = json.loads(line)
                            row = (
                                converter(raw, names=names) if task == "actors" else converter(raw)
                            )
                            for group in row["groups"]:
                                previous = split_by_group.setdefault(group, split)
                                if previous != split:
                                    raise ValueError(
                                        f"Group crosses partitions {previous!r} and {split!r}."
                                    )
                        except (KeyError, TypeError, ValueError, IndexError) as error:
                            raise ValueError(f"{file}:{line_number}: {error}") from error
                        row.update(split=split, text_sha256=sha(row["text"]))
                        stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                        counts[split] += 1
        temporary.replace(output)
    finally:
        if temporary:
            temporary.unlink(missing_ok=True)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=["evidence", "actors", "events"])
    parser.add_argument("output", type=Path)
    parser.add_argument("inputs", nargs="+", metavar="SPLIT=JSONL")
    parser.add_argument(
        "--labels", type=Path, help="Few-NERD fine-label names in feature metadata order"
    )
    args = parser.parse_args()
    inputs = [item.split("=", 1) for item in args.inputs]
    if any(len(item) != 2 or not all(item) for item in inputs):
        parser.error("Each input must be SPLIT=JSONL.")
    names = json.loads(args.labels.read_text()) if args.labels else None
    print(json.dumps(convert(args.task, inputs, args.output, names)))


if __name__ == "__main__":
    main()
