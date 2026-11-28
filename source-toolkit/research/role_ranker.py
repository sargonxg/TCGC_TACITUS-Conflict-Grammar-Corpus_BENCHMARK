"""Train and evaluate an event-conditioned span ranker on MAVEN-ARG."""

import argparse
import collections
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.special import softmax
from sklearn.linear_model import SGDClassifier

from research.event_pipeline import load, prediction
from research.features import tokenize
from research.train import batched, export, features_matrix, logits, read_rows, scores

RADIUS = 40
MAX_WORDS = 8
BOUNDARY = frozenset((".", ";", "!", "?", ":", "(", ")", "[", "]"))
EDGE = frozenset((",", '"', "“", "”", "—", "–", "-"))
DETERMINERS = frozenset(
    ("the", "a", "an", "some", "these", "those", "his", "her", "their", "its", "our")
)
PRONOUNS = frozenset(
    ("he", "she", "they", "it", "we", "him", "them", "us", "who", "which", "i", "you")
)
PREPS = frozenset(
    (
        "in",
        "at",
        "on",
        "from",
        "to",
        "with",
        "for",
        "near",
        "by",
        "after",
        "before",
        "against",
        "of",
        "under",
        "over",
    )
)


def plausible(tokens, left, right):
    return tokens[left][0] not in BOUNDARY | EDGE and tokens[right - 1][0] not in BOUNDARY | EDGE


def spans(tokens, anchor, trigger_end, radius=RADIUS, max_words=MAX_WORDS):
    first = max(0, anchor - radius)
    last = min(len(tokens), anchor + radius + 1)
    for left in range(first, last):
        for right in range(left + 1, min(last, left + max_words) + 1):
            if tokens[right - 1][0] in BOUNDARY:
                break
            if left < trigger_end and anchor < right:
                continue
            if plausible(tokens, left, right):
                yield left, right


