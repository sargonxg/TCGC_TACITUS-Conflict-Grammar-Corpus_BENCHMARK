"""Evaluate selective distant role proposals with a frozen local ranker."""

import argparse
import collections
import json
from pathlib import Path

from research.event_pipeline import load, prediction
from research.features import tokenize
from research.role_ranker import anchors, ranked, select, spans
from research.train import read_rows, scores

# Zero additions represents the released model, including its threshold and limit.
PROFILES = ((0.0, 0), (0.3, 1), (0.5, 1), (0.7, 1), (0.85, 1), (0.95, 1))


def mentions(tokens, anchor, finish, local, distant):
    """Offer distant spans whose normalized surface form occurs near the trigger."""
    local_spans = list(spans(tokens, anchor, finish, local["radius"], local["max_words"]))
    norm = [word.lower() for word, _, _ in tokens]
    local_words = {
        tuple(norm[left:right])
        for left, right in local_spans
        if right - left >= 2 or tokens[left][0][:1].isupper()
    }
    offered = []
    for left, right in spans(tokens, anchor, finish, distant["radius"], distant["max_words"]):
        if max(anchor - left, right - anchor - 1) <= local["radius"]:
            continue
        if tuple(norm[left:right]) in local_words:
            offered.append((left, right))
    return offered


def assess(documents, detectors, baseline, distant, configs):
    gold = collections.defaultdict(set)
    outputs = {cfg: collections.defaultdict(set) for cfg in configs}
    detected_count = 0
    extra_candidates = 0
    for row in documents:
        text = row["text"]
        doc = row["source_index"]
        tokens = tokenize(text)
        for event in row["events"]:
            trigger = event["trigger"]
            key = (doc, trigger["start"], trigger["end"], event["event_type"])
            for arg in event["participants"]:
                gold[arg["role"]].add((*key, arg["start"], arg["end"]))
        events = [
            {"event_type": kind, "trigger": {"start": left, "end": right}}
            for left, right, kind in prediction(tokens, *detectors)
        ]
        local, local_weights = baseline
        wider, wider_weights = distant
        for event, a, b in anchors(tokens, events):
            detected_count += 1
            kind = event["event_type"]
            trig = event["trigger"]
            key = (doc, trig["start"], trig["end"], kind)
            old = list(
                select(
                    ranked(tokens, a, b, kind, local, local_weights),
                    local["threshold"],
                    local["max_per_role"],
                )
            )
            existing = {(left, right, label) for left, right, label, _ in old}
            offered = mentions(tokens, a, b, local, wider)
            extra_candidates += len(offered)
            further = ranked(tokens, a, b, kind, wider, wider_weights, offered=offered)
            for config, output in outputs.items():
                threshold, maximum = config
                for left, right, label in existing:
                    output[label].add((*key, left, right))
                if not maximum:
                    continue
                for left, right, label, _ in select(further, threshold, maximum):
                    output[label].add((*key, left, right))
    return (
        {config: scores(output, gold) for config, output in outputs.items()},
        {"detected_triggers": detected_count, "extra_spans_before_scoring": extra_candidates},
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("processed", type=Path)
    cli.add_argument("trigger", type=Path)
    cli.add_argument("local", type=Path)
    cli.add_argument("wide", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    triggers, baseline, distant = (load(path) for path in (args.trigger, args.local, args.wide))
    dev, dev_counts = assess(
        read_rows(args.processed, "events", "validation"), triggers, baseline, distant, PROFILES
    )
    chosen = max(PROFILES, key=lambda p: dev[p]["micro"]["f1"])
    print(
        "Development",
        chosen,
        {str(p): round(m["micro"]["f1"], 6) for p, m in dev.items()},
        flush=True,
    )
    test_profiles = tuple(dict.fromkeys((PROFILES[0], chosen)))
    test, test_counts = assess(
        read_rows(args.processed, "events", "test"), triggers, baseline, distant, test_profiles
    )
    args.output.write_text(
        json.dumps(
            {
                "method": "Preserve local predictions and optionally add at most one distant span per role with a repeated normalized surface form near the same trigger.",
                "selection": {
                    "threshold": chosen[0],
                    "max_additions_per_role": chosen[1],
                    "metric": "development detected-trigger exact span-and-role F1",
                },
                "development_counts": dev_counts,
                "holdout_counts": test_counts,
                "development": [
                    {"threshold": p[0], "max_additions_per_role": p[1], "metrics": s}
                    for p, s in dev.items()
                ],
                "holdout_baseline": test[PROFILES[0]],
                "holdout_selected": test[chosen],
            },
            indent=2,
        )
        + "\n"
    )
    print("Holdout", test[chosen]["micro"], flush=True)


if __name__ == "__main__":
    main()
