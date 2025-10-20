from __future__ import annotations

import csv
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Sequence

from .models import MarkSixDraw
from .parser import deduplicate_and_sort, parse_csv


DEFAULT_PROCESSED_DIR = Path("data/processed")
DEFAULT_PROCESSED_CSV = DEFAULT_PROCESSED_DIR / "processed.csv"


def _ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)


def _to_rows(draws: Sequence[MarkSixDraw]) -> List[dict]:
    return [d.as_dict() for d in draws]


def load_processed(csv_path: os.PathLike | str = DEFAULT_PROCESSED_CSV) -> List[MarkSixDraw]:
    p = Path(csv_path)
    if not p.exists():
        return []
    with p.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        out: List[MarkSixDraw] = []
        for row in reader:
            issue = int(row["issue"]) 
            draw_date = row["draw_date"]
            nums = [int(row[f"n{i}"]) for i in range(1, 7)]
            special = int(row["special"]) 
            out.append(MarkSixDraw(issue=issue, draw_date=draw_date, numbers=tuple(nums), special_number=special))
        return deduplicate_and_sort(out)


def _write_csv(draws: Sequence[MarkSixDraw], csv_path: Path) -> None:
    _ensure_dir(csv_path.parent)
    rows = _to_rows(draws)
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["issue", "draw_date", "n1", "n2", "n3", "n4", "n5", "n6", "special"],
        )
        writer.writeheader()
        writer.writerows(rows)


def _write_parquet(draws: Sequence[MarkSixDraw], pq_path: Path) -> None:
    # Optional dependency on pyarrow
    try:
        import pyarrow as pa  # type: ignore
        import pyarrow.parquet as pq  # type: ignore
    except Exception as e:  # noqa: F841
        # Silently skip parquet writing if dependency is unavailable
        return
    _ensure_dir(pq_path.parent)
    rows = _to_rows(draws)
    # Convert rows to a table
    columns = {
        "issue": [r["issue"] for r in rows],
        "draw_date": [r["draw_date"] for r in rows],
        "n1": [r["n1"] for r in rows],
        "n2": [r["n2"] for r in rows],
        "n3": [r["n3"] for r in rows],
        "n4": [r["n4"] for r in rows],
        "n5": [r["n5"] for r in rows],
        "n6": [r["n6"] for r in rows],
        "special": [r["special"] for r in rows],
    }
    table = pa.Table.from_pydict(columns)
    pq.write_table(table, str(pq_path))


def _write_metadata(draws: Sequence[MarkSixDraw], out_dir: Path, source_endpoints: List[str] | None = None, window_days: int | None = None) -> None:
    _ensure_dir(out_dir)
    if draws:
        min_issue = min(d.issue for d in draws)
        max_issue = max(d.issue for d in draws)
        min_date = min(d.draw_date.isoformat() for d in draws)
        max_date = max(d.draw_date.isoformat() for d in draws)
    else:
        min_issue = max_issue = None
        min_date = max_date = None
    meta = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "record_count": len(draws),
        "min_issue": min_issue,
        "max_issue": max_issue,
        "min_date": min_date,
        "max_date": max_date,
        "source_endpoints": source_endpoints or [],
        "window_days": window_days,
    }
    with (out_dir / "metadata.json").open("w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


def write_processed(
    new_records: Sequence[MarkSixDraw],
    out_dir: os.PathLike | str = DEFAULT_PROCESSED_DIR,
    write_parquet: bool = True,
    source_endpoints: List[str] | None = None,
    window_days: int | None = None,
) -> Path:
    outdir = Path(out_dir)
    csv_path = outdir / "processed.csv"
    existing = load_processed(csv_path) if csv_path.exists() else []
    merged = deduplicate_and_sort([*existing, *new_records])
    _write_csv(merged, csv_path)
    if write_parquet:
        _write_parquet(merged, outdir / "processed.parquet")
    _write_metadata(merged, outdir, source_endpoints, window_days)
    return csv_path


def merge_user_csvs(user_csv_paths: Sequence[os.PathLike | str], out_dir: os.PathLike | str = DEFAULT_PROCESSED_DIR) -> Path:
    outdir = Path(out_dir)
    existing = load_processed(outdir / "processed.csv")
    loaded: List[MarkSixDraw] = []
    for p in user_csv_paths:
        with open(p, "r", encoding="utf-8") as f:
            text = f.read()
        loaded.extend(parse_csv(text))
    merged = deduplicate_and_sort([*existing, *loaded])
    _write_csv(merged, outdir / "processed.csv")
    _write_parquet(merged, outdir / "processed.parquet")
    _write_metadata(merged, outdir, source_endpoints=["user_csvs"], window_days=None)
    return outdir / "processed.csv"
