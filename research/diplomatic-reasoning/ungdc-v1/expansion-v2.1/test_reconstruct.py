"""Small portable reconstruction regression fixtures."""
import hashlib
import io
import tarfile
import tempfile
import unittest
from pathlib import Path

from reconstruct import DOI, LICENSE, read_archive, reconstruct, validate_index


class ReconstructionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "fixture.tar.gz"
        self.text = "régime 🇺🇳 abcdWXYZ"
        self.digest = hashlib.sha256(self.text.encode()).hexdigest()
        self.keys = ["ungdc-v14:ITA:1:1946", "ungdc-v14:FRA:1:1946"]
        self.docs = {key: (self.text, self.digest) for key in self.keys}
        self.rows = [
            {
                "group_id": "fixture",
                "source_doi": DOI,
                "source_license": LICENSE,
                "training_eligible": False,
                "gold_eligible": False,
                "pairs": [
                    {
                        "document_id": key,
                        "source_sha256": self.digest,
                        "positive_start": 0,
                        "positive_end": 4,
                        "alternative_start": 12,
                        "alternative_end": 16,
                        "quote_start": 0,
                        "quote_end": 4,
                    }
                    for key in self.keys
                ],
            }
        ]

    def archive(self, extra=None):
        with tarfile.open(self.path, "w:gz") as tar:
            for code in ("ITA", "FRA"):
                raw = self.text.encode()
                member = tarfile.TarInfo(f"TXT/Session 01 - 1946/{code}_01_1946.txt")
                member.size = len(raw)
                tar.addfile(member, io.BytesIO(raw))
            if extra:
                tar.addfile(tarfile.TarInfo(extra))
        return hashlib.sha256(self.path.read_bytes()).hexdigest()

    def test_archive(self):
        pin = self.archive()
        self.assertEqual(
            read_archive(self.path, set(self.keys), expected_sha=pin, expected_documents=2),
            self.docs,
        )

    def test_traversal(self):
        pin = self.archive("../escape")
        with self.assertRaisesRegex(ValueError, "unsafe member path"):
            read_archive(self.path, set(self.keys), expected_sha=pin, expected_documents=2)

    def test_hash(self):
        self.archive()
        with self.assertRaisesRegex(ValueError, "archive hash"):
            read_archive(self.path, set(self.keys), expected_sha="0" * 64, expected_documents=2)

    def test_labels(self):
        rows = list(reconstruct(self.rows, self.docs))
        self.assertEqual(
            {row["label"] for row in rows}, {"both", "neither", "first_only", "second_only"}
        )
        self.assertTrue(all(set(row["input"]) == {"question", "pairs"} for row in rows))

    def test_offsets(self):
        self.rows[0]["pairs"][0]["positive_start"] = False
        with self.assertRaisesRegex(ValueError, "offset type"):
            validate_index(self.rows)

    def test_wrong_digest(self):
        self.rows[0]["pairs"][0]["source_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "document hash mismatch"):
            list(reconstruct(self.rows, self.docs))

    def test_eligibility(self):
        self.rows[0]["training_eligible"] = True
        with self.assertRaisesRegex(ValueError, "eligibility"):
            validate_index(self.rows)


if __name__ == "__main__":
    unittest.main()
