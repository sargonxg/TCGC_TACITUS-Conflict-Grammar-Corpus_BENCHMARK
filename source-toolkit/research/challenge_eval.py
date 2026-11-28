"""Measure challenge cases for browser and unchanged upstream baselines."""

import collections
import json
import sys
from pathlib import Path

from scipy.special import softmax
from sklearn.metrics import f1_score

from research.event_pipeline import load, prediction
from research.features import evidence_features, tokenize
from research.train import features_matrix, logits, scores
from tacitus_nlp import Actors, Events, Evidence


def evalu(task, model, weights, rows, baseline):
    if task == "evidence":
        labels = model["labels"]
        gold, light, reference = [], [], []
        for row in rows:
            gold.append(row["label"])
            X, _ = features_matrix(
                [(evidence_features(row["text"], row["claim"], model["mode"]), labels[0])], labels
            )
            index = softmax(logits(weights, X)[0] / model["temperature"]).argmax()
            light.append(labels[index])
            reference.append(baseline.check(passage=row["text"], claim=row["claim"])["verdict"])
        return {
            name: {
                "macro_f1": f1_score(gold, pred, labels=labels, average="macro", zero_division=0),
                "correct": sum(a == b for a, b in zip(gold, pred, strict=True)),
            }
            for name, pred in (("browser", light), ("unchanged_baseline", reference))
        }
    gold, light, reference = (collections.defaultdict(set) for _ in range(3))
    for row in rows:
        case = row["scenario_id"]
        spans = (
            row["mentions"]
            if task == "actors"
            else [{**event["trigger"], "type": event["event_type"]} for event in row["events"]]
        )
        for span in spans:
            gold[span["type"]].add((case, span["start"], span["end"]))
        for start, end, kind in prediction(tokenize(row["text"]), model, weights):
            light[kind].add((case, start, end))
        result = baseline.extract(row["text"])
        spans = (
            result["mentions"]
            if task == "actors"
            else [event["trigger"] for event in result["events"]]
        )
        for span in spans:
            reference[span["type"]].add((case, span["start"], span["end"]))
    if task == "events":
        base_types = {"Attack", "Arrest", "Protest", "Request"}
        selected = {kind: items for kind, items in gold.items() if kind in base_types}

        def common(data):
            return collections.defaultdict(
                set, {kind: items for kind, items in data.items() if kind in base_types}
            )

        return {
            "browser_all_types": scores(light, gold),
            "browser_four_types": scores(common(light), common(gold)),
            "unchanged_baseline_four_types": scores(common(reference), common(selected)),
        }
    return {"browser": scores(light, gold), "unchanged_baseline": scores(reference, gold)}


def main():
    trained, challenges, out = map(Path, sys.argv[1:4])
    report = {}
    for task, engine in (("evidence", Evidence), ("actors", Actors), ("events", Events)):
        model, weights = load(trained / task / "model.json")
        rows = [
            json.loads(line) for line in (challenges / f"{task}.jsonl").read_text().splitlines()
        ]
        report[task] = {
            "cases": len(rows),
            **evalu(task, model, weights, rows, engine.from_pretrained()),
        }
        print(
            task,
            {
                key: value.get("micro", value) if isinstance(value, dict) else value
                for key, value in report[task].items()
            },
            flush=True,
        )
    out.write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
