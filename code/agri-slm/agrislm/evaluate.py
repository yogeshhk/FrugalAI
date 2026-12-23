"""Score an engine on the two test splits. Every number in the README comes from this script."""

import csv
import time
from pathlib import Path

from .core import QueryReader
from .data import build_all

FIELDS = ("topic", "crop", "urgent", "asks_dose")


def score(reader: QueryReader, rows: list) -> dict:
    """Share of rows right per field, all fields right, and dose questions that were missed."""
    right = {f: 0 for f in FIELDS}
    exact = missed = fallbacks = 0
    start = time.perf_counter()
    for row in rows:
        got = reader.read(row["text"])
        for field in FIELDS:
            right[field] += got[field] == row[field]
        exact += all(got[f] == row[f] for f in FIELDS)
        missed += row["asks_dose"] and not got["asks_dose"]
        fallbacks += reader.settings["engine"] == "llm" and got["source"] == "rules"
    n = len(rows)
    return {"rows": n, **{f: round(right[f] / n, 3) for f in FIELDS}, "all_fields": round(exact / n, 3),
            "dose_questions": sum(r["asks_dose"] for r in rows), "dose_missed": missed,
            "fallbacks": fallbacks, "seconds_per_row": round((time.perf_counter() - start) / n, 3)}


def evaluate(reader: QueryReader, out_csv: Path = None, label: str = "") -> list:
    data = build_all()
    label = label or reader.settings["engine"]
    table = [{"system": label, "split": split, **score(reader, data[split])} for split in ("test_iid", "test_ood")]
    if out_csv:
        out_csv = Path(out_csv)
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        with open(out_csv, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(table[0]))
            writer.writeheader()
            writer.writerows(table)
    return table
