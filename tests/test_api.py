from pathlib import Path
import json

from mark_six.api import get_recent_draws
from mark_six.dataset import write_processed
from mark_six.models import MarkSixDraw


def make_draw(issue: int, d: str, nums: list[int], special: int) -> MarkSixDraw:
    return MarkSixDraw(issue=issue, draw_date=d, numbers=tuple(nums), special_number=special)


def test_get_recent_draws_with_cache(tmp_path: Path):
    out_dir = tmp_path / "processed"
    cache_dir = tmp_path / "cache"
    d1 = make_draw(2024001, "2024-01-02", [12, 5, 33, 41, 7, 22], 19)
    d2 = make_draw(2024002, "2024-01-05", [1, 9, 15, 26, 38, 44], 3)
    csv_path = write_processed([d1, d2], out_dir=out_dir, write_parquet=False)

    # First call - populates cache
    recent_1 = get_recent_draws(1, processed_csv_path=csv_path, cache_dir=cache_dir)
    assert len(recent_1) == 1
    assert recent_1[0]["issue"] == 2024002

    # Cache file exists
    cache_file = cache_dir / "recent_1.json"
    assert cache_file.exists()
    cached = json.loads(cache_file.read_text(encoding="utf-8"))
    assert "source_signature" in cached

    # Modify processed by adding a newer draw; cache should invalidate automatically
    d3 = make_draw(2024003, "2024-01-10", [2, 8, 21, 27, 36, 46], 11)
    write_processed([d3], out_dir=out_dir, write_parquet=False)

    recent_1_new = get_recent_draws(1, processed_csv_path=csv_path, cache_dir=cache_dir)
    assert len(recent_1_new) == 1
    assert recent_1_new[0]["issue"] == 2024003
