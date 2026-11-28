"""Check downloaded release files and the portable CLI with public model weights."""

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
TEXT = "🗳️ The council requested records. The union requested a meeting."
TRIGGER = TEXT.rindex("requested")
REQUESTS = [
    {"task": "evidence", "text": TEXT, "claim": "The union requested a meeting."},
    {"task": "actors", "text": "🗳️ Angela Merkel spoke in Berlin. Reuters covered the meeting."},
    {"task": "events", "text": TEXT},
    {
        "task": "events",
        "text": TEXT,
        "include_participants": True,
        "trigger": {"start": TRIGGER, "end": TRIGGER + 9, "event_type": "Request"},
    },
]


def validator(name):
    schema = json.loads((ROOT / f"contracts/{name}.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def smoke(directory):
    request_schema = validator("request")
    result_schema = validator("result")
    for item in REQUESTS:
        request_schema.validate(item)
    batch = "\n".join(
        [json.dumps(item) for item in REQUESTS]
        + [
            "{",
            '{"task":"events","text":"x","include_participants":"yes"}',
            json.dumps(REQUESTS[0]),
        ]
    )
    result = subprocess.run(
        ["node", str(ROOT / "tacitus.cjs"), "--jsonl", "--models", str(directory)],
        input=batch,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode != 2:
        raise AssertionError(result.stderr or "Batch did not report invalid rows.")
    outputs = [json.loads(line) for line in result.stdout.splitlines()]
    for value in outputs:
        result_schema.validate(value)
    assert len(outputs) == len(REQUESTS) + 3
    for request, value in zip(REQUESTS, outputs[: len(REQUESTS)], strict=True):
        assert value["task"] == request["task"] and value["schema_version"] == "0.3.0"
        source = request["text"]
        spans = value.get("mentions", [])
        for event in value.get("events", []):
            status = "scored" if request.get("include_participants") else "disabled"
            assert event["participant_status"] == status
            spans += [event["trigger"], *event["participants"]]
        for item in spans:
            assert source[item["start"] : item["end"]] == item["text"]
    event_result = outputs[3]
    assert event_result["trigger_source"] == "provided"
    assert len(event_result["events"]) == 1
    assert event_result["events"][0]["trigger"]["start"] == TRIGGER
    assert event_result["roles_model_revision"] is not None
    assert [value["line"] for value in outputs[-3:-1]] == [5, 6]
    assert outputs[-1] == outputs[0], "A malformed row interrupted the batch."
    with tempfile.TemporaryDirectory() as temp:
        test_dir = Path(temp)
        shutil.copyfile(directory / "evidence.json", test_dir / "evidence.json")
        with (test_dir / "evidence.json").open("ab") as stream:
            stream.write(b" ")
        invalid = subprocess.run(
            ["node", str(ROOT / "tacitus.cjs"), "--models", temp],
            input=json.dumps(REQUESTS[0]),
            text=True,
            capture_output=True,
            check=False,
        )
        assert invalid.returncode == 1 and "integrity" in invalid.stderr
    print(
        "Release smoke passed: all tasks, two malformed records, selected trigger, offsets, and JSON Schema."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", type=Path, default=ROOT / "space/models")
    args = parser.parse_args()
    smoke(args.models.resolve())


if __name__ == "__main__":
    main()
