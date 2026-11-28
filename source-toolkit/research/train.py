"""Train CPU models and export quantized browser weights."""

import argparse
import base64
import collections
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.sparse import csr_matrix
from scipy.special import softmax
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import classification_report, f1_score, log_loss

from research.features import WIDTH, encode, evidence_features, token_features, tokenize

SEED = 1729


def rows(root, split):
    with (root / f"{split}.jsonl").open() as stream:
        for line in stream:
            yield json.loads(line)


def keep(key, ratio):
    number = int.from_bytes(hashlib.blake2s(str(key).encode(), digest_size=4).digest(), "big")
    return number / 2**32 < ratio


def choose_split(document):
    return "test" if keep(document["groups"][-1], 0.5) else "validation"


def read_rows(root, task, split):
    actual = "validation" if task in ("events", "roles") and split == "test" else split
    for row in rows(root, actual):
        if task in ("events", "roles") and split != "train" and choose_split(row) != split:
            continue
        yield row


def features_matrix(records, labels):
    columns, values, pointers = [], [], [0]
    targets = []
    for features, label in records:
        for slot, value in sorted(encode(features).items()):
            columns.append(slot)
            values.append(value)
        pointers.append(len(columns))
        targets.append(labels.index(label))
    return csr_matrix(
        (np.array(values, dtype="float32"), columns, pointers), shape=(len(targets), WIDTH)
    ), np.array(targets)


def batched(iterable, size):
    batch = []
    for item in iterable:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []
    if batch:
        yield batch


def dataset(root, task, split, mode, labels):
    for document in read_rows(root, task, split):
        if task == "evidence":
            # Keep all held-out pairs. Use a stable majority of the audited training pairs.
            if split == "train" and not keep(document["input_sha256"], 0.72):
                continue
            yield evidence_features(document["text"], document["claim"], mode), document["label"]
            continue
        if (
            task == "actors"
            and split == "train"
            and not document["mentions"]
            and not keep(document["source_index"], 0.45)
        ):
            continue
        for tokens, gold, anchor, event_type, _ in instances(document, task):
            for index, label in enumerate(gold):
                if label not in labels:
                    continue
                if split == "train" and label == "O":
                    ratio = {"actors": 0.30, "events": 0.12, "roles": 0.22}[task]
                    if not keep((document["source_index"], anchor, index), ratio):
                        continue
                yield token_features(tokens, index, mode, anchor, event_type), label


def aligned_tags(tokens, spans):
    by_start = {token[1]: index for index, token in enumerate(tokens)}
    by_end = {token[2]: index for index, token in enumerate(tokens)}
    tags = ["O"] * len(tokens)
    for left, right, kind in sorted(
        spans, key=lambda span: (span[0], -(span[1] - span[0]), span[2])
    ):
        start, end = by_start.get(left), by_end.get(right)
        if (
            start is None
            or end is None
            or start > end
            or any(tag != "O" for tag in tags[start : end + 1])
        ):
            continue
        tags[start] = "B:" + kind
        tags[start + 1 : end + 1] = ["I:" + kind] * (end - start)
    return tags


def instances(document, task):
    tokens = tokenize(document["text"])
    if task == "actors":
        spans = {(item["start"], item["end"], item["type"]) for item in document["mentions"]}
    elif task == "events":
        spans = {
            (item["trigger"]["start"], item["trigger"]["end"], item["event_type"])
            for item in document["events"]
        }
    else:
        starts = {token[1]: index for index, token in enumerate(tokens)}
        for event in document["events"]:
            trigger = event["trigger"]
            position = starts.get(trigger["start"])
            if position is None:
                continue
            start, end = max(0, position - 90), min(len(tokens), position + 91)
            window = tokens[start:end]
            spans = {(item["start"], item["end"], item["role"]) for item in event["participants"]}
            yield window, aligned_tags(window, spans), position - start, event["event_type"], spans
        return
    yield tokens, aligned_tags(tokens, spans), None, None, spans


def unpack(tokens, tags):
    result = set()
    previous = None
    for (_, start, end), tag in zip(tokens, tags, strict=True):
        if tag == "O":
            previous = None
            continue
        marker, kind = tag.split(":", 1)
        if marker == "I" and previous is not None and previous[2] == kind:
            result.remove(previous)
            previous = (previous[0], end, kind)
        else:
            previous = (start, end, kind)
        result.add(previous)
    return result


