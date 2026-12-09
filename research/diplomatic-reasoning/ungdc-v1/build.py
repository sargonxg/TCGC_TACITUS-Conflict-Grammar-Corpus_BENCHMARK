#!/usr/bin/env python3
"""Rebuild TACITUS UNGDC v1 from the three Harvard Dataverse V14 inputs.
No automatic training admission; lexical cues are nominations, not labels.
"""

import argparse
import collections
import gzip
import hashlib
import json
import re
import tarfile
from pathlib import Path

import openpyxl

DOI = "https://doi.org/10.7910/DVN/0TJX8Y"
CITATION = (
    'Jankin, Slava; Baturo, Alexander; Dasandi, Niheer, 2017, "United Nations General Debate '
    'Corpus 1946-2025", https://doi.org/10.7910/DVN/0TJX8Y, Harvard Dataverse, V14'
)
LICENSE = "https://creativecommons.org/publicdomain/zero/1.0/"
HISTORICAL_END = 2018
DEVELOPMENT_END = 2021
EVALUATION_END = 2023
AUDIO_TRANSCRIPT_YEAR = 2025
MIXED_TRANSCRIPT_YEAR = 2024
EXPECTED_SPEECH_COUNT = 11141
NAME = re.compile(r"TXT/Session (\d+) - (\d{4})/([A-Za-z0-9]+)_(\d+)_(\d{4})\.txt")
RULES = {
    "conditionality": r"\b(?:provided that|subject to|on condition that|only if|unless)\b",
    "commitment": (
        r"\b(?:commit ourselves to|we (?:hereby )?commit to|we pledge to"
        r"|we undertake to|we reaffirm our commitment to)\b"
    ),
    "expressed_support": (
        r"\b(?:we (?:fully |strongly )?support|we (?:warmly )?welcome"
        r"|we endorse)\b"
    ),
    "request": r"\b(?:we call (?:upon|on)|we urge|we appeal to|we request)\b",
    "opposition": r"\b(?:we (?:firmly |strongly )?oppose|we reject|we condemn|we cannot accept)\b",
    "announced_intention": r"\b(?:we intend to|we plan to|we will seek to|we are prepared to)\b",
    "normative_position": (
        r"\b(?:must be respected|must be protected|should be respected"
        r"|has the right to|have the right to)\b"
    ),
    "reported_action": (
        r"\b(?:we have signed|we have ratified|we have adopted|we have established"
        r"|we have implemented)\b"
    ),
    "constraint": (
        r"\b(?:cannot afford|lack of resources|limited resources"
        r"|financial constraints|in the absence of)\b"
    ),
    "attribution": (
        r"\b(?:as (?:the|our) .{1,50}? (?:stated|said|noted)|according to"
        r"|as stated by|as reported by)\b"
    ),
    "uncertainty": (
        r"\b(?:it remains unclear|we do not know|we cannot predict"
        r"|it is difficult to assess|it remains to be seen)\b"
    ),
    "temporal_change": (
        r"\b(?:no longer|since last year|in the past year|has changed|have changed"
        r"|for the first time)\b"
    ),
}
PATTERNS = {k: re.compile(v.replace(" ", r"\s+")) for k, v in RULES.items()}
PREFIXES = {
    "conditionality": ["provided", "subject", "on", "only", "unless"],
    "commitment": ["commit", "we"],
    "expressed_support": ["we"],
    "request": ["we"],
    "opposition": ["we"],
    "announced_intention": ["we"],
    "normative_position": ["must", "should", "has", "have"],
    "reported_action": ["we"],
    "constraint": ["cannot", "lack", "limited", "financial", "in"],
    "attribution": ["as", "according"],
    "uncertainty": ["it", "we"],
    "temporal_change": ["no", "since", "in", "has", "have", "for"],
}
PREFIX_INDEX = collections.defaultdict(list)
for k, words in PREFIXES.items():
    for word in words:
        PREFIX_INDEX[word].append(k)
