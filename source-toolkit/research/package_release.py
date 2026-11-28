"""Package model and dataset repositories without redistributing upstream text."""

import hashlib
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from research.train import choose_split, rows

TASKS = ("evidence", "actors", "events")
SOURCES = {
    "evidence": (
        "VitaminC",
        "https://huggingface.co/datasets/tals/vitaminc",
        "be6febb761b0b2807687e61e0b5282e459df2fa0",
        "CC BY-SA 3.0",
    ),
    "actors": (
        "Few-NERD supervised",
        "https://huggingface.co/datasets/DFKI-SLT/few-nerd",
        "205f3e9c9f3577ea2561d43f2f62dc249ab92d5b",
        "CC BY-SA 4.0",
    ),
    "events": (
        "MAVEN-ARG v1.0",
        "https://github.com/THU-KEG/MAVEN-Argument",
        "MAVEN-Arg.zip",
        "See upstream terms. Redistribution permission for source text was not established.",
    ),
}


def read_json(path):
    return json.loads(path.read_text())


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def package_data(task, folder, processed, corpora, challenges):
    data = folder / "data"
    data.mkdir(parents=True, exist_ok=True)
    source = processed / task
    split_sizes = Counter()
    upstream_source = {"evidence": "vitamin", "actors": "few", "events": "maven"}[task]
    in_files = sorted(
        path
        for path in (corpora / upstream_source).iterdir()
        if path.is_file() and path.suffix != ".md"
    )
    manifest_files = {}
    for split in ("train", "validation", "test"):
        if task == "events" and split == "test":
            continue
        origin = (
            {row["source_index"]: choose_split(row) for row in rows(source, split)}
            if task == "events" and split == "validation"
            else None
        )
        manifest = source / f"{split}.manifest.jsonl"
        with manifest.open() as stream:
            for line in stream:
                item = json.loads(line)
                destination = origin[item["source_index"]] if origin is not None else split
                item["source_split"] = (
                    ("valid" if task == "events" else "dev")
                    if split == "validation" and task != "actors"
                    else split
                )
                item["split"] = destination
                manifest_files.setdefault(destination, []).append(item)
                split_sizes[destination] += 1
    for split, items in manifest_files.items():
        pq.write_table(pa.Table.from_pylist(items), data / f"{split}.parquet", compression="zstd")
    with (challenges / f"{task}.jsonl").open() as stream:
        challenge = list(map(json.loads, stream))
    pq.write_table(pa.Table.from_pylist(challenge), data / "challenge.parquet", compression="zstd")
    name, url, revision, license_text = SOURCES[task]
    provenance = {
        "upstream": name,
        "url": url,
        "revision": revision,
        "terms": license_text,
        "input_sha256": {path.name: checksum(path) for path in in_files},
        "published_manifest_rows": dict(split_sizes),
        "challenge_rows": len(challenge),
        "source_index": "Zero-based input row order within source_split.",
    }
    (folder / "provenance.json").write_text(json.dumps(provenance, indent=2))
    shutil.copy(source / "audit.json", folder / "audit.json")
    shutil.copy(challenges / f"{task}.jsonl", folder / "challenge.jsonl")
    counts = ", ".join(f"{key} {value:,}" for key, value in sorted(split_sizes.items()))
    notes = {
        "evidence": "Group checks cover wiki page, case, FEVER identifier, normalized claim and exact passage–claim hashes. The VitaminC canary is excluded. Released training sampled 72% deterministically from the audited train rows.",
        "actors": "The supervised partition uses single-space token reconstruction. Group checks use normalized token sequences. Article identity is unavailable. Training retains all mentions and subsamples background sentences and tokens deterministically.",
        "events": "All supported annotated train and validation documents passed span conversion. The official annotated validation file is divided by normalized title hash into development and test subsets. The official test file has withheld argument labels. Manifest rows include zero-target documents. Training role allowlists use observed nonempty roles per type, and preserve source event and entity mention identities during reconstruction.",
    }[task]
    (folder / "README.md").write_text(f"""---
language:
- en
license: other
pretty_name: TACITUS {task.title()} data
configs:
- config_name: reconstruction
  default: true
  data_files:
  - split: train
    path: data/train.parquet
  - split: validation
    path: data/validation.parquet
  - split: test
    path: data/test.parquet
- config_name: original_diagnostics
  data_files:
  - split: challenge
    path: data/challenge.parquet
---

# TACITUS {task.title()} data

Release v0.2.0. Reconstruction manifests cover **{counts}** source records from [{name}]({url}). The original challenge configuration contains **{len(challenge)}** author-created civic-domain diagnostics with expected labels or exact source spans. These diagnostics have no independent human review and were kept separate from upstream training.

## Reconstruct and audit

Download the source files at the revision recorded in `provenance.json`, verify their SHA-256 hashes, and run `research/prepare.py` from the [Source Lab repository](https://huggingface.co/spaces/Giuliocc/tacitus-source-lab/tree/main/toolkit). Or use `source_split` and zero-based `source_index` to select rows from upstream. `input_sha256` hashes JSON with the reconstructed source and optional claim. Manifest rows include annotation counts and hashed provenance. They exclude upstream passages and individual annotations.

{notes}

Upstream terms are listed in `provenance.json`. See `audit.json` for exclusions and label counts. Do not use the challenge split as a validated domain benchmark.
""")


