from pathlib import Path


def test_load_config_defaults_and_paths():
    from czy.utilities.config import load_config

    cfg = load_config()
    assert isinstance(cfg, dict)
    assert "project" in cfg and "paths" in cfg
    paths = cfg["paths"]

    # Ensure important directories exist relative to project root
    for key in ("data", "raw", "processed", "reports"):
        p = Path(paths[key])
        assert p.exists(), f"Expected path for {key} to exist: {p}"

    # Confirm a default value is present
    assert cfg.get("experiment", {}).get("random_seed") is not None
