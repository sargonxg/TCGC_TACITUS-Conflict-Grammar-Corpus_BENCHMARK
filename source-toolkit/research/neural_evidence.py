"""Fit a CPU neural-feature candidate against DOXA on the same held-out pairs."""

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import softmax
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from research.train import evidence_metrics, keep, rows

LABELS = ("supported", "contradicted", "insufficient_information")
SIZES = {"train": 3800, "validation": 1000, "test": 1400}


def load_verifier(folder):
    spec = importlib.util.spec_from_file_location("doxa_verifier", folder / "verifier.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def selection(root, split):
    # Deterministic pseudo-random sampling restricted to the matching audited partition.
    return sorted(
        (row for row in rows(root, split) if keep(row["input_sha256"] + ":neural", 0.08)),
        key=lambda row: row["input_sha256"],
    )[: SIZES[split]]


def matrices(verifier, encoder, examples, cache, split):
    if cache.exists():
        cached = np.load(cache, allow_pickle=False)
        if list(cached["identifiers"]) == [row["input_sha256"] for row in examples]:
            return cached["features"], cached["labels"]
    pairs = [(row["text"], row["claim"]) for row in examples]
    columns = []
    for start in range(0, len(pairs), 64):
        batch = pairs[start : start + 64]
        logits, _ = encoder.logits(batch, batch_size=8)
        columns.append(verifier.adapter_features(logits, batch))
        if start % 512 == 0:
            print(split, start, len(pairs), flush=True)
    X = np.vstack(columns)
    y = np.asarray([LABELS.index(row["label"]) for row in examples])
    np.savez(cache, features=X, labels=y, identifiers=[row["input_sha256"] for row in examples])
    return X, y


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("processed", type=Path)
    parser.add_argument("doxa", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    verifier = load_verifier(args.doxa)
    encoder = verifier.FrozenEncoder(threads=3)
    matrices_by_split = {}
    for split in SIZES:
        examples = selection(args.processed, split)
        cache = args.output / f"{split}-feature-cache.npz"
        matrices_by_split[split] = matrices(verifier, encoder, examples, cache, split)
        print(split, "features ready", flush=True)
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=300, random_state=1729))
    model.fit(*matrices_by_split["train"])
    dev_X, dev_y = matrices_by_split["validation"]
    dev_logits = model.decision_function(dev_X)
    tau = float(
        np.exp(
            minimize_scalar(
                lambda log_t: log_loss(dev_y, softmax(dev_logits / np.exp(log_t), axis=1)),
                bounds=(-2.0, 3.0),
                method="bounded",
            ).x
        )
    )
    confidence = softmax(dev_logits / tau, axis=1)
    threshold = 1.01
    for value in np.arange(0.45, 0.991, 0.01):
        mask = confidence.max(axis=1) >= value
        if mask.sum() >= 60 and (confidence[mask].argmax(axis=1) == dev_y[mask]).mean() >= 0.8:
            threshold = float(value)
            break
    test_X, test_y = matrices_by_split["test"]
    old = verifier.load_adapter(args.doxa / "adapter.json")
    raw_doxa = verifier.classify(old, test_X)
    ordered = [
        old["classes"].index(label)
        for label in ("supported", "contradicted", "insufficient_context")
    ]
    doxa = np.log(np.clip(raw_doxa[:, ordered], 1e-12, 1))
    nli = test_X[:, :3]
    test_values = model.decision_function(test_X)
    (args.output / "neural-evaluation.json").write_text(
        json.dumps(
            {
                "selection": "deterministic hash sample on separately audited VitaminC partitions",
                "splits": SIZES,
                "development": evidence_metrics(dev_logits, dev_y, list(LABELS), tau, threshold),
                "test": {
                    "candidate": evidence_metrics(
                        test_values, test_y, list(LABELS), tau, threshold
                    ),
                    "unchanged_doxa_macro_f1": f1_score(
                        test_y, doxa.argmax(axis=1), average="macro"
                    ),
                    "untouched_backbone_macro_f1": f1_score(
                        test_y, nli.argmax(axis=1), average="macro"
                    ),
                },
                "backbone_model": verifier.MODEL,
                "backbone_revision": verifier.REVISION,
            },
            indent=2,
        )
    )
    scaler, classifier = model.steps[0][1], model.steps[1][1]
    adapter = {
        "classes": list(LABELS),
        "features": list(verifier.FEATURES),
        "model_id": verifier.MODEL,
        "backbone_revision": verifier.REVISION,
        "weights": verifier.WEIGHTS,
        "mean": scaler.mean_.tolist(),
        "scale": scaler.scale_.tolist(),
        "coefficients": classifier.coef_.tolist(),
        "intercept": classifier.intercept_.tolist(),
        "temperature": tau,
        "threshold": threshold,
    }
    expected = softmax(test_values / tau, axis=1)
    actual = softmax(
        ((test_X - scaler.mean_) / scaler.scale_ @ classifier.coef_.T + classifier.intercept_)
        / tau,
        axis=1,
    )
    np.testing.assert_allclose(actual, expected, rtol=1e-9, atol=1e-12)
    (args.output / "neural-adapter.json").write_text(json.dumps(adapter, indent=2))
    print("Neural adapter results ready", flush=True)


if __name__ == "__main__":
    main()
