"""Read-only local TACITUS evidence API. Retrieval is not entailment."""

import argparse
import hashlib
import json
import re
import sqlite3
from contextlib import closing
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from retrieval import DOI, connect, exact_evidence, search

LICENSE = "CC0-1.0"
MAX_RESULTS = 20
MAX_QUERY_STRING = 32768
MAX_PORT = 65535


# Preserve the positional calling convention used by previously released scripts.
def evidence_pack(db, query, country=None, start=None, end=None, limit=5, phrase=False):  # noqa: PLR0917
    if type(limit) is not int or not 1 <= limit <= MAX_RESULTS:
        raise ValueError("limit must be 1-20")
    hits = search(db, query, country, start, end, limit, phrase)
    terms = re.findall(r"[^\W_]+", query)
    pattern = (
        (r"(?<!\w)" + r"\s+".join(map(re.escape, terms)) + r"(?!\w)")
        if phrase
        else r"(?<!\w)(?:" + "|".join(map(re.escape, terms)) + r")(?!\w)"
    )
    with closing(connect(db)) as c:
        for hit in hits:
            row = c.execute(
                "SELECT text,sha FROM docs WHERE id=?", (hit["document_id"],)
            ).fetchone()
            if (
                row is None
                or hashlib.sha256(row[0].encode()).hexdigest() != row[1]
                or row[1] != hit["source_sha256"]
            ):
                raise RuntimeError("source integrity failure")
            text = row[0]
            m = re.search(pattern, text, re.IGNORECASE)
            hit["evidence"] = None
            if m:
                a = max(0, m.start() - 180)
                b = min(len(text), m.end() + 240)
                hit["evidence"] = {
                    "start": a,
                    "end": b,
                    "text": text[a:b],
                    "match_start": m.start(),
                    "match_end": m.end(),
                    "match_text": m.group(),
                }
            hit["match_status"] = "exact_source_match" if m else "index_match_only"
            hit.pop("search_preview", None)
    return {
        "query": query,
        "phrase": phrase,
        "results": hits,
        "source_doi": DOI,
        "source_license": LICENSE,
        "interpretation": (
            "Retrieval only; not evidence that a political claim is true or supported."
        ),
    }


def parse_parameters(raw):
    if len(raw) > MAX_QUERY_STRING:
        raise ValueError("query string too long")
    params = parse_qs(raw, keep_blank_values=True, max_num_fields=8, errors="strict")
    if any(len(v) != 1 for v in params.values()):
        raise ValueError("duplicate parameter")
    return {key: values[0] for key, values in params.items()}


def dispatch(db, path, q):
    if path == "/health":
        if q:
            raise ValueError("unexpected parameters")
        with closing(connect(db)) as c:
            n = c.execute("SELECT count(*) FROM docs").fetchone()[0]
        return "200 OK", {"status": "ok", "documents": n, "read_only": True}
    if path == "/v1/evidence":
        allowed = {"query", "country", "start", "end", "limit", "phrase"}
        if set(q) - allowed or not q.get("query"):
            raise ValueError("invalid parameters")
        if q.get("phrase", "false") not in ("true", "false"):
            raise ValueError("invalid phrase flag")
        data = evidence_pack(
            db,
            q["query"],
            q.get("country"),
            int(q["start"]) if "start" in q else None,
            int(q["end"]) if "end" in q else None,
            int(q.get("limit", "5")),
            q.get("phrase") == "true",
        )
        return "200 OK", data
    if path == "/v1/cite":
        if set(q) != {"document", "quote"}:
            raise ValueError("document and quote required")
        return "200 OK", exact_evidence(db, q["document"], q["quote"])
    return "404 Not Found", {"error": "unknown endpoint"}


def create_app(db):
    def app(environ, start_response):
        try:
            if environ.get("REQUEST_METHOD") != "GET":
                status = "405 Method Not Allowed"
                data = {"error": "GET only"}
            else:
                path = environ.get("PATH_INFO", "")
                params = parse_parameters(environ.get("QUERY_STRING", ""))
                status, data = dispatch(db, path, params)
        except KeyError:
            status = "404 Not Found"
            data = {"error": "document not found"}
        except ValueError:
            status = "400 Bad Request"
            data = {"error": "invalid request"}
        except (sqlite3.Error, RuntimeError, OSError):
            status = "503 Service Unavailable"
            data = {"error": "evidence store unavailable or integrity failure"}
        body = json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")
        start_response(
            status,
            [
                ("Content-Type", "application/json; charset=utf-8"),
                ("Content-Length", str(len(body))),
                ("Cache-Control", "no-store"),
            ],
        )
        return [body]

    return app


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True)
    p.add_argument("--port", type=int, default=8765)
    a = p.parse_args()
    if not 1 <= a.port <= MAX_PORT:
        raise ValueError("invalid port")
    with make_server("127.0.0.1", a.port, create_app(a.db)) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
