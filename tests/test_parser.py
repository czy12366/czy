import pathlib
import pytest

from mark_six.parser import parse_html, parse_csv

FIXTURES = pathlib.Path(__file__).parent / "fixtures"


def test_parse_html_valid():
    html = (FIXTURES / "sample_draws.html").read_text(encoding="utf-8")
    draws = parse_html(html)
    assert len(draws) == 2
    # Deterministic ordering by date then issue
    assert [d.issue for d in draws] == [2024001, 2024002]
    d1 = draws[0]
    assert d1.issue == 2024001
    assert d1.draw_date.isoformat() == "2024-01-02"
    assert list(d1.numbers) == [5, 7, 12, 22, 33, 41]
    assert d1.special_number == 19


def test_parse_html_invalid_duplicate_and_special_overlap():
    html = (FIXTURES / "sample_draw_invalid.html").read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        parse_html(html)


def test_parse_csv_valid():
    csv_text = (FIXTURES / "sample_draws.csv").read_text(encoding="utf-8")
    draws = parse_csv(csv_text)
    assert len(draws) == 2
    assert [d.issue for d in draws] == [2024001, 2024002]
    d2 = draws[-1]
    assert d2.draw_date.isoformat() == "2024-01-05"
    assert list(d2.numbers) == [1, 9, 15, 26, 38, 44]
    assert d2.special_number == 3
