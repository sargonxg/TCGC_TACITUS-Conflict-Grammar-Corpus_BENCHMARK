import hashlib
import json
import pathlib
import sqlite3
import tempfile
import unittest
from contextlib import closing
from urllib.parse import urlencode

from evidence_api import create_app, evidence_pack


class EvidenceAPI(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = pathlib.Path(self.tmp.name) / "fixture.sqlite"
        self.text = "A régime supports United Nations peacekeeping. It is a proposal."
        with closing(sqlite3.connect(self.db)) as c:
            c.executescript(
                "CREATE TABLE docs(id TEXT UNIQUE,country TEXT,year INTEGER,"
                "sha TEXT,text TEXT,partition TEXT); "
                "CREATE VIRTUAL TABLE search USING fts5(text,content='docs',content_rowid='rowid');"
            )
            c.execute(
                "INSERT INTO docs VALUES(?,?,?,?,?,?)",
                (
                    "fixture",
                    "ITA",
                    2000,
                    hashlib.sha256(self.text.encode()).hexdigest(),
                    self.text,
                    "historical_pool",
                ),
            )
            c.execute("INSERT INTO search(search) VALUES('rebuild')")
            c.commit()
        self.app = create_app(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def call(self, path, params="", method="GET"):
        status = []
        raw = b"".join(
            self.app(
                {
                    "PATH_INFO": path,
                    "QUERY_STRING": urlencode(params) if isinstance(params, dict) else params,
                    "REQUEST_METHOD": method,
                },
                lambda s, h: status.append(s),
            )
        )
        return int(status[0].split()[0]), json.loads(raw)

    def test_health(self):
        self.assertEqual(
            self.call("/health"), (200, {"status": "ok", "documents": 1, "read_only": True})
        )

    def test_exact_span(self):
        hit = evidence_pack(self.db, "United Nations", phrase=True)["results"][0]
        e = hit["evidence"]
        self.assertEqual(self.text[e["start"] : e["end"]], e["text"])
        self.assertEqual(self.text[e["match_start"] : e["match_end"]], e["match_text"])
        self.assertEqual(e["match_text"], "United Nations")

    def test_diacritics(self):
        self.assertEqual(
            evidence_pack(self.db, "regime")["results"][0]["match_status"], "index_match_only"
        )

    def test_filter(self):
        self.assertEqual(
            self.call("/v1/evidence", {"query": "United", "country": "FRA"})[1]["results"], []
        )

    def test_cite(self):
        self.assertEqual(
            self.call("/v1/cite", {"document": "fixture", "quote": "régime"})[1]["matches"][0][
                "evidence"
            ],
            "régime",
        )

    def test_absence(self):
        self.assertEqual(
            self.call("/v1/cite", {"document": "fixture", "quote": "unknown"})[1]["matches"], []
        )

    def test_bad_method(self):
        self.assertEqual(self.call("/health", method="POST")[0], 405)

    def test_bad_path(self):
        self.assertEqual(self.call("/other")[0], 404)

    def test_duplicate(self):
        self.assertEqual(self.call("/v1/evidence", "query=one&query=two")[0], 400)

    def test_invalid(self):
        for q in (
            {"query": "a", "limit": "21"},
            {"query": "a", "start": "2020", "end": "2019"},
            {"query": "a", "phrase": "yes"},
            {"query": "a", "unknown": "b"},
            {"query": "a", "country": "ITA' OR 1=1"},
            {},
        ):
            self.assertEqual(self.call("/v1/evidence", q)[0], 400)

    def test_missing_doc(self):
        self.assertEqual(self.call("/v1/cite", {"document": "missing", "quote": "x"})[0], 404)

    def test_tampering(self):
        with closing(sqlite3.connect(self.db)) as c:
            c.execute("UPDATE docs SET text='tampered'")
            c.commit()
        self.assertEqual(self.call("/v1/evidence", {"query": "United"})[0], 503)

    def test_tampered_citation(self):
        with closing(sqlite3.connect(self.db)) as c:
            c.execute("UPDATE docs SET text='tampered'")
            c.commit()
        self.assertEqual(self.call("/v1/cite", {"document": "fixture", "quote": "régime"})[0], 503)

    def test_missing_db(self):
        self.app = create_app(self.db.with_name("missing.sqlite"))
        self.assertEqual(self.call("/health")[0], 503)


if __name__ == "__main__":
    unittest.main()