PREFIX_RE = re.compile(r"\b(?:" + "|".join(sorted(PREFIX_INDEX, key=len, reverse=True)) + r")\b")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def filehash(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def dump(f, r):
    f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")


def split(year):
    return (
        "historical_pool"
        if year <= HISTORICAL_END
        else "development_reserve"
        if year <= DEVELOPMENT_END
        else "evaluation_reserve"
        if year <= EVALUATION_END
        else "method_shift_reserve"
    )


def method(year):
    return (
        "audio_simultaneous_interpretation_whisper"
        if year == AUDIO_TRANSCRIPT_YEAR
        else "mixed_pdf_ocr_machine_translation_audio"
        if year == MIXED_TRANSCRIPT_YEAR
        else "publisher_processed_official_written_transcripts"
    )

def load_speaker_metadata(xlsx):
    book = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    ws = book["Sheet1"]
    metadata = collections.defaultdict(list)
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        y, s, c, country, speaker, post = row[:6]
        if y is None:
            continue
        metadata[(str(c).strip() if c is not None else None, int(s), int(y))].append(
            {"workbook_row": i, "country": country, "speaker": speaker, "post": post}
        )
    book.close()
    return metadata


def load_speeches(archive):
    # Read the archive once, never extract paths to the filesystem.
    docs = {}
    ignored = 0
    with tarfile.open(archive, "r:gz") as tar:
        for member in tar:
            m = NAME.fullmatch(member.name)
            if not member.isfile() or not m:
                ignored += 1
                continue
            ds, dy, c, s, y = m.groups()
            s = int(s)
            y = int(y)
            if (int(ds), int(dy)) != (s, y) or s != y - 1945:
                raise ValueError(member.name)
            key = (c, s, y)
            if key in docs:
                raise ValueError(f"duplicate filename identity: {key}")
            raw = tar.extractfile(member).read()
            text = raw.decode("utf-8", errors="strict")
            docs[key] = (member.name, raw, text)
    assert len(docs) == EXPECTED_SPEECH_COUNT, len(docs)
    return docs, ignored


def write_corpus(out, docs, metadata):
    hashes = collections.Counter(sha(raw) for _, raw, _ in docs.values())
    year_counts = collections.Counter()
    split_counts = collections.Counter()
    joins = collections.Counter()
    cue_counts = collections.Counter()
    cue_splits = collections.Counter()
    candidate_ids = set()
    duplicate_ids = []
    empty = []
    n = 0
    chars = 0
    # Candidate excerpts are exact contiguous spans around cue matches. No sentence-boundary
    # inference.
    with (
        gzip.open(
            out / "speeches.jsonl.gz", "wt", encoding="utf-8", newline="\n", compresslevel=3
        ) as sf,
        gzip.open(
            out / "review_candidates.jsonl.gz",
            "wt",
            encoding="utf-8",
            newline="\n",
            compresslevel=3,
        ) as cf,
    ):
        for (c, s, y), (path, raw, text) in sorted(docs.items(), key=lambda z: (z[0][2], z[0][0])):
            did = f"ungdc-v14:{c}:{s}:{y}"
            h = sha(raw)
            matches = metadata.get((c, s, y), [])
            status = "missing" if not matches else "unique" if len(matches) == 1 else "ambiguous"
            joins[status] += 1
            partition = split(y)
            isdup = hashes[h] > 1
            is_empty = not text.strip()
            if isdup:
                duplicate_ids.append(did)
            if is_empty:
                empty.append(did)
            if isdup or is_empty:
                partition = "quarantine"
            year_counts[y] += 1
            split_counts[partition] += 1
            chars += len(text)
            record = {
                "id": did,
                "country_code_source": c,
                "session": s,
                "year": y,
                "archive_path": path,
                "source_sha256": h,
                "text": text,
                "speaker_metadata_status": status,
                "speaker_metadata_candidates": matches,
                "source_doi": DOI,
                "source_version": "14.0",
                "source_license": "CC0-1.0",
                "transcript_method": method(y),
                "partition": partition,
                "training_eligible": False,
            }
            dump(sf, record)
            if is_empty or isdup:
                continue
            # Match across source line-wraps via regex whitespace substitution, with raw offsets
            # retained.
            lower = text.lower()
            if len(lower) != len(text):
                lower = text.translate(
                    str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")
                )
            by_family = collections.defaultdict(list)
            for prefix in PREFIX_RE.finditer(lower):
                for family in PREFIX_INDEX[prefix.group()]:
                    hit = PATTERNS[family].match(lower, prefix.start())
                    if hit:
                        by_family[family].append(hit)
            for family, hits in by_family.items():
                # At most one nomination per family per speech, selected deterministically rather
                # than first occurrence.
                if not hits:
                    continue
                hit = min(hits, key=lambda h: sha(f"{did}:{family}:{h.start()}".encode()))
                start = max(0, hit.start() - 260)
                end = min(len(text), hit.end() + 360)
                excerpt = text[start:end]
                cid = f"{did}:{family}:{hit.start()}"
                assert (
                    cid not in candidate_ids
                    and excerpt[hit.start() - start : hit.end() - start]
                    == text[hit.start() : hit.end()]
                )
                candidate_ids.add(cid)
                cue_counts[family] += 1
                cue_splits[partition] += 1
                n += 1
                dump(
                    cf,
                    {
                        "id": cid,
                        "document_id": did,
                        "country_code_source": c,
                        "year": y,
                        "session": s,
                        "archive_path": path,
                        "source_sha256": h,
                        "source_doi": DOI,
                        "source_version": "14.0",
                        "source_license": "CC0-1.0",
                        "transcript_method": method(y),
                        "partition": partition,
                        "excerpt": excerpt,
                        "excerpt_start": start,
                        "excerpt_end": end,
                        "cue": text[hit.start() : hit.end()],
                        "cue_start": hit.start(),
                        "cue_end": hit.end(),
                        "cue_family": family,
                        "annotation_status": "lexical_nomination_only",
                        "semantic_label": None,
                        "review_status": "pending",
                        "training_eligible": False,
                        "gold_eligible": False,
                    },
                )
    return {
        "year_counts": year_counts,
        "split_counts": split_counts,
        "joins": joins,
        "cue_counts": cue_counts,
        "cue_splits": cue_splits,
        "duplicate_ids": duplicate_ids,
        "empty": empty,
        "n": n,
        "chars": chars,
    }


def write_unmatched(out, docs, metadata):
    with gzip.open(out / "speaker_unmatched.jsonl.gz", "wt", encoding="utf-8") as f:
        for key, items in sorted(metadata.items(), key=lambda z: str(z[0])):
            if key not in docs:
                dump(
                    f,
                    {
                        "country_code_source": key[0],
                        "session": key[1],
                        "year": key[2],
                        "metadata_candidates": items,
                    },
                )


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--inputs", type=Path, required=True)
    a.add_argument("--out", type=Path, required=True)
    args = a.parse_args()
    src, out = args.inputs, args.out
    out.mkdir(parents=True, exist_ok=True)
    archive = src / "UNGDC_1946-2025.tar.gz"
    xlsx = src / "Speakers_by_session.xlsx"
    readme = src / "README.txt"
    metadata = load_speaker_metadata(xlsx)
    docs, ignored = load_speeches(archive)
    stats = write_corpus(out, docs, metadata)
    write_unmatched(out, docs, metadata)
    receipt = {
        "source_citation": CITATION,
        "license_url": LICENSE,
        "input_sha256": {p.name: filehash(p) for p in (archive, xlsx, readme)},
        "speech_count": len(docs),
        "source_country_codes": len({c for c, s, y in docs}),
        "year_counts": dict(sorted(stats["year_counts"].items())),
        "speaker_workbook_rows": sum(map(len, metadata.values())),
        "speaker_metadata_key_count": len(metadata),
        "speaker_join_status": dict(stats["joins"]),
        "unmatched_metadata_keys": sum(k not in docs for k in metadata),
        "duplicate_metadata_keys": sum(len(v) > 1 for v in metadata.values()),
        "exact_duplicate_speech_ids": stats["duplicate_ids"],
        "empty_speech_ids": stats["empty"],
        "total_unicode_characters": stats["chars"],
        "ignored_archive_members": ignored,
        "partition_counts": dict(stats["split_counts"]),
        "candidate_count": stats["n"],
        "candidate_counts_by_cue": dict(stats["cue_counts"]),
        "candidate_counts_by_partition": dict(stats["cue_splits"]),
        "independent_human_reviews": 0,
        "semantic_labels": 0,
        "training_eligible": 0,
        "gold_eligible": 0,
    }
    receipt["output_sha256"] = {p.name: filehash(p) for p in sorted(out.glob("*.jsonl.gz"))}
    (out / "receipt.json").write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                k: v
                for k, v in receipt.items()
                if k
                not in (
                    "year_counts",
                    "exact_duplicate_speech_ids",
                    "input_sha256",
                    "output_sha256",
                )
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
