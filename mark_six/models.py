from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Iterable, List, Sequence


def _validate_numbers(nums: Sequence[int]) -> List[int]:
    if len(nums) != 6:
        raise ValueError(f"Exactly six numbers are required, got {len(nums)}")
    clean = []
    seen = set()
    for n in nums:
        if not isinstance(n, int):
            raise ValueError("Numbers must be integers")
        if not (1 <= n <= 49):
            raise ValueError(f"Number out of range 1-49: {n}")
        if n in seen:
            raise ValueError(f"Duplicate number in six numbers: {n}")
        seen.add(n)
        clean.append(n)
    # deterministic ordering
    clean.sort()
    return clean


def _parse_date(d: date | datetime | str) -> date:
    if isinstance(d, date) and not isinstance(d, datetime):
        return d
    if isinstance(d, datetime):
        return d.date()
    if isinstance(d, str):
        # Accept common formats
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d-%m-%Y"):
            try:
                return datetime.strptime(d.strip(), fmt).date()
            except ValueError:
                continue
    raise ValueError(f"Unrecognized date: {d}")


@dataclass(frozen=True)
class MarkSixDraw:
    issue: int
    draw_date: date
    numbers: tuple[int, int, int, int, int, int] = field(repr=False)
    special_number: int

    def __post_init__(self):
        # Validate issue
        if not isinstance(self.issue, int) or self.issue <= 0:
            raise ValueError("Issue must be a positive integer")
        # Normalize draw_date
        object.__setattr__(self, "draw_date", _parse_date(self.draw_date))
        # Validate numbers
        nums = _validate_numbers(list(self.numbers))
        object.__setattr__(self, "numbers", tuple(nums))
        # Validate special
        if not isinstance(self.special_number, int):
            raise ValueError("Special number must be integer")
        if not (1 <= self.special_number <= 49):
            raise ValueError("Special number out of range 1-49")
        if self.special_number in self.numbers:
            raise ValueError("Special number must not be in six numbers")

    def as_dict(self) -> dict:
        d = {
            "issue": self.issue,
            "draw_date": self.draw_date.isoformat(),
            "n1": self.numbers[0],
            "n2": self.numbers[1],
            "n3": self.numbers[2],
            "n4": self.numbers[3],
            "n5": self.numbers[4],
            "n6": self.numbers[5],
            "special": self.special_number,
        }
        return d

    @staticmethod
    def from_iterable(row: Iterable[str | int]) -> "MarkSixDraw":
        # Expect order: issue, draw_date, n1..n6, special (total 9 values)
        vals = list(row)
        if len(vals) != 9:
            raise ValueError("Row must have 9 values: issue, date, n1..n6, special")
        issue = int(vals[0])
        draw_date = _parse_date(vals[1])
        nums = [int(vals[i]) for i in range(2, 8)]
        special = int(vals[8])
        return MarkSixDraw(issue=issue, draw_date=draw_date, numbers=tuple(nums), special_number=special)
