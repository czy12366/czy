# Mark Six Research Framework (CZY)

This repository provides a lightweight Python scaffold for the Mark Six research framework under the `czy` package. It sets up common project structure, configuration, logging, deterministic seeding, and a minimal CLI to accelerate research and experimentation.

Risk disclaimer: This code is for research and educational purposes only. It is not production-hardened and may contain bugs. Use at your own risk. No warranty is provided.

## Quickstart

- Requirements: Python 3.8+
- Recommended: Use a virtual environment (e.g. `python -m venv .venv`)

Install dependencies using Poetry (recommended):

```
# Install Poetry if you don't have it
# https://python-poetry.org/docs/#installation
poetry install

# Run tests
poetry run pytest

# Run the CLI (example)
poetry run czy --help
```

Alternatively, using pip:

```
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt  # if you choose to maintain one
pytest
```

## Project layout

- `src/czy/`
  - `cli/` Typer-based CLI entrypoint
  - `utilities/` shared helpers (config, logging, seed, paths)
  - `data/`, `analytics/`, `models/`, `evaluation/` empty namespace packages to start
- `data/` shared data locations
  - `raw/`, `processed/`
- `reports/` report assets (e.g., figures)
- `notebooks/` notebooks scratch space
- `config.yaml` default configuration
- `tests/` basic smoke tests

## Configuration

Configuration is defined in `config.yaml` at the project root. Use `czy.utilities.config.load_config()` to load it.

The loader gracefully falls back to sane defaults if `PyYAML` is not installed or the file is missing.

## Logging

Use `czy.utilities.logging.get_logger(__name__)` to get a configured logger with a consistent format and levels.

## Deterministic seeding

Use `czy.utilities.seed.seed_everything(seed)` to seed Python, NumPy (if installed), and `PYTHONHASHSEED` for reproducible experiments.

## License

Unless otherwise specified, this project is provided without warranty. See repository metadata for license information.