def scores(predicted, gold):
    keys = sorted(predicted.keys() | gold.keys())
    totals = np.zeros(3, dtype=int)
    per_type = {}
    for key in keys:
        a, b = predicted[key], gold[key]
        tp = len(a & b)
        counts = np.array([tp, len(a) - tp, len(b) - tp])
        totals += counts
        per_type[key] = stat(*map(int, counts))
    return {"micro": stat(*map(int, totals)), "per_type": per_type}


def stat(tp, fp, fn):
    return {
        "precision": tp / max(1, tp + fp),
        "recall": tp / max(1, tp + fn),
        "f1": 2 * tp / max(1, 2 * tp + fp + fn),
        "support": tp + fn,
        "predictions": tp + fp,
    }


def model_arrays(model):
    if isinstance(model, tuple):
        return model
    return model.coef_.astype("float32"), model.intercept_.astype("float32")


def logits(model, X):
    weight, bias = model_arrays(model)
    return np.asarray(X @ weight.T + bias)


def choose_tags(values, labels, margin, allowed=None):
    values[:, 0] += margin
    if allowed is not None:
        for column, label in enumerate(labels):
            if column and label[2:] not in allowed:
                values[:, column] = -np.inf
    return [labels[i] for i in values.argmax(axis=1)]


def span_evaluate(model, root, task, split, mode, labels, margins, allowed_roles):
    gold = collections.defaultdict(set)
    predictions = {margin: collections.defaultdict(set) for margin in margins}
    document_count = 0
    for document in read_rows(root, task, split):
        document_count += 1
        for instance_index, (tokens, _, anchor, kind, spans) in enumerate(
            instances(document, task)
        ):
            for start, end, label in spans:
                gold[label].add((document_count, instance_index, start, end))
            allowed = allowed_roles.get(kind) if task == "roles" else None
            X, _ = features_matrix(
                ((token_features(tokens, i, mode, anchor, kind), "O") for i in range(len(tokens))),
                labels,
            )
            matrix = logits(model, X)
            for margin in margins:
                tags = choose_tags(matrix.copy(), labels, margin, allowed)
                for start, end, label in unpack(tokens, tags):
                    predictions[margin][label].add((document_count, instance_index, start, end))
    return {
        margin: {"rows": document_count, **scores(pred, gold)}
        for margin, pred in predictions.items()
    }


def evidence_matrix(root, split, mode, labels):
    matrices, targets = [], []
    for batch in batched(dataset(root, "evidence", split, mode, labels), 8192):
        X, y = features_matrix(batch, labels)
        matrices.append(X)
        targets.append(y)
    from scipy.sparse import vstack

    return vstack(matrices), np.concatenate(targets)


def fit(root, task, mode, labels, epochs):
    model = SGDClassifier(
        loss="log_loss",
        penalty="l2",
        alpha=0.000025,
        random_state=SEED,
        average=True,
        learning_rate="optimal",
    )
    used = 0
    # Cache the sparse matrices for additional passes without repeating tokenization.
    prepared = []
    for batch in batched(dataset(root, task, "train", mode, labels), 8192):
        X, y = features_matrix(batch, labels)
        weight = np.where(y == 0, 1.0, 1.15) if task != "evidence" else np.ones(len(y))
        prepared.append((X, y, weight))
        used += len(y)
    rng = np.random.default_rng(SEED)
    for epoch in range(epochs):
        for index in rng.permutation(len(prepared)):
            X, y, weight = prepared[index]
            model.partial_fit(X, y, classes=np.arange(len(labels)), sample_weight=weight)
        print(task, mode, "epoch", epoch + 1, "training instances", used, flush=True)
    return model, used


def evidence_metrics(values, y, labels, temperature, threshold):
    probabilities = softmax(values / temperature, axis=1)
    prediction = probabilities.argmax(axis=1)
    accept = probabilities.max(axis=1) >= threshold
    return {
        "rows": len(y),
        "macro_f1": f1_score(y, prediction, average="macro"),
        "nll": log_loss(y, probabilities, labels=np.arange(len(labels))),
        "ece_10_bins": sum(
            float(mask.mean())
            * abs(
                float(probabilities.max(axis=1)[mask].mean())
                - float((prediction[mask] == y[mask]).mean())
            )
            for low in np.arange(0.0, 1.0, 0.1)
            if (
                mask := (
                    (probabilities.max(axis=1) >= low)
                    & (probabilities.max(axis=1) < low + 0.1000001)
                )
            ).any()
        ),
        "coverage": float(accept.mean()),
        "accepted_accuracy": float((prediction[accept] == y[accept]).mean())
        if accept.any()
        else None,
        "per_label": classification_report(
            y, prediction, target_names=labels, output_dict=True, zero_division=0
        ),
    }


