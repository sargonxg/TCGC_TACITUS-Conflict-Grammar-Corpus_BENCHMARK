"""Run the TACITUS neural adapter with a pinned frozen ONNX backbone."""

import argparse
import json
from pathlib import Path

import numpy as np
from verifier import FEATURES, REVISION, FrozenEncoder, adapter_features, softmax


def predict(passage, claim, adapter, encoder):
    if not passage.strip() or not claim.strip() or len(passage) > 12000 or len(claim) > 1500:
        raise ValueError(
            "Use a non-empty passage and claim within the documented character limits."
        )
    if adapter["features"] != list(FEATURES) or adapter["backbone_revision"] != REVISION:
        raise ValueError("Adapter and frozen encoder versions differ.")
    pairs = [(passage, claim)]
    values, windows = encoder.logits(pairs)
    features = (adapter_features(values, pairs) - np.asarray(adapter["mean"])) / np.asarray(
        adapter["scale"]
    )
    logits = features @ np.asarray(adapter["coefficients"]).T + np.asarray(adapter["intercept"])
    probabilities = softmax(logits / adapter["temperature"])[0]
    best = int(probabilities.argmax())
    return {
        "verdict": adapter["classes"][best],
        "scores": dict(zip(adapter["classes"], probabilities.tolist(), strict=True)),
        "review_required": bool(probabilities[best] < adapter["threshold"]),
        "calibration_source": "audited VitaminC development sample",
        "windows": windows[0],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("passage")
    parser.add_argument("claim")
    parser.add_argument(
        "--adapter", type=Path, default=Path(__file__).with_name("neural-adapter.json")
    )
    options = parser.parse_args()
    adapter = json.loads(options.adapter.read_text())
    print(json.dumps(predict(options.passage, options.claim, adapter, FrozenEncoder()), indent=2))


if __name__ == "__main__":
    main()
