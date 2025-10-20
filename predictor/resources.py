import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    yaml = None  # type: ignore

PACKAGE_NAME = "predictor"


def is_frozen() -> bool:
    return getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS")


def base_path() -> Path:
    if is_frozen():
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent


def resource_path(relative: str) -> Path:
    bp = base_path()
    p = (bp / relative).resolve()
    if p.exists():
        return p
    # When running as a module, resources may be alongside the package dir
    alt = (Path(__file__).resolve().parent / relative).resolve()
    if alt.exists():
        return alt
    # As a last resort, try package root + relative
    root = Path(__file__).resolve().parents[1]
    maybe = (root / relative).resolve()
    return maybe


def app_name() -> str:
    return "PredictorApp"


def user_data_dir() -> Path:
    # Windows: %APPDATA%\PredictorApp
    if os.name == "nt":
        base = os.getenv("APPDATA", str(Path.home() / "AppData" / "Roaming"))
        return Path(base) / app_name()
    # macOS/Linux: ~/.predictor_app
    return Path(os.getenv("XDG_DATA_HOME", str(Path.home() / f".{app_name().lower()}")))


def results_dir() -> Path:
    return user_data_dir() / "results"


def ensure_dirs() -> None:
    user_data_dir().mkdir(parents=True, exist_ok=True)
    results_dir().mkdir(parents=True, exist_ok=True)


def packaged_data_dir() -> Path:
    return resource_path("data")


def packaged_config_path() -> Path:
    return resource_path("config.yaml")


def packaged_weights_path() -> Path:
    return resource_path("model_weights.json")


def local_data_path() -> Path:
    return user_data_dir() / "data.csv"


def local_config_path() -> Path:
    return user_data_dir() / "config.yaml"


def local_weights_path() -> Path:
    return user_data_dir() / "model_weights.json"


def meta_path() -> Path:
    return user_data_dir() / "meta.json"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def load_yaml(path: Path) -> dict:
    text = read_text(path)
    if yaml is not None:
        return yaml.safe_load(text) or {}
    # Minimal YAML parser for key: value pairs
    data: dict = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = _parse_scalar(v.strip())
    return data


def _parse_scalar(v: str):
    if v.lower() in {"true", "false"}:
        return v.lower() == "true"
    try:
        if "." in v:
            return float(v)
        return int(v)
    except Exception:
        return v.strip("'\"")


def load_json(path: Path) -> dict:
    return json.loads(read_text(path))


def save_json(path: Path, data: dict) -> None:
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2))


def ensure_local_resources() -> None:
    ensure_dirs()
    # Copy config and weights if not present
    if not local_config_path().exists() and packaged_config_path().exists():
        shutil.copy2(packaged_config_path(), local_config_path())
    if not local_weights_path().exists() and packaged_weights_path().exists():
        shutil.copy2(packaged_weights_path(), local_weights_path())
    # Copy dataset
    if not local_data_path().exists():
        sample = packaged_data_dir() / "sample_data.csv"
        if sample.exists():
            shutil.copy2(sample, local_data_path())
    # Write meta if missing
    if not meta_path().exists():
        save_json(
            meta_path(),
            {
                "last_synced": None,
                "offline": True,
                "notes": "Initial local setup created.",
            },
        )


def last_synced_info() -> dict:
    if meta_path().exists():
        try:
            return load_json(meta_path())
        except Exception:
            pass
    return {"last_synced": None, "offline": True}


def mark_synced(offline: bool) -> None:
    info = last_synced_info()
    info["last_synced"] = datetime.utcnow().isoformat() + "Z"
    info["offline"] = offline
    save_json(meta_path(), info)


def update_data(update_url: Optional[str] = None) -> tuple[bool, str]:
    """Attempt to update dataset from a remote URL.

    If update_url is None or fetch fails, we simply refresh the local copy of the
    packaged sample data and mark offline mode.
    Returns (success, message).
    """
    ensure_local_resources()
    offline = True
    if update_url:
        try:
            import urllib.request

            with urllib.request.urlopen(update_url, timeout=5) as resp:
                content = resp.read().decode("utf-8")
                # Save fetched content as new dataset if looks like CSV
                if "," in content or "\n" in content:
                    write_text(local_data_path(), content)
                    offline = False
                    mark_synced(offline)
                    return True, "数据已更新 (online)."
        except Exception:
            pass
    # Fallback: copy packaged sample
    sample = packaged_data_dir() / "sample_data.csv"
    if sample.exists():
        shutil.copy2(sample, local_data_path())
        mark_synced(offline)
        return True, "已更新为内置示例数据 (offline)."
    mark_synced(offline)
    return False, "未找到内置示例数据。"
