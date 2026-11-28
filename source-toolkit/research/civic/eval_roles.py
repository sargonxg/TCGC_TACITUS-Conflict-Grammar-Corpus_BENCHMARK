"""Compare v0.2 token roles and v0.3 span ranking on the same civic cases."""

import json
import sys
from pathlib import Path

from research.event_pipeline import load
from research.role_ranker import evaluate


def assess(path, baseline, release):
    documents = [
        {**json.loads(line), "source_index": index}
        for index, line in enumerate(path.read_text().splitlines())
    ]
    role_ranker, weights = load(release / "model.json")
    triggers = load(baseline / "events/model.json")
    roles = load(baseline / "roles/model.json")
    config = (role_ranker["threshold"], role_ranker["max_per_role"])
    result = {"cases": len(documents)}
    for detected in (False, True):
        measured = evaluate(
            documents, triggers, roles, weights, role_ranker, [config], detected=detected
        )
        result["predicted_triggers" if detected else "gold_triggers"] = {
            "baseline": measured["baseline"],
            "candidate": measured["candidate"][config],
            "candidate_oracle_recall": measured["candidate_oracle_recall"],
        }
    return result


if __name__ == "__main__":
    path, baseline, release = map(Path, sys.argv[1:4])
    print(json.dumps(assess(path, baseline, release), indent=2))
