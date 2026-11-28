"""Benchmark experimental role predictions conditioned on detected triggers."""

import base64
import collections
import json
import sys
from pathlib import Path

import numpy as np

from research.features import token_features, tokenize
from research.train import choose_tags, features_matrix, logits, read_rows, scores, unpack


def load(path):
    model = json.loads(path.read_text())
    weights = np.frombuffer(base64.b64decode(model["weights"]), dtype="<i2").reshape(
        -1, model["width"]
    )
    return model, (
        weights.astype("float32") * np.asarray(model["scale"], dtype="float32")[:, None],
        np.asarray(model["bias"], dtype="float32"),
    )


def prediction(tokens, model, weights, anchor=None, event_type=None):
    labels = model["labels"]
    X, _ = features_matrix(
        (
            (token_features(tokens, i, model["mode"], anchor, event_type), "O")
            for i in range(len(tokens))
        ),
        labels,
    )
    allowed = None if event_type is None else model["allowed_roles"].get(event_type, [])
    return unpack(
        tokens, choose_tags(logits(weights, X), labels, model["negative_margin"], allowed)
    )


def main():
    root, trained = map(Path, sys.argv[1:3])
    events, event_weights = load(trained / "events/model.json")
    roles, role_weights = load(trained / "roles/model.json")
    gold, predicted = collections.defaultdict(set), collections.defaultdict(set)
    for row in read_rows(root, "events", "test"):
        tokens = tokenize(row["text"])
        starts = {token[1]: i for i, token in enumerate(tokens)}
        doc = row["source_index"]
        for event in row["events"]:
            trigger = event["trigger"]
            anchor = (trigger["start"], trigger["end"], event["event_type"])
            for participant in event["participants"]:
                gold[participant["role"]].add(
                    (doc, anchor, participant["start"], participant["end"])
                )
        for trigger in prediction(tokens, events, event_weights):
            start, _, event_type = trigger
            anchor = starts[start]
            window = roles["window_tokens"]
            left = max(0, anchor - window)
            for start, end, role in prediction(
                tokens[left : anchor + window + 1], roles, role_weights, anchor - left, event_type
            ):
                predicted[role].add((doc, trigger, start, end))
    report = {
        "evaluation": "Exact document, trigger span and type, and participant span and role",
        **scores(predicted, gold),
    }
    (trained / "events/pipeline-evaluation.json").write_text(json.dumps(report, indent=2))
    print(report["micro"])


if __name__ == "__main__":
    main()
