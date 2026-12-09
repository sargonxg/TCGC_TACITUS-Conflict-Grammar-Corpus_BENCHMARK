"""Hash-pinned UNGDC V14 archive reader and portable exact-coverage reconstruction."""

import argparse
import hashlib
import itertools
import json
import re
import tarfile
from pathlib import Path, PurePosixPath

PIN = "55077dccf7242cdf544aa95c4797c68e443b0c37344c9c112a2e2392ddfcf8e5"
DOI = "https://doi.org/10.7910/DVN/0TJX8Y"
LICENSE = "CC0-1.0"
QUESTION = "Which requested exact quotations occur in their corresponding supplied excerpts?"
MEMBER = re.compile(r"TXT/Session (\d+) - (\d{4})/([A-Z0-9]+)_(\d+)_(\d{4})\.txt")
ID = re.compile(r"ungdc-v14:[A-Z0-9]+:\d+:\d{4}")
MAX_MEMBERS = 25000
MAX_MEMBER_BYTES = 2_000_000
MAX_TOTAL_BYTES = 256_000_000
EXPECTED_DOCUMENTS = 11141
FIRST_YEAR = 1946
LAST_YEAR = 2025
SESSION_OFFSET = 1945
PAIR_COUNT = 2
PAIR_KEYS = {
    "document_id",
    "source_sha256",
    "positive_start",
    "positive_end",
    "alternative_start",
    "alternative_end",
    "quote_start",
    "quote_end",
}
ROW_KEYS = {
    "group_id",
    "pairs",
    "source_doi",
    "source_license",
    "training_eligible",
    "gold_eligible",
}
LABELS = ("neither", "second_only", "first_only", "both")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_archive(path, wanted, *, expected_sha=PIN, expected_documents=EXPECTED_DOCUMENTS):
    """Never extract files. Bound member count/size and inspect all source identities."""
    documents = {}
    identities = set()
    paths = set()
    total = 0
    with Path(path).open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == expected_sha, "archive hash")
        stream.seek(0)
        with tarfile.open(fileobj=stream, mode="r|gz") as archive:
            for index, member in enumerate(archive, 1):
                require(index <= MAX_MEMBERS, "member count limit")
                name = member.name
                parts = PurePosixPath(name).parts
                require(
                    bool(parts)
                    and not name.startswith("/")
                    and ".." not in parts
                    and "\\" not in name
                    and ":" not in name,
                    "unsafe member path",
                )
                require(name not in paths, "duplicate member path")
                paths.add(name)
                require(member.isfile() or member.isdir(), "unsupported member type")
                require(0 <= member.size <= MAX_MEMBER_BYTES, "member size limit")
                total += member.size
                require(total <= MAX_TOTAL_BYTES, "total size limit")
                if member.isdir():
                    continue
                if any(part.startswith("._") for part in parts) or parts[-1].startswith("."):
                    continue
                match = MEMBER.fullmatch(name)
                require(match is not None, "unexpected file: " + name)
                session, year, code, file_session, file_year = match.groups()
                require(
                    int(session) == int(file_session) == int(year) - SESSION_OFFSET
                    and year == file_year
                    and FIRST_YEAR <= int(year) <= LAST_YEAR,
                    "identity mismatch",
                )
                key = f"ungdc-v14:{code}:{int(session)}:{year}"
                require(key not in identities and member.size > 0, "duplicate or empty source")
                identities.add(key)
                if key in wanted:
                    raw = archive.extractfile(member).read(MAX_MEMBER_BYTES + 1)
                    require(len(raw) == member.size, "truncated source")
                    documents[key] = (
                        raw.decode("utf-8", errors="strict"),
                        hashlib.sha256(raw).hexdigest(),
                    )
    require(len(identities) == expected_documents, "source count mismatch")
    require(set(documents) == wanted, "missing requested source")
    return documents


def validate_index(rows):
    groups = set()
    documents = set()
    require(bool(rows), "empty index")
    for row in rows:
        require(set(row) == ROW_KEYS, "unexpected row fields")
        gid = row["group_id"]
        require(isinstance(gid, str) and gid and gid not in groups, "duplicate or invalid group")
        groups.add(gid)
        require(row["source_doi"] == DOI and row["source_license"] == LICENSE, "source rights")
        require(row["training_eligible"] is False and row["gold_eligible"] is False, "eligibility")
        require(isinstance(row["pairs"], list) and len(row["pairs"]) == PAIR_COUNT, "pair count")
        for pair in row["pairs"]:
            require(set(pair) == PAIR_KEYS, "unexpected pair fields")
            doc = pair["document_id"]
            require(
                isinstance(doc, str) and ID.fullmatch(doc) and doc not in documents,
                "invalid or reused source identity",
            )
            documents.add(doc)
            require(
                isinstance(pair["source_sha256"], str)
                and re.fullmatch(r"[0-9a-f]{64}", pair["source_sha256"]),
                "source hash",
            )
            values = [
                pair[k]
                for k in (
                    "positive_start",
                    "positive_end",
                    "alternative_start",
                    "alternative_end",
                    "quote_start",
                    "quote_end",
                )
            ]
            require(all(type(v) is int for v in values), "offset type")
            a, b, c, d, e, f = values
            require(
                0 <= a <= e < f <= b and 0 <= c < d and b - a == d - c and (b <= c or d <= a),
                "span constraints",
            )
    return documents


def reconstruct(rows, documents):
    require(validate_index(rows) == set(documents), "document set mismatch")
    for row in sorted(rows, key=lambda r: r["group_id"]):
        parts = []
        for pair in row["pairs"]:
            text, digest = documents[pair["document_id"]]
            require(
                digest == pair["source_sha256"] == hashlib.sha256(text.encode()).hexdigest(),
                "document hash mismatch",
            )
            a, b, c, d, e, f = (
                pair[k]
                for k in (
                    "positive_start",
                    "positive_end",
                    "alternative_start",
                    "alternative_end",
                    "quote_start",
                    "quote_end",
                )
            )
            require(max(b, d, f) <= len(text), "out-of-bounds span")
            quote, positive, alternative = text[e:f], text[a:b], text[c:d]
            require(quote in positive and quote not in alternative, "quote membership")
            parts.append((quote, positive, alternative))
        for first, second in itertools.product((False, True), repeat=2):
            flags = (first, second)
            label = LABELS[2 * first + second]
            inputs = {
                "question": QUESTION,
                "pairs": [
                    {"quote": p[0], "excerpt": p[1] if flag else p[2]}
                    for p, flag in zip(parts, flags, strict=True)
                ],
            }
            yield {
                "group_id": row["group_id"],
                "label": label,
                "input": inputs,
                "training_eligible": False,
                "gold_eligible": False,
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.index.read_text(encoding="utf-8").splitlines()]
    docs = read_archive(args.archive, validate_index(rows))
    records = list(reconstruct(rows, docs))
    with args.out.open("x", encoding="utf-8", newline="\n") as stream:
        for row in records:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    print(json.dumps({"groups": len(rows), "documents": len(docs), "records": len(records)}))


if __name__ == "__main__":
    main()
