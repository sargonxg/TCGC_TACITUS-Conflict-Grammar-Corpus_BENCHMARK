"""Replay the pinned civic pilot with the verified compact models and score exact matches."""

import argparse
import json
import subprocess
from collections import defaultdict
from pathlib import Path

from research.civic.verify_release import LABELS, verify

ROOT = Path(__file__).resolve().parents[2]


def requests_for(cohorts):
    for cohort, tasks in cohorts.items():
        for task, rows in tasks.items():
            for row in rows:
                request = {"task": task, "text": row["text"]}
                if task == "evidence":
                    request["claim"] = row["claim"]
                if task == "events":
                    request["include_participants"] = True
                yield cohort, row, request
                if task == "events":
                    for event in row["events"]:
                        trigger = event["trigger"]
                        yield (
                            cohort,
                            {**row, "events": [event]},
                            {
                                **request,
                                "trigger": {
                                    "start": trigger["start"],
                                    "end": trigger["end"],
                                    "event_type": event["event_type"],
                                },
                            },
                        )


def f1(reference, predicted):
    overlap = len(reference & predicted)
    return {
        "reference": len(reference),
        "predicted": len(predicted),
        "correct": overlap,
        "precision": overlap / len(predicted) if predicted else 0.0,
        "recall": overlap / len(reference) if reference else 0.0,
        "f1": 2 * overlap / (len(predicted) + len(reference)) if predicted or reference else 0.0,
    }


def event_items(scenario, events):
    triggers, participants = set(), set()
    for event in events:
        trigger = event["trigger"]
        identity = (scenario, trigger["start"], trigger["end"], event["event_type"])
        triggers.add(identity)
        for item in event["participants"]:
            participants.add((*identity, item["start"], item["end"], item["role"]))
    return triggers, participants


def measure(requests, results):
    evidence = defaultdict(list)
    references = defaultdict(lambda: defaultdict(set))
    predictions = defaultdict(lambda: defaultdict(set))
    for (cohort, reference, request), result in zip(requests, results, strict=True):
        if "error" in result:
            raise ValueError(f"{reference['scenario_id']}: {result['error']}")
        task = request["task"]
        scenario = reference["scenario_id"]
        if task == "evidence":
            evidence[cohort].append((reference["claim_id"], reference["label"], result["verdict"]))
        elif task == "actors":
            for output, value in ((references, reference), (predictions, result)):
                output[cohort]["actors_exact"].update(
                    (scenario, span["start"], span["end"], span["type"])
                    for span in value["mentions"]
                )
        else:
            known = "trigger" in request
            role_metric = "participants_known_trigger" if known else "participants_detected_trigger"
            for output, value in ((references, reference), (predictions, result)):
                triggers, participants = event_items(scenario, value["events"])
                if not known:
                    output[cohort]["events_trigger_exact"].update(triggers)
                output[cohort][role_metric].update(participants)

    scores = {}
    for cohort, verdicts in evidence.items():
        labels = {
            label: f1(
                {case for case, expected, _ in verdicts if expected == label},
                {case for case, _, actual in verdicts if actual == label},
            )
            for label in sorted(LABELS)
        }
        scores[cohort] = {
            "evidence": {
                "claims": len(verdicts),
                "accuracy": sum(expected == actual for _, expected, actual in verdicts)
                / len(verdicts),
                "macro_f1": sum(label["f1"] for label in labels.values()) / len(labels),
                "labels": labels,
            },
            **{
                metric: f1(reference, predictions[cohort][metric])
                for metric, reference in references[cohort].items()
            },
        }
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, help="Local copy of the pinned civic dataset.")
    parser.add_argument("--models", type=Path, default=ROOT / "space/models")
    parser.add_argument("--output", type=Path, help="Save the JSON report instead of printing it.")
    args = parser.parse_args()

    cohorts = verify(args.directory, verbose=False)
    requests = list(requests_for(cohorts))
    batch = "\n".join(json.dumps(request) for _, _, request in requests)
    result = subprocess.run(
        ["node", str(ROOT / "tacitus.cjs"), "--models", str(args.models), "--jsonl"],
        input=batch,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=180,
        check=False,
    )
    if result.returncode not in (0, 2):
        raise SystemExit(result.stderr.strip() or "The compact model runner failed.")
    outputs = [json.loads(line) for line in result.stdout.splitlines()]
    scores = measure(requests, outputs)
    models = json.loads((ROOT / "contracts/models.lock.json").read_text(encoding="utf-8"))
    civic = json.loads((ROOT / "contracts/civic.lock.json").read_text(encoding="utf-8"))
    report = {
        "scope": "Provisional civic pilot. Each cohort is scored separately.",
        "dataset": civic["dataset"],
        "dataset_revision": civic["revision"],
        "space_revision": models["revision"],
        "model_revisions": {
            task: item["model_revision"] for task, item in models["models"].items()
        },
        "scores": scores,
    }
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8", newline="\n")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
