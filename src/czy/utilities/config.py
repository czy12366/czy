from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, Optional

from .paths import get_project_root

logger = logging.getLogger(__name__)

# Minimal sane defaults if config.yaml is missing or PyYAML is not available
DEFAULT_CONFIG: Dict[str, Any] = {
    "project": {"name": "Mark Six Research", "author": "CZY Team"},
    "experiment": {"random_seed": 42},
    "logging": {
        "level": "INFO",
        "fmt": "[%(asctime)s] %(levelname)s %(name)s: %(message)s",
    },
    "paths": {
        "data": "data",
        "raw": "data/raw",
        "processed": "data/processed",
        "reports": "reports",
        "notebooks": "notebooks",
    },
}


def _deep_update(dst: Dict[str, Any], src: Dict[str, Any]) -> Dict[str, Any]:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            _deep_update(dst[k], v)
        else:
            dst[k] = v
    return dst


def _load_yaml_if_possible(path: Path) -> Optional[Dict[str, Any]]:
    try:
        import yaml  # type: ignore

        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        if not isinstance(data, dict):
            logger.warning("Config at %s is not a mapping. Using defaults.", path)
            return None
        return data
    except FileNotFoundError:
        logger.info("Config file %s not found. Using defaults.", path)
        return None
    except Exception as exc:  # pragma: no cover - environment dependent
        logger.warning("Failed to load YAML config (%s). Using defaults.", exc)
        return None


def load_config(path: Optional[Path] = None) -> Dict[str, Any]:
    """Load configuration from YAML with graceful fallback to defaults.

    - Looks for config.yaml in the project root if no path is provided.
    - If PyYAML is unavailable or an error occurs, returns DEFAULT_CONFIG.
    - Returns a dictionary of configuration values with defaults applied.
    """
    root = get_project_root()
    cfg_path = path or (root / "config.yaml")

    config = DEFAULT_CONFIG.copy()
    loaded = _load_yaml_if_possible(cfg_path)
    if loaded:
        config = _deep_update(config, loaded)

    # Resolve any relative paths against the project root
    paths = config.get("paths", {})
    for key in ["data", "raw", "processed", "reports", "notebooks"]:
        val = paths.get(key)
        if isinstance(val, str):
            paths[key] = str((root / val).resolve()) if not val.startswith("/") else val
    config["paths"] = paths

    return config