def package_model(task, folder, trained):
    folder.mkdir(parents=True, exist_ok=True)
    model = trained / task
    for path in model.iterdir():
        if path.is_file():
            shutil.copy(path, folder / path.name)
    report = read_json(model / "evaluation.json")
    test = report["test"]
    sources = {
        "evidence": "pipeline_tag: text-classification",
        "actors": "pipeline_tag: token-classification",
        "events": "pipeline_tag: token-classification",
    }
    measure = (
        f"Test macro-F1 {test['macro_f1']:.3f} on {test['rows']:,} audited VitaminC pairs. At the development-selected threshold, test coverage was {test['coverage']:.1%} and accepted accuracy was {test['accepted_accuracy']:.1%}."
        if task == "evidence"
        else (
            f"Test exact span micro-F1 {test['micro']['f1']:.3f} over {test['micro']['support']:,} {('actor mentions' if task == 'actors' else 'event triggers')}."
        )
    )
    extra = ""
    if task == "events":
        shutil.copy(trained / "roles/model.json", folder / "roles.json")
        shutil.copy(trained / "roles/evaluation.json", folder / "roles-evaluation.json")
        role_report = read_json(trained / "roles/evaluation.json")["test"]["micro"]
        pipeline = read_json(model / "pipeline-evaluation.json")["micro"]
        extra = f"""
The role component uses a ±90-token trigger window and restricts output to observed per-type roles. Its exact-span micro-F1 is {role_report["f1"]:.3f} with gold triggers and {pipeline["f1"]:.3f} end-to-end. Participants are opt-in in the demo. Event assertion status is unknown. MAVEN-ARG's official labeled test remains unavailable. Our test partition is carved from its annotated development file before training.
"""
    if task == "evidence" and (trained / "neural/neural-adapter.json").exists():
        for name in ("neural-adapter.json", "neural-evaluation.json"):
            shutil.copy(trained / "neural" / name, folder / name)
        neural = read_json(trained / "neural/neural-evaluation.json")["test"]
        extra = f"""
The separately trained neural adapter reuses an unchanged quantized NLI encoder and fits only an adapter on 3,800 audited VitaminC pairs. Over a 1,400-pair matched test sample, macro-F1 was {neural["candidate"]["macro_f1"]:.3f} for the candidate, {neural["unchanged_doxa_macro_f1"]:.3f} for unchanged DOXA, and {neural["untouched_backbone_macro_f1"]:.3f} for the unchanged encoder. See `neural-evaluation.json` for calibration results. The browser Space uses the compact model. The neural adapter can run with the released CPU loader and its pinned upstream encoder.
"""
    (folder / "README.md").write_text(f"""---
language:
- en
{sources[task]}
tags:
- tacitus
- browser-inference
- cpu
datasets:
- Giuliocc/tacitus-{task}-data
---

# TACITUS {task.title()} Baseline v0.2.0

{measure} The compact candidate uses a trained feature-hashed linear model with 16-bit weights and a CPU/browser runtime. The training used {report["training_instances"]:,} examples or token instances per optimization pass. See `evaluation.json` for development candidate comparisons, test metrics, and per-class support.
{extra}
## Use

[TACITUS Source Lab](https://huggingface.co/spaces/Giuliocc/tacitus-source-lab) loads the model in your browser and analyzes new English passages locally. Download `model.json` for standalone use with `inference.js` in the Space source. The weight format is row-major signed little-endian int16 with per-row scales and bias. This format uses the provided runtime.

[source data and split audit](https://huggingface.co/datasets/Giuliocc/tacitus-{task}-data) · [training and evaluation code](https://huggingface.co/spaces/Giuliocc/tacitus-source-lab/tree/main/toolkit)
""")


if __name__ == "__main__":
    processed, corpora, challenges, trained, out = map(Path, sys.argv[1:6])
    for task in TASKS:
        package_data(task, out / f"{task}-data", processed, corpora, challenges)
        package_model(task, out / f"{task}-base", trained)
