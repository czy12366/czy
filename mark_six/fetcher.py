from __future__ import annotations

import time
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import List, Optional

try:
    import requests  # type: ignore
except Exception:  # pragma: no cover - optional
    requests = None

from .parser import parse_csv, parse_html
from .models import MarkSixDraw


DEFAULT_RAW_DIR = Path("data/raw")


def _ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)


def _timestamp() -> str:
    return datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")


def _save_raw(content: str, suffix: str, raw_dir: Path = DEFAULT_RAW_DIR) -> Path:
    _ensure_dir(raw_dir)
    fname = f"hkjc_{_timestamp()}{suffix}"
    path = raw_dir / fname
    path.write_text(content, encoding="utf-8")
    return path


def fetch_url(url: str, timeout: float = 10.0) -> str:
    if url.startswith("file://"):
        p = url[7:]
        with open(p, "r", encoding="utf-8") as f:
            return f.read()
    if requests is None:
        raise RuntimeError("requests is not available in this environment")
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    return resp.text


def fetch_hkjc_results_html(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    rate_limit_per_sec: float = 2.0,
    timeout: float = 10.0,
    raw_dir: Path = DEFAULT_RAW_DIR,
) -> List[MarkSixDraw]:
    # This function constructs plausible endpoints per month within the range.
    # Default window: last 2 years if not provided.
    if end_date is None:
        end_date = date.today()
    if start_date is None:
        start_date = end_date - timedelta(days=365 * 2)
    # Simulate monthly archive pages under an assumed endpoint pattern.
    draws: List[MarkSixDraw] = []
    current = date(start_date.year, start_date.month, 1)
    while current <= end_date:
        url = (
            f"https://bet.hkjc.com/marksix/Results.aspx?lang=en&ym={current.strftime('%Y%m')}"
        )
        try:
            html = fetch_url(url, timeout=timeout)
            _save_raw(html, suffix=".html", raw_dir=raw_dir)
            draws.extend(parse_html(html))
        except Exception:
            # Ignore failures to keep pipeline robust; continue to next month
            pass
        # Rate limiting
        time.sleep(1.0 / max(rate_limit_per_sec, 0.001))
        # Advance to next month
        if current.month == 12:
            current = date(current.year + 1, 1, 1)
        else:
            current = date(current.year, current.month + 1, 1)
    return draws


def fetch_hkjc_results_csv(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    rate_limit_per_sec: float = 2.0,
    timeout: float = 10.0,
    raw_dir: Path = DEFAULT_RAW_DIR,
) -> List[MarkSixDraw]:
    # Some sites expose CSV per year; we'll try an assumed pattern and parse if available.
    if end_date is None:
        end_date = date.today()
    if start_date is None:
        start_date = end_date - timedelta(days=365 * 2)
    draws: List[MarkSixDraw] = []
    for year in range(start_date.year, end_date.year + 1):
        url = f"https://bet.hkjc.com/marksix/Results_{year}.csv"
        try:
            csv_text = fetch_url(url, timeout=timeout)
            _save_raw(csv_text, suffix=".csv", raw_dir=raw_dir)
            draws.extend(parse_csv(csv_text))
        except Exception:
            pass
        time.sleep(1.0 / max(rate_limit_per_sec, 0.001))
    return draws

