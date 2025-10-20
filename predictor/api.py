from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Tuple

from .model import Config, ensemble_score, load_draws
from .resources import ensure_local_resources, results_dir


class PredictionAPI:
    def __init__(self) -> None:
        ensure_local_resources()
        self.config = Config.load()

    def predict(
        self,
        window_length: int,
        decay_lambda: float,
        smoothing_alpha: float,
        top_k: int,
        seed: int,
        include_special: bool,
    ) -> Dict:
        draws = load_draws()
        res = ensemble_score(
            draws=draws,
            numbers_range=self.config.numbers_range,
            window_length=window_length,
            decay_lambda=decay_lambda,
            smoothing_alpha=smoothing_alpha,
            seed=seed,
            include_special=include_special,
            special_range=self.config.special_range,
        )
        ranked = res.ranked[:top_k]
        result = {
            "ranked": [{"candidate": c, "prob": p} for c, p in ranked],
            "marginals": {str(c): p for c, p in res.marginals},
            "config": {
                "numbers_range": self.config.numbers_range,
                "draw_size": self.config.draw_size,
                "special_range": self.config.special_range,
            },
        }
        if include_special and res.special_ranked is not None:
            result["special"] = [{"candidate": c, "prob": p} for c, p in res.special_ranked]
        return result

    def export(self, data: Dict, fmt: str = "csv", output_dir: Path | None = None) -> Path:
        out_dir = output_dir or results_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        if fmt.lower() == "json":
            out = out_dir / "prediction.json"
            out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            return out
        # CSV: write ranked results
        out = out_dir / "prediction.csv"
        with out.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["rank", "candidate", "probability"])
            for i, item in enumerate(data.get("ranked", []), start=1):
                writer.writerow([i, item.get("candidate"), f"{item.get('prob'):.6f}"])
        return out
