from __future__ import annotations

import os
from pathlib import Path

from predictor.resources import resource_path, packaged_config_path, packaged_data_dir


def test_resource_paths_exist():
    cfg = packaged_config_path()
    data_dir = packaged_data_dir()
    assert cfg.exists(), f"Missing config at {cfg}"
    assert (data_dir / "sample_data.csv").exists(), "Missing sample data"


def test_resource_path_generic():
    p = resource_path("config.yaml")
    assert p.exists()
