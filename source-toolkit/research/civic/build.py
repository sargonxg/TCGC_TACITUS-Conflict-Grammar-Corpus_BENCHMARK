import hashlib
import json
import re
import sys
from pathlib import Path

from research.civic.scenarios import SCENARIOS

LABELS = ("supported", "contradicted", "insufficient_information")


def all_spans(text, phrase):
    return list(re.finditer(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text))


def span(text, phrase, occurrence=0):
    match = all_spans(text, phrase)[occurrence]
    return dict(text=match.group(), start=match.start(), end=match.end())


def build():
    outputs = {task: [] for task in ("evidence", "actors", "events")}
    assert len({row[0] for row in SCENARIOS}) == len(SCENARIOS)
    for scenario, text, claims, mentions, events in SCENARIOS:
        common = {
            "scenario_id": scenario,
            "text": text,
            "source_type": "original_fictional_civic",
            "annotation_status": "author_provisional",
            "text_sha256": hashlib.sha256(text.encode()).hexdigest(),
        }
        outputs["evidence"].extend(
            {**common, "claim_id": f"{scenario}:{i}", "claim": claim, "label": label}
            for i, (claim, label) in enumerate(zip(claims, LABELS, strict=True))
        )
        # Repeated exact-case actor names receive separate mentions where explicitly labeled.
        outputs["actors"].append(
            {
                **common,
                "mentions": [{**span(text, entity), "type": label} for entity, label in mentions],
            }
        )
        outputs["events"].append(
            {
                **common,
                "events": [
                    {
                        "event_id": f"{scenario}:{i}",
                        "trigger": span(text, trigger, nth),
                        "event_type": event,
                        "assertion_status": status,
                        "participants": [{**span(text, arg), "role": role} for arg, role in roles],
                    }
                    for i, (trigger, nth, event, status, roles) in enumerate(events)
                ],
            }
        )
    return outputs


def main():
    root = Path(sys.argv[1])
    root.mkdir(parents=True, exist_ok=True)
    for task, examples in build().items():

        def write(name, rows):
            (root / name).write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                encoding="utf-8",
                newline="\n",
            )

        write(f"{task}.jsonl", examples)
        key = {"evidence": "label", "actors": "mentions", "events": "events"}[task]
        write(
            f"review-{task}.jsonl",
            (
                {
                    **{k: v for k, v in row.items() if k not in (key, "annotation_status")},
                    "reviewer_id": "",
                    "reviewed_annotation": None,
                    "review_notes": "",
                }
                for row in examples
            ),
        )
        print(task, len(examples), len({row["scenario_id"] for row in examples}))


if __name__ == "__main__":
    main()
