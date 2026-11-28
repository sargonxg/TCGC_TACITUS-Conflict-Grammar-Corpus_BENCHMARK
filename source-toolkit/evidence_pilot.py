"""Train and reload a small CPU compatibility checkpoint on synthetic fixtures."""

import argparse
import json
from pathlib import Path

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from tacitus_nlp import Evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    torch.manual_seed(17)
    engine = Evidence.from_pretrained()
    model = engine.model
    rows = [
        json.loads(line)
        for line in (Path(__file__).parent / "fixtures/evidence.jsonl").read_text().splitlines()
    ]
    indexes = {label: i for i, label in engine.labels.items()}
    batch = engine.tokenizer(
        [row["text"] for row in rows],
        [row["claim"] for row in rows],
        padding=True,
        return_tensors="pt",
    )
    targets = torch.tensor([indexes[row["label"]] for row in rows])
    model.requires_grad_(False)
    model.classifier.requires_grad_(True)
    before = model.classifier.weight.detach().clone()
    optimizer = torch.optim.AdamW(model.classifier.parameters(), lr=1e-4)
    loss = model(**batch, labels=targets).loss
    loss.backward()
    optimizer.step()
    delta = torch.max(torch.abs(before - model.classifier.weight)).item()
    if delta <= 0:
        raise RuntimeError("The classifier did not update.")
    model.config.id2label = engine.labels
    model.config.label2id = indexes
    model.save_pretrained(args.output)
    engine.tokenizer.save_pretrained(args.output)
    restored = AutoModelForSequenceClassification.from_pretrained(args.output).eval()
    tokenizer = AutoTokenizer.from_pretrained(args.output)
    with torch.inference_mode():
        tokens = tokenizer(
            [row["text"] for row in rows],
            [row["claim"] for row in rows],
            padding=True,
            return_tensors="pt",
        )
        torch.testing.assert_close(model(**batch).logits, restored(**tokens).logits)
    if restored.config.id2label != engine.labels or restored.config.label2id != indexes:
        raise RuntimeError("Label order changed during save/reload.")
    report = {
        "mode": "CPU compatibility smoke test on three synthetic rows",
        "model_revision": engine.source["revision"],
        "seed": 17,
        "optimizer_steps": 1,
        "initial_loss": loss.item(),
        "max_classifier_weight_delta": delta,
        "same_logits_after_reload": True,
        "label_mapping": engine.labels,
    }
    (args.output / "pilot-report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
