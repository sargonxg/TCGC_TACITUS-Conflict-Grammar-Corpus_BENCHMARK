"""Offline UNGDC evidence retrieval; immutable source text."""

import argparse
import gzip
import hashlib
import json
import os
import pathlib
import re
import sqlite3
import tempfile
from contextlib import closing

DOI = "https://doi.org/10.7910/DVN/0TJX8Y"
EXPECTED_DOCUMENTS = 11141
MAX_RESULTS = 100
MAX_QUERY_LENGTH = 4096
MIN_YEAR = 1946
MAX_YEAR = 2025
MAX_QUOTE_LENGTH = 16384


def build(source, destination):
    destination = pathlib.Path(destination)
    if destination.exists():
        raise FileExistsError("Refusing overwrite")
    fd, name = tempfile.mkstemp(
        prefix=destination.name + ".", suffix=".building", dir=destination.parent
    )
    os.close(fd)
    temp = pathlib.Path(name)
    c = sqlite3.connect(temp)
    try:
        c.executescript(
            "CREATE TABLE docs(id TEXT UNIQUE,country TEXT,year INTEGER,"
            "sha TEXT,text TEXT,partition TEXT); "
            "CREATE INDEX country_year ON docs(country,year); "
            "CREATE VIRTUAL TABLE search USING fts5(text,content='docs',content_rowid='rowid');"
        )
        n = 0
        with gzip.open(source, "rt", encoding="utf-8") as f:
            for d in map(json.loads, f):
                t = d["text"]
                h = hashlib.sha256(t.encode()).hexdigest()
                if h != d["source_sha256"] or d["source_license"] != "CC0-1.0":
                    raise ValueError(d["id"])
                c.execute(
                    "INSERT INTO docs VALUES(?,?,?,?,?,?)",
                    (d["id"], d["country_code_source"], d["year"], h, t, d["partition"]),
                )
                n += 1
        if n != EXPECTED_DOCUMENTS:
            raise ValueError(f"Unexpected corpus size: {n}")
        c.execute("INSERT INTO search(search) VALUES('rebuild')")
        c.execute("INSERT INTO search(search,rank) VALUES('integrity-check',1)")
        c.commit()
        c.close()
        os.link(temp, destination)
        temp.unlink()
    except BaseException:
        c.close()
        temp.unlink(missing_ok=True)
        raise
    return n


def connect(db):
    return sqlite3.connect(pathlib.Path(db).resolve().as_uri() + "?mode=ro", uri=True)


# Preserve the positional calling convention used by previously released scripts.
def search(db, query, country=None, start=None, end=None, limit=10, phrase=False):  # noqa: PLR0917
    if type(limit) is not int or not 1 <= limit <= MAX_RESULTS:
        raise ValueError("limit must be an integer from 1 to 100")
    if not isinstance(query, str) or len(query) > MAX_QUERY_LENGTH:
        raise ValueError("invalid query length or type")
    if any(
        v is not None and (type(v) is not int or not MIN_YEAR <= v <= MAX_YEAR)
        for v in (start, end)
    ):
        raise ValueError("year must be 1946-2025")
    if start is not None and end is not None and start > end:
        raise ValueError("reversed year range")
    if country is not None and (
        not isinstance(country, str) or not re.fullmatch(r"[A-Z0-9]{2,8}", country)
    ):
        raise ValueError("invalid source country code")
    tokens = re.findall(r"[^\W_]+", query)
    if not tokens:
        raise ValueError("Query must contain words")
    q = '"' + " ".join(tokens) + '"' if phrase else " AND ".join('"' + t + '"' for t in tokens)
    sql = (
        "SELECT d.id,d.country,d.year,d.sha,d.partition,bm25(search),"
        "snippet(search,0,'[',']',' … ',32) "
        "FROM search JOIN docs d ON d.rowid=search.rowid WHERE search MATCH ?"
    )
    args = [q]
    for field, val, op in [("country", country, "="), ("year", start, ">="), ("year", end, "<=")]:
        if val is not None:
            sql += f" AND d.{field}{op}?"
            args.append(val)
    with closing(connect(db)) as c:
        return [
            dict(
                zip(
                    (
                        "document_id",
                        "country",
                        "year",
                        "source_sha256",
                        "partition",
                        "bm25",
                        "search_preview",
                    ),
                    r,
                    strict=True,
                ),
                source_doi=DOI,
                source_license="CC0-1.0",
            )
            for r in c.execute(sql + " ORDER BY bm25(search),d.id LIMIT ?", [*args, limit])
        ]


def exact_evidence(db, document_id, quote):
    if not isinstance(quote, str) or not quote.strip() or len(quote) > MAX_QUOTE_LENGTH:
        raise ValueError("invalid quote")
    with closing(connect(db)) as c:
        r = c.execute(
            "SELECT text,sha,country,year FROM docs WHERE id=?", (document_id,)
        ).fetchone()
    if r is None:
        raise KeyError(document_id)
    text, sha, country, year = r
    if hashlib.sha256(text.encode()).hexdigest() != sha:
        raise RuntimeError("source integrity failure")
    return {
        "document_id": document_id,
        "country": country,
        "year": year,
        "source_sha256": sha,
        "source_doi": DOI,
        "source_license": "CC0-1.0",
        "matches": [
            {"start": m.start(), "end": m.end(), "evidence": m.group()}
            for m in re.finditer(re.escape(quote), text)
        ],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("build")
    a.add_argument("--speeches", required=True)
    a.add_argument("--db", required=True)
    a = s.add_parser("search")
    a.add_argument("--db", required=True)
    a.add_argument("--query", required=True)
    a.add_argument("--country")
    a.add_argument("--start", type=int)
    a.add_argument("--end", type=int)
    a.add_argument("--limit", type=int, default=10)
    a.add_argument("--phrase", action="store_true")
    a = s.add_parser("cite")
    a.add_argument("--db", required=True)
    a.add_argument("--document", required=True)
    a.add_argument("--quote", required=True)
    a = p.parse_args()
    r = (
        {"indexed_speeches": build(a.speeches, a.db)}
        if a.cmd == "build"
        else search(a.db, a.query, a.country, a.start, a.end, a.limit, a.phrase)
        if a.cmd == "search"
        else exact_evidence(a.db, a.document, a.quote)
    )
    print(json.dumps(r, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
