from datetime import date
from pathlib import Path
import json

from mark_six.models import MarkSixDraw
from mark_six.dataset import write_processed, load_processed, merge_user_csvs


def make_draw(issue: int, d: str, nums: list[int], special: int) -> MarkSixDraw:
    return MarkSixDraw(issue=issue, draw_date=d, numbers=tuple(nums), special_number=special)


def test_incremental_write_and_metadata(tmp_path: Path):
    out_dir = tmp_path / "processed"
    d1 = make_draw(2024001, "2024-01-02", [12, 5, 33, 41, 7, 22], 19)
    csv_path = write_processed([d1], out_dir=out_dir, write_parquet=False, source_endpoints=["test"], window_days=30)
    assert csv_path.exists()
    loaded = load_processed(csv_path)
    assert len(loaded) == 1
    assert loaded[0].issue == 2024001
    # metadata
    meta = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert meta["record_count"] == 1
    assert meta["min_issue"] == 2024001

    # Second write with duplicate and one new
    d2 = make_draw(2024002, "2024-01-05", [1, 9, 15, 26, 38, 44], 3)
    csv_path2 = write_processed([d1, d2], out_dir=out_dir, write_parquet=False)
    loaded2 = load_processed(csv_path2)
    assert [d.issue for d in loaded2] == [2024001, 2024002]


def test_merge_user_csvs(tmp_path: Path):
    out_dir = tmp_path / "processed"
    d1 = make_draw(2024001, "2024-01-02", [12, 5, 33, 41, 7, 22], 19)
    write_processed([d1], out_dir=out_dir, write_parquet=False)

    user_csv = tmp_path / "user.csv"
    user_csv.write_text(
        "issue,draw_date,n1,n2,n3,n4,n5,n6,special\n"
        "2024002,2024-01-05,1,9,15,26,38,44,3\n",
        encoding="utf-8",
    )
    merge_user_csvs([user_csv], out_dir=out_dir)
    loaded = load_processed(out_dir / "processed.csv")
    assert [d.issue for d in loaded] == [2024001, 2024002]
