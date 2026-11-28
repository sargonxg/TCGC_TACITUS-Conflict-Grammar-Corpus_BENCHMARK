"""Run untouched and released Evidence and Actors models on the civic pilot."""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

from sklearn.metrics import f1_score

from research.challenge_eval import evalu
from research.event_pipeline import load
from research.neural_evidence import load_verifier
from tacitus_nlp import Actors, Events, Evidence


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("benchmark", type=Path)
    parser.add_argument("trained", type=Path)
    parser.add_argument("doxa", type=Path)
    parser.add_argument("released_evidence", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = {}
    for task, engine in (("evidence", Evidence), ("actors", Actors), ("events", Events)):
        model, weights = load(arguments.trained / task / "model.json")
        cases = read(arguments.benchmark / f"{task}.jsonl")
        report[task] = {
            "cases": len(cases),
            **evalu(task, model, weights, cases, engine.from_pretrained()),
        }
        if task == "evidence":
            verifier = load_verifier(arguments.doxa)
            encoder = verifier.FrozenEncoder()
            baseline = verifier.load_adapter(arguments.doxa / "adapter.json")
            sys.path.insert(0, str(arguments.released_evidence))
            spec = importlib.util.spec_from_file_location(
                "released_neural", arguments.released_evidence / "neural_infer.py"
            )
            neural = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(neural)
            adapter = json.loads((arguments.released_evidence / "neural-adapter.json").read_text())
            gold = [row["label"] for row in cases]
            doxa = [
                verifier.infer(row["text"], row["claim"], baseline, encoder)["decision"]
                for row in cases
            ]
            doxa = [
                "insufficient_information" if label == "insufficient_context" else label
                for label in doxa
            ]
            new = [
                neural.predict(row["text"], row["claim"], adapter, encoder)["verdict"]
                for row in cases
            ]
            for name, predictions in (("unchanged_doxa", doxa), ("released_neural_adapter", new)):
                report[task][name] = {
                    "macro_f1": f1_score(gold, predictions, average="macro"),
                    "correct": sum(a == b for a, b in zip(gold, predictions)),
                }
        print(
            task,
            {
                name: (value.get("micro") or value)
                if isinstance(value, dict) and "micro" in value
                else value
                for name, value in report[task].items()
                if name in ("browser", "cases", "unchanged_doxa", "released_neural_adapter")
            },
            flush=True,
        )
        arguments.output.write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
