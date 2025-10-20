from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Optional

import typer

from .api import PredictionAPI
from .resources import (
    ensure_local_resources,
    last_synced_info,
    results_dir,
    update_data,
)

app = typer.Typer(add_completion=False, help="Prediction tool CLI (Typer)")


@app.command()
def version() -> None:
    from . import __version__

    typer.echo(__version__)


@app.command()
def predict(
    window_length: int = typer.Option(10, "-n", "--window-length", help="Window length (N)"),
    decay_lambda: float = typer.Option(0.05, "-l", "--decay-lambda", help="Decay lambda (λ)"),
    smoothing_alpha: float = typer.Option(0.1, "-a", "--smoothing-alpha", help="Smoothing alpha (α)"),
    top_k: int = typer.Option(6, "-k", "--top-k", help="Top K candidates"),
    seed: int = typer.Option(42, "-s", "--seed", help="Random seed"),
    include_special: bool = typer.Option(False, "--special/--no-special", help="Include special number"),
    export: Optional[str] = typer.Option(None, "-e", "--export", help="Export format: csv or json"),
    output_dir: Optional[Path] = typer.Option(None, "-o", "--output-dir", help="Output directory for exports"),
) -> None:
    """Run prediction and output ranked candidates with marginal probabilities."""
    api = PredictionAPI()
    data = api.predict(
        window_length=window_length,
        decay_lambda=decay_lambda,
        smoothing_alpha=smoothing_alpha,
        top_k=top_k,
        seed=seed,
        include_special=include_special,
    )

    # Print simple table
    typer.echo("rank,candidate,probability")
    for i, item in enumerate(data.get("ranked", []), start=1):
        typer.echo(f"{i},{item['candidate']},{item['prob']:.6f}")

    if export:
        path = api.export(data, fmt=export, output_dir=output_dir)
        typer.echo(f"Exported to: {path}")


@app.command("update-data")
def update_data_cmd() -> None:
    """Update latest draws (offline fallback)."""
    ensure_local_resources()
    from .model import Config

    cfg = Config.load()
    ok, msg = update_data(cfg.update_url)
    typer.echo(msg)


@app.command()
def gui() -> None:
    """Launch minimal GUI."""
    try:
        from .gui import main as gui_main
    except Exception as e:  # pragma: no cover - import-time issues
        typer.echo(f"GUI failed to start: {e}")
        raise typer.Exit(code=1)
    gui_main()


if __name__ == "__main__":
    app()
