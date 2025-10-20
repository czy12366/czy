from __future__ import annotations

import json
from pathlib import Path
from typing import List

from .dataset import DEFAULT_PROCESSED_CSV, load_processed

DEFAULT_CACHE_DIR = Path("data/cache")


def _ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)


def _cache_key(n: int) -> str:
    return f"recent_{n}.json"


def _get_source_signature(p: Path) -> dict:
    stat = p.stat()
    return {"size": stat.st_size, "mtime": stat.st_mtime}


def get_recent_draws(
    n: int,
    processed_csv_path: Path | str = DEFAULT_PROCESSED_CSV,
    cache_dir: Path | str = DEFAULT_CACHE_DIR,
) -> List[dict]:
    p = Path(processed_csv_path)
    cache_path = Path(cache_dir) / _cache_key(n)
    _ensure_dir(cache_path.parent)
    signature = None
    if p.exists():
        signature = _get_source_signature(p)
    # Try cache
    if cache_path.exists():
        try:
            data = json.loads(cache_path.read_text(encoding="utf-8"))
            if data.get("source_signature") == signature:
                return data.get("draws", [])
        except Exception:
            pass
    # Load and compute
    draws = load_processed(p)
    draws_sorted = sorted(draws, key=lambda d: (d.draw_date, d.issue))
    selected = draws_sorted[-n:] if n > 0 else []
    serializable = [d.as_dict() for d in selected]
    cache_path.write_text(
        json.dumps({"source_signature": signature, "draws": serializable}, indent=2),
        encoding="utf-8",
    )
    return serializable
