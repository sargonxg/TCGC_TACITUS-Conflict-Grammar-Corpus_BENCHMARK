"""Package share-alike labeled Few-NERD derivatives for TACITUS Actors."""

import argparse
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

SCHEMA = pa.schema(
    [
        ("source_index", pa.int32()),
        ("text", pa.string()),
        ("input_sha256", pa.string()),
        (
            "mentions",
            pa.list_(
                pa.struct(
                    [
                        ("start", pa.int32()),
                        ("end", pa.int32()),
                        ("text", pa.string()),
                        ("type", pa.string()),
                        ("source_label", pa.string()),
                    ]
                )
            ),
        ),
    ]
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("processed", type=Path)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    dest = args.package / "labeled_few_nerd"
    dest.mkdir(parents=True, exist_ok=True)
    for split in ("train", "validation", "test"):
        counts = 0
        path = dest / f"{split}.parquet"
        with (
            (args.processed / f"{split}.jsonl").open() as inputs,
            pq.ParquetWriter(path, SCHEMA, compression="zstd") as writer,
        ):
            batch = []
            for line in inputs:
                row = json.loads(line)
                for span in row["mentions"]:
                    if row["text"][span["start"] : span["end"]] != span["text"]:
                        raise ValueError(
                            f"Invalid source span in {split} row {row['source_index']}"
                        )
                batch.append({key: row[key] for key in SCHEMA.names})
                if len(batch) >= 4096:
                    writer.write_table(pa.Table.from_pylist(batch, schema=SCHEMA))
                    counts += len(batch)
                    batch = []
            if batch:
                writer.write_table(pa.Table.from_pylist(batch, schema=SCHEMA))
                counts += len(batch)
        assert pq.ParquetFile(path).metadata.num_rows == counts
        print(split, counts, flush=True)


if __name__ == "__main__":
    main()
