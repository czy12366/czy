from __future__ import annotations

from pathlib import Path


def get_project_root() -> Path:
    """Return project root by looking for pyproject.toml or .git.

    This walks up from the current file until a directory containing either
    pyproject.toml or .git is found. Falls back to three levels up if not found.
    """
    p = Path(__file__).resolve()
    for candidate in [p, *p.parents]:
        root = candidate if candidate.is_dir() else candidate.parent
        if (root / "pyproject.toml").exists() or (root / ".git").exists():
            return root
    return Path(__file__).resolve().parents[3]


def data_dir() -> Path:
    return get_project_root() / "data"


def raw_data_dir() -> Path:
    return data_dir() / "raw"


def processed_data_dir() -> Path:
    return data_dir() / "processed"


def reports_dir() -> Path:
    return get_project_root() / "reports"
