"""Generate numeric parity fixtures from the released weights."""

import json
import sys
from pathlib import Path

from research.event_pipeline import load
from research.features import evidence_features, token_features, tokenize
from research.train import features_matrix, logits

root = Path(sys.argv[1])
text = "🗳️ Inés Álvarez did not attend. She would appear later at Río’s office in León."
claim = "Inés Álvarez attended."
tokens = tokenize(text)
checks = []
for task in ("evidence", "actors", "events", "roles"):
    model, weights = load(root / task / "model.json")
    args = [4, 9, "Request"] if task == "roles" else [4, None, None]
    features = (
        evidence_features(text, claim, model["mode"])
        if task == "evidence"
        else token_features(tokens, *args[:1], model["mode"], *args[1:])
    )
    X, _ = features_matrix([(features, model["labels"][0])], model["labels"])
    checks.append(
        {
            "task": task,
            "text": text,
            "claim": claim,
            "tokenization": tokens,
            "args": args,
            "logits": logits(weights, X)[0].tolist(),
        }
    )
print(json.dumps(checks, ensure_ascii=False))