def export(model, folder, metadata):
    weight, bias = model_arrays(model)
    scales = np.maximum(np.abs(weight).max(axis=1), 1e-8) / 32767
    quantized = np.rint(weight / scales[:, None]).astype("<i2")
    restored = (quantized.astype(np.float32) * scales[:, None], bias)
    metadata.update(
        width=WIDTH,
        scale=scales.tolist(),
        bias=bias.tolist(),
        encoding="row-major-signed-int16-little-endian-base64",
        max_weight_rounding_error=float(np.max(np.abs(weight - restored[0]))),
    )
    (folder / "model.json").write_text(
        json.dumps(
            {**metadata, "weights": base64.b64encode(quantized.tobytes()).decode()},
            separators=(",", ":"),
        )
    )
    return restored


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("evidence", "actors", "events", "roles"))
    parser.add_argument("processed", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    task = args.task
    root = args.processed / ("events" if task == "roles" else task)
    folder = args.output / task
    folder.mkdir(parents=True, exist_ok=True)
    audit = json.loads((root / "audit.json").read_text())
    allowed = {key: sorted(value) for key, value in audit.get("train_role_counts", {}).items()}
    if task == "evidence":
        labels = ["supported", "contradicted", "insufficient_information"]
    else:
        kinds = (
            sorted({label for group in allowed.values() for label in group})
            if task == "roles"
            else sorted(audit["train"]["label_counts"])
        )
        labels = ["O"] + [f"{prefix}:{kind}" for kind in kinds for prefix in ("B", "I")]
    modes = (
        ("hypothesis", "pair")
        if task == "evidence"
        else (("context",) if task == "roles" else ("lexical", "context"))
    )
    candidates = {}
    for mode in modes:
        model, used = fit(root, task, mode, labels, 3 if task != "roles" else 4)
        if task == "evidence":
            X, y = evidence_matrix(root, "validation", mode, labels)
            values = logits(model, X)
            tau = math.exp(
                minimize_scalar(
                    lambda log_t: log_loss(y, softmax(values / math.exp(log_t), axis=1)),
                    bounds=(-2, 3),
                    method="bounded",
                ).x
            )
            probabilities = softmax(values / tau, axis=1)
            choices = []
            for threshold in np.arange(0.45, 0.991, 0.01):
                accepted = probabilities.max(axis=1) >= threshold
                if (
                    accepted.sum() >= 100
                    and (probabilities[accepted].argmax(axis=1) == y[accepted]).mean() >= 0.8
                ):
                    choices.append(float(threshold))
            threshold = min(choices) if choices else 1.01
            report = evidence_metrics(values, y, labels, tau, threshold)
            tuning = {"temperature": tau, "threshold": threshold}
            ranking = report["macro_f1"]
        else:
            results = span_evaluate(
                model,
                root,
                task,
                "validation",
                mode,
                labels,
                (0.0, 0.5, 1.0, 1.5, 2.0, 2.5),
                allowed,
            )
            margin = max(results, key=lambda key: results[key]["micro"]["f1"])
            report = results[margin]
            tuning = {"negative_margin": margin}
            ranking = report["micro"]["f1"]
        candidates[mode] = (ranking, model, used, report, tuning)
        print(task, mode, "development F1", ranking, flush=True)
    # The Evidence release always evaluates the source-aware model as the product candidate.
    # A hypothesis-only run is an ablation and never answers passage/claim requests.
    mode = "pair" if task == "evidence" else max(candidates, key=lambda key: candidates[key][0])
    rank, model, used, valid, tuning = candidates[mode]
    restored = export(
        model,
        folder,
        {
            "task": task,
            "version": "0.2.0",
            "labels": labels,
            "mode": mode,
            **tuning,
            **({"allowed_roles": allowed, "window_tokens": 90} if task == "roles" else {}),
        },
    )
    if task == "evidence":
        X, y = evidence_matrix(root, "test", mode, labels)
        test = evidence_metrics(
            logits(restored, X), y, labels, tuning["temperature"], tuning["threshold"]
        )
    else:
        test = span_evaluate(
            restored, root, task, "test", mode, labels, (tuning["negative_margin"],), allowed
        )[tuning["negative_margin"]]
    report = {
        "mode": mode,
        "training_instances": used,
        "seed": SEED,
        "development": valid,
        "test": test,
        "selection": {
            key: {"f1": value[0], "training_instances": value[2], "tuning": value[4]}
            for key, value in candidates.items()
        },
        **tuning,
    }
    (folder / "evaluation.json").write_text(json.dumps(report, indent=2))
    print(task, "test", test.get("micro", test.get("macro_f1")), flush=True)


if __name__ == "__main__":
    main()
