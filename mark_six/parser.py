from __future__ import annotations

import csv
import io
import re
from datetime import datetime
from typing import List, Sequence

from .models import MarkSixDraw


_DRAW_BLOCK_RE = re.compile(
    r"<div[^>]*class=\"result\"[^>]*>(.*?)</div>", re.IGNORECASE | re.DOTALL
)
_ISSUE_RE = re.compile(r"class=\"issue\"[^>]*>([^<]+)<", re.IGNORECASE)
_DATE_RE = re.compile(r"class=\"date\"[^>]*>([^<]+)<", re.IGNORECASE)
_SPECIAL_RE = re.compile(r"class=\"special\"[^>]*>([^<]+)<", re.IGNORECASE)
_NUMBER_LIST_RE = re.compile(r"<li[^>]*>(\d{1,2})</li>", re.IGNORECASE)
_NUMBER_SPAN_RE = re.compile(r"class=\"num\"[^>]*>(\d{1,2})<", re.IGNORECASE)


def _parse_int(value: str) -> int:
    v = value.strip().replace(",", "")
    return int(v)


def parse_html(html: str) -> List[MarkSixDraw]:
    # Attempt to find each draw block by a simple, test-fixture-oriented structure.
    draws: List[MarkSixDraw] = []
    for block_match in _DRAW_BLOCK_RE.finditer(html):
        block = block_match.group(1)
        issue_m = _ISSUE_RE.search(block)
        date_m = _DATE_RE.search(block)
        special_m = _SPECIAL_RE.search(block)
        if not (issue_m and date_m and special_m):
            raise ValueError("Missing issue/date/special in HTML block")
        issue = _parse_int(issue_m.group(1))
        # Accept yyyy-mm-dd or other simple patterns
        raw_date = date_m.group(1).strip()
        # Normalize common formats
        draw_date = None
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"):
            try:
                draw_date = datetime.strptime(raw_date, fmt).date()
                break
            except ValueError:
                continue
        if draw_date is None:
            raise ValueError(f"Unrecognized draw date format: {raw_date}")
        special = _parse_int(special_m.group(1))
        # Numbers from li elements or span.num
        nums = [int(n) for n in _NUMBER_LIST_RE.findall(block)]
        if len(nums) == 0:
            nums = [int(n) for n in _NUMBER_SPAN_RE.findall(block)]
        if len(nums) != 6:
            raise ValueError(f"Expected 6 numbers, found {len(nums)}")
        draw = MarkSixDraw(issue=issue, draw_date=draw_date, numbers=tuple(nums), special_number=special)
        draws.append(draw)
    if not draws:
        # Try a flat HTML variant where entire page has a single draw without a wrapping div
        issue_m = _ISSUE_RE.search(html)
        date_m = _DATE_RE.search(html)
        special_m = _SPECIAL_RE.search(html)
        numbers = [int(n) for n in _NUMBER_LIST_RE.findall(html)]
        if not (issue_m and date_m and special_m and len(numbers) == 6):
            raise ValueError("Unable to parse any draw from HTML input")
        issue = _parse_int(issue_m.group(1))
        raw_date = date_m.group(1).strip()
        draw_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
        special = _parse_int(special_m.group(1))
        draw = MarkSixDraw(issue=issue, draw_date=draw_date, numbers=tuple(numbers), special_number=special)
        draws = [draw]
    return deduplicate_and_sort(draws)


def parse_csv(text: str) -> List[MarkSixDraw]:
    # Support two CSV schemas:
    # 1) issue,draw_date,n1,n2,n3,n4,n5,n6,special
    # 2) issue,draw_date,numbers,special  (numbers as space- or comma-separated)
    out: List[MarkSixDraw] = []
    reader = csv.DictReader(io.StringIO(text))
    headers = [h.lower() for h in reader.fieldnames or []]
    for row in reader:
        r = {k.lower(): (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
        if set(["issue", "draw_date", "n1", "n2", "n3", "n4", "n5", "n6", "special"]).issubset(headers):
            issue = int(r["issue"]) 
            draw_date = r["draw_date"]
            nums = [int(r[f"n{i}"]) for i in range(1, 7)]
            special = int(r["special"]) 
            out.append(MarkSixDraw(issue=issue, draw_date=draw_date, numbers=tuple(nums), special_number=special))
        elif set(["issue", "draw_date", "numbers", "special"]).issubset(headers):
            issue = int(r["issue"]) 
            draw_date = r["draw_date"]
            numbers_field = r["numbers"].replace("/", " ")
            parts = [p for p in re.split(r"[\s,]+", numbers_field) if p]
            nums = [int(p) for p in parts]
            special = int(r["special"]) 
            out.append(MarkSixDraw(issue=issue, draw_date=draw_date, numbers=tuple(nums), special_number=special))
        else:
            raise ValueError("Unsupported CSV schema for Mark Six draws")
    return deduplicate_and_sort(out)


def deduplicate_and_sort(draws: Sequence[MarkSixDraw]) -> List[MarkSixDraw]:
    # Remove duplicates by issue, keep the latest by draw_date if duplicates present
    by_issue = {}
    for d in draws:
        existing = by_issue.get(d.issue)
        if existing is None or d.draw_date >= existing.draw_date:
            by_issue[d.issue] = d
    ordered = sorted(by_issue.values(), key=lambda x: (x.draw_date, x.issue))
    return ordered
