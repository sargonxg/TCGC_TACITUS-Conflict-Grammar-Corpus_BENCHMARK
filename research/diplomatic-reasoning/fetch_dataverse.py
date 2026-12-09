"""Download explicitly approved files from a pinned Dataverse release.
No automatic redistribution: inspect the manifest and file-level rights first.
"""

import argparse
import hashlib
import json
import pathlib
import urllib.parse
import urllib.request

API = "https://dataverse.harvard.edu/api"


def fetch(url):
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--doi", default="10.7910/DVN/0TJX8Y")
    p.add_argument("--version", default="14.0")
    p.add_argument("--out", type=pathlib.Path, default=pathlib.Path("staging"))
    p.add_argument("--file-id", type=int, action="append", default=[])
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    query = urllib.parse.urlencode({"persistentId": "doi:" + a.doi})
    raw = fetch(f"{API}/datasets/:persistentId/versions/{a.version}?{query}")
    release = json.loads(raw)["data"]
    (a.out / "manifest.json").write_bytes(raw)
    files = {f["dataFile"]["id"]: f for f in release["files"]}
    for file_id in a.file_id:
        entry = files[file_id]
        if entry.get("restricted") or entry["dataFile"].get("restricted"):
            raise ValueError("Restricted source file")
        metadata = entry["dataFile"]
        data = fetch(f"{API}/access/datafile/{file_id}?format=original")
        checksum = metadata.get("checksum", {})
        algo = checksum.get("type", "").lower().replace("-", "")
        if not algo or not checksum.get("value"):
            raise ValueError("No upstream checksum; manual review required")
        if hashlib.new(algo, data).hexdigest() != checksum["value"].lower():
            raise ValueError("Upstream checksum mismatch")
        target = a.out / (str(file_id) + "-" + pathlib.Path(metadata["filename"]).name)
        target.write_bytes(data)
        (a.out / f"{file_id}.receipt.json").write_text(
            json.dumps(
                {
                    "doi": a.doi,
                    "version": a.version,
                    "file_id": file_id,
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "source_metadata": entry,
                    "redistribution_status": "not_reviewed",
                },
                indent=2,
            )
        )
    print("Manifest saved. Explicit file IDs required for download; no publication performed.")


if __name__ == "__main__":
    main()
