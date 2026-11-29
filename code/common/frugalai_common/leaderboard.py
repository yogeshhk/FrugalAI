"""A leaderboard over benchmark CSVs: one row per device, backend, model and quantisation, fastest first.

Usage, from the repo root (PowerShell: `$env:PYTHONPATH = "code/common"` first):

    python -m frugalai_common.leaderboard                      # every CSV in code/common/benchmarks/results
    python -m frugalai_common.leaderboard --device main-pc-cpu  # one device only

Rows from different devices or backends are never merged, so two machines are never averaged into one number.
Medians, as in bench.summarise. Idea adapted from ModelBenchmarker.leaderboard in the former AIOOLL repo (MIT), now merged
into FrugalAI.
"""

import argparse
import csv
import statistics
import sys
from pathlib import Path
from typing import Iterable, List, Optional

KEY = ("device", "backend", "model", "quantisation")
RESULTS = Path(__file__).resolve().parents[1] / "benchmarks" / "results"


def _num(value) -> Optional[float]:
    """A CSV cell as a number; empty or missing is None, never zero."""
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def read_rows(paths: Iterable[Path]) -> List[dict]:
    """All rows of the given benchmark CSVs (as written by bench.write_csv)."""
    rows: List[dict] = []
    for path in paths:
        with open(path, newline="", encoding="utf-8") as fh:
            rows.extend(csv.DictReader(fh))
    return rows


def _median(values) -> Optional[float]:
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def leaderboard(rows: Iterable[dict]) -> List[dict]:
    """One summary per device, backend, model and quantisation, sorted by median decode tokens/s (fastest first;
    a group with no speed figure goes last)."""
    groups = {}
    for r in rows:
        groups.setdefault(tuple(r.get(k) or "" for k in KEY), []).append(r)
    board = []
    for key, rs in groups.items():
        rams = [_num(r.get("peak_runtime_ram_mb")) for r in rs]
        rams = [x for x in rams if x is not None]
        dates = sorted({r.get("date", "") for r in rs if r.get("date")})
        board.append({
            **dict(zip(KEY, key)),
            "n": len(rs),
            "median_decode_tokens_per_s": _median(_num(r.get("decode_tokens_per_s")) for r in rs),
            "median_total_s": _median(_num(r.get("total_s")) for r in rs),
            "median_ttft_s": _median(_num(r.get("ttft_s")) for r in rs),
            "peak_runtime_ram_mb": max(rams) if rams else None,
            "timing_source": ",".join(sorted({r.get("timing_source", "") for r in rs if r.get("timing_source")})),
            "dates": dates[0] if len(dates) == 1 else ("%s to %s" % (dates[0], dates[-1]) if dates else ""),
        })
    return sorted(board, key=lambda b: (b["median_decode_tokens_per_s"] is None,
                                        -(b["median_decode_tokens_per_s"] or 0.0)))


def format_board(board: List[dict]) -> str:
    """A plain-text table (ASCII only, for any console). A missing figure is shown as "-", never as zero."""
    cols = [("device", "device"), ("backend", "backend"), ("model", "model"), ("quantisation", "quant"),
            ("median_decode_tokens_per_s", "tok/s"), ("median_total_s", "total s"), ("median_ttft_s", "ttft s"),
            ("peak_runtime_ram_mb", "peak MB"), ("n", "n"), ("timing_source", "timing"), ("dates", "date")]

    def cell(key, v):
        if v is None:
            return "-"
        if key == "peak_runtime_ram_mb":
            return "%d" % v
        return ("%.2f" % v) if isinstance(v, float) else str(v)

    table = [[label for _, label in cols]] + [[cell(k, b[k]) for k, _ in cols] for b in board]
    widths = [max(len(row[i]) for row in table) for i in range(len(cols))]
    return "\n".join("  ".join(c.ljust(w) for c, w in zip(row, widths)).rstrip() for row in table)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Summarise benchmark CSVs per device, backend and model.")
    ap.add_argument("--results-dir", default=str(RESULTS))
    ap.add_argument("--device", default=None, help="only this device label")
    args = ap.parse_args(argv)
    paths = sorted(Path(args.results_dir).glob("*.csv"))
    if not paths:
        print("No benchmark CSVs in %s" % args.results_dir)
        return 1
    rows = [r for r in read_rows(paths) if args.device is None or r.get("device") == args.device]
    print(format_board(leaderboard(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
