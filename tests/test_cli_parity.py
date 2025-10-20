from __future__ import annotations

import json

import pytest
from typer.testing import CliRunner

from predictor.api import PredictionAPI
from predictor.cli import app


runner = CliRunner()


def parse_cli_output(text: str):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    # Expect header at first line
    rows = []
    for l in lines[1:]:
        parts = l.split(",")
        if len(parts) >= 3:
            rows.append((int(parts[1]), float(parts[2])))
    return rows


def test_cli_parity_basic():
    api = PredictionAPI()
    data = api.predict(window_length=5, decay_lambda=0.05, smoothing_alpha=0.1, top_k=6, seed=123, include_special=False)

    result = runner.invoke(app, [
        "predict",
        "-n", "5",
        "-l", "0.05",
        "-a", "0.1",
        "-k", "6",
        "-s", "123",
        "--no-special",
    ])
    assert result.exit_code == 0
    rows = parse_cli_output(result.stdout)

    # Compare top-6 candidates
    api_top = [(x["candidate"], pytest.approx(x["prob"], rel=1e-6)) for x in data["ranked"]]
    cli_top = [(c, pytest.approx(p, rel=1e-6)) for c, p in rows]
    assert len(cli_top) == len(api_top)
    for (c1, p1), (c2, p2) in zip(api_top, cli_top):
        assert c1 == c2
        assert p1 == p2