def features(tokens, left, right, anchor, trigger_end, event):
    words = [token[0] for token in tokens[left:right]]
    low = [word.lower() for word in words]

    def word(i):
        return tokens[i][0].lower() if 0 <= i < len(tokens) else "<boundary>"

    first, last = low[0], low[-1]
    before, after = word(left - 1), word(right)
    before2, after2 = word(left - 2), word(right + 1)
    distance = right - anchor - 1 if right <= anchor else left - trigger_end + 1
    distance_bin = str(abs(distance)) if abs(distance) <= 6 else str(7 + min(abs(distance) // 5, 8))
    direction = "L" if distance < 0 else "R"
    begin, end = (right, anchor) if right <= anchor else (trigger_end, left)
    gap = [min(abs(distance), 40), sum(1 for token in tokens[begin:end] if token[0] in BOUNDARY)]
    core = [
        ("len:" + str(len(words)), 1.0),
        ("pos:" + direction + distance_bin, 1.0),
        ("boundary-crossings:" + str(min(gap[1], 3)), 1.0),
        ("side:" + direction, 1.0),
        ("first:" + first, 0.6),
        ("last:" + last, 0.8),
        ("prev:" + before, 1.0),
        ("next:" + after, 1.0),
        ("prev2:" + before2 + ":" + before, 0.6),
        ("next2:" + after + ":" + after2, 0.6),
        ("edges:" + before + ":" + after, 0.7),
        ("start:" + first + ":" + last, 0.6),
        ("trigger:" + word(anchor), 0.8),
        ("trigger-side:" + word(anchor) + ":" + direction, 0.8),
        ("all-title:" + str(int(all(item[0].isupper() for item in words))), 0.8),
        ("last-title:" + str(int(words[-1][0].isupper())), 0.7),
        ("begins-det:" + str(int(first in DETERMINERS)), 0.8),
        ("begins-prep:" + str(int(first in PREPS)), 0.8),
        ("ends-prep:" + str(int(last in PREPS or last in DETERMINERS)), 0.8),
        ("pronoun:" + str(int(len(words) == 1 and first in PRONOUNS)), 0.8),
        ("len-side:" + str(len(words)) + ":" + direction, 0.9),
    ]
    core += [
        ("suffix:" + last[-3:], 0.6),
        ("prefix:" + first[:3], 0.5),
        ("trigger-near:" + word(anchor) + ":" + direction + distance_bin, 0.7),
    ]
    return (
        core + [(event + "|" + key, value * 0.75) for key, value in core] + [("type:" + event, 1.0)]
    )


def anchors(tokens, events):
    by_start = {token[1]: i for i, token in enumerate(tokens)}
    by_end = {token[2]: i + 1 for i, token in enumerate(tokens)}
    for item in events:
        trigger = item["trigger"]
        left, right = by_start.get(trigger["start"]), by_end.get(trigger["end"])
        if left is not None and right is not None:
            yield item, left, right


def training_rows(root, allowed, radius, max_words):
    for row in read_rows(root, "events", "train"):
        tokens = tokenize(row["text"])
        for event, anchor, trigger_end in anchors(tokens, row["events"]):
            kind = event["event_type"]
            gold = collections.defaultdict(set)
            for arg in event["participants"]:
                gold[(arg["start"], arg["end"])].add(arg["role"])
            for left, right in spans(tokens, anchor, trigger_end, radius, max_words):
                key = (tokens[left][1], tokens[right - 1][2])
                truth = gold.get(key)
                if not truth:
                    integer = int.from_bytes(
                        hashlib.blake2s(
                            f"{row['source_index']}:{anchor}:{left}:{right}".encode(), digest_size=2
                        ).digest(),
                        "big",
                    )
                    distance = abs(left - anchor)
                    if radius == RADIUS:
                        cutoff = 10500 if distance < 10 else 2900
                    elif distance < 10:
                        cutoff = 8400
                    else:
                        cutoff = 2450 if distance < 42 else 880
                    if integer >= cutoff:
                        continue
                effective = sorted(truth & set(allowed[kind])) if truth else ["O"]
                for label in effective:
                    yield features(tokens, left, right, anchor, trigger_end, kind), label


def fit(root, allowed, labels, radius, max_words):
    classifier = SGDClassifier(loss="log_loss", alpha=3e-5, random_state=1291, average=True)
    matrices = []
    rng = np.random.default_rng(1291)
    for batch in batched(training_rows(root, allowed, radius, max_words), 4096):
        X, y = features_matrix(batch, labels)
        matrices.append((X, y))
    for epoch in range(4):
        print(
            "role candidate epoch",
            epoch + 1,
            "span instances",
            sum(len(y) for _, y in matrices),
            flush=True,
        )
        for index in rng.permutation(len(matrices)):
            X, y = matrices[index]
            classifier.partial_fit(
                X, y, classes=np.arange(len(labels)), sample_weight=np.where(y == 0, 1.0, 1.8)
            )
    return classifier, sum(len(y) for _, y in matrices)


def ranked(tokens, anchor, trigger_end, kind, metadata, weights, offered=None):
    labels = metadata["labels"]
    if offered is None:
        offered = list(
            spans(tokens, anchor, trigger_end, metadata["radius"], metadata["max_words"])
        )
    if not offered:
        return {}
    X, _ = features_matrix(
        (
            (features(tokens, left, right, anchor, trigger_end, kind), "O")
            for left, right in offered
        ),
        labels,
    )
    value = logits(weights, X)
    for i, label in enumerate(labels):
        if i and label not in metadata["allowed_roles"].get(kind, []):
            value[:, i] = -1e6
    probability = softmax(value, axis=1)
    order = {}
    for index, label in enumerate(labels[1:], 1):
        if label in metadata["allowed_roles"].get(kind, []):
            order[label] = sorted(
                [
                    (float(probability[i, index]), tokens[left][1], tokens[right - 1][2])
                    for i, (left, right) in enumerate(offered)
                ],
                key=lambda row: (-row[0], row[1], row[2]),
            )
    return order


def select(ranked_rows, threshold, maximum):
    for role, choices in ranked_rows.items():
        accepted = []
        for score, start, end in choices:
            if score < threshold or len(accepted) >= maximum:
                break
            if any(start < right and left < end for left, right in accepted):
                continue
            accepted.append((start, end))
            yield start, end, role, score


def evaluate(documents, trigger, baseline, weights, metadata, configs, detected=False):
    gold = collections.defaultdict(set)
    old = collections.defaultdict(set)
    results = {config: collections.defaultdict(set) for config in configs}
    offered_gold = 0
    for row in documents:
        tokens = tokenize(row["text"])
        source = row["source_index"]
        for event in row["events"]:
            item = event["trigger"]
            key = (source, item["start"], item["end"], event["event_type"])
            for arg in event["participants"]:
                gold[arg["role"]].add((*key, arg["start"], arg["end"]))
        examples = row["events"]
        if detected:
            examples = [
                {"event_type": kind, "trigger": {"start": start, "end": end}}
                for start, end, kind in prediction(tokens, *trigger)
            ]
        for event, anchor, trigger_end in anchors(tokens, examples):
            kind = event["event_type"]
            item = event["trigger"]
            key = (source, item["start"], item["end"], kind)
            roles, role_weights = baseline
            window = roles["window_tokens"]
            left = max(0, anchor - window)
            for start, end, role in prediction(
                tokens[left : anchor + window + 1], roles, role_weights, anchor - left, kind
            ):
                old[role].add((*key, start, end))
            options = ranked(tokens, anchor, trigger_end, kind, metadata, weights)
            if not detected:
                candidates = {
                    (tokens[left][1], tokens[right - 1][2])
                    for left, right in spans(
                        tokens, anchor, trigger_end, metadata["radius"], metadata["max_words"]
                    )
                }
                offered_gold += len(
                    {
                        (arg["start"], arg["end"], arg["role"])
                        for arg in event["participants"]
                        if (arg["start"], arg["end"]) in candidates
                    }
                )
            for config in configs:
                for start, end, role, _ in select(options, *config):
                    results[config][role].add((*key, start, end))
    support = sum(map(len, gold.values()))
    return {
        "baseline": scores(old, gold),
        "candidate": {conf: scores(out, gold) for conf, out in results.items()},
        "candidate_oracle_recall": offered_gold / max(1, support) if not detected else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("processed", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--candidate-profile", choices=("local", "long-window"), default="local")
    args = parser.parse_args()
    root = args.processed
    roles = load(args.baseline / "roles/model.json")
    trigger = load(args.baseline / "events/model.json")
    allowed = roles[0]["allowed_roles"]
    labels = ["O"] + sorted(set(role for each in allowed.values() for role in each))
    radius, max_words = (
        (110, 12) if args.candidate_profile == "long-window" else (RADIUS, MAX_WORDS)
    )
    model, used = fit(root, allowed, labels, radius, max_words)
    args.output.mkdir(parents=True, exist_ok=True)
    metadata = {
        "task": "role_ranker",
        "version": "0.3.0" if args.candidate_profile == "local" else "0.4.0-experiment",
        "mode": "candidate_spans",
        "labels": labels,
        "allowed_roles": allowed,
        "radius": radius,
        "max_words": max_words,
    }
    weights = export(model, args.output, metadata)
    thresholds = (
        (0.15, 0.22, 0.30, 0.38, 0.46, 0.54, 0.62, 0.70, 0.78, 0.86)
        if radius == RADIUS
        else (0.03, 0.05, 0.08, 0.12, 0.17, 0.23, 0.31, 0.42, 0.55, 0.7)
    )
    configurations = [(p, k) for p in thresholds for k in (1, 2, 3)]
    dev = evaluate(
        read_rows(root, "events", "validation"), trigger, roles, weights, metadata, configurations
    )
    chosen = max(configurations, key=lambda key: dev["candidate"][key]["micro"]["f1"])
    print(
        "Development baseline",
        dev["baseline"]["micro"],
        "ranker",
        dev["candidate"][chosen]["micro"],
        chosen,
        flush=True,
    )
    evaluations = {
        "development_gold": {
            "baseline": dev["baseline"],
            "candidate": dev["candidate"][chosen],
            "candidate_oracle_recall": dev["candidate_oracle_recall"],
        }
    }
    for split, detected, name in [("test", False, "test_gold"), ("test", True, "test_predicted")]:
        data = evaluate(
            read_rows(root, "events", split), trigger, roles, weights, metadata, (chosen,), detected
        )
        evaluations[name] = {
            "baseline": data["baseline"],
            "candidate": data["candidate"][chosen],
            "candidate_oracle_recall": data["candidate_oracle_recall"],
        }
        print(
            name,
            "baseline",
            data["baseline"]["micro"],
            "ranker",
            data["candidate"][chosen]["micro"],
            flush=True,
        )
    path = args.output / "model.json"
    artifact = json.loads(path.read_text())
    artifact.update(threshold=chosen[0], max_per_role=chosen[1])
    path.write_text(json.dumps(artifact, separators=(",", ":")))
    (args.output / "evaluation.json").write_text(
        json.dumps(
            {
                "train_span_instances": used,
                "selection": {
                    "threshold": chosen[0],
                    "max_per_role": chosen[1],
                    "criterion": "development gold-trigger exact-span F1",
                },
                **evaluations,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
