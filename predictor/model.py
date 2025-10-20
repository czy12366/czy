from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Tuple

from .resources import (
    ensure_local_resources,
    load_json,
    load_yaml,
    local_config_path,
    local_data_path,
    packaged_config_path,
)


@dataclass
class Config:
    numbers_range: int = 49
    draw_size: int = 6
    special_range: int = 10
    update_url: str | None = None

    @staticmethod
    def load() -> "Config":
        ensure_local_resources()
        path = local_config_path() if local_config_path().exists() else packaged_config_path()
        data = load_yaml(path)
        return Config(
            numbers_range=int(data.get("numbers_range", 49)),
            draw_size=int(data.get("draw_size", 6)),
            special_range=int(data.get("special_range", 10)),
            update_url=(data.get("update_url") or None),
        )


@dataclass
class PredictionResult:
    ranked: List[Tuple[int, float]]
    marginals: List[Tuple[int, float]]
    special_ranked: List[Tuple[int, float]] | None


@dataclass
class Draw:
    date: str
    numbers: List[int]
    special: int | None


def load_draws(path: Path | None = None) -> List[Draw]:
    ensure_local_resources()
    p = path or local_data_path()
    draws: List[Draw] = []
    if not p.exists():
        return draws
    text = p.read_text(encoding="utf-8").splitlines()
    # Expect header: draw_date,numbers,special
    for i, line in enumerate(text):
        if i == 0:
            continue
        if not line.strip():
            continue
        parts = [x.strip() for x in line.split(",")]
        if len(parts) < 2:
            continue
        date = parts[0]
        numbers = [int(x) for x in parts[1].split() if x.isdigit()]
        special = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else None
        draws.append(Draw(date=date, numbers=numbers, special=special))
    return draws


def _weights(length: int, decay_lambda: float) -> List[float]:
    # Most recent draw has index 0
    return [math.exp(-decay_lambda * i) for i in range(length)]


def _jitter(seed: int, n: int, scale: float = 1e-9) -> List[float]:
    rnd = random.Random(seed)
    return [rnd.random() * scale for _ in range(n)]


def ensemble_score(
    draws: Iterable[Draw],
    numbers_range: int,
    window_length: int,
    decay_lambda: float,
    smoothing_alpha: float,
    seed: int | None = None,
    include_special: bool = False,
    special_range: int | None = None,
) -> PredictionResult:
    # Consider only last window_length draws, most recent first
    ds = list(reversed(list(draws)))  # oldest first -> reverse to recent-first next
    ds = list(reversed(ds[-window_length:])) if window_length > 0 else list(reversed(ds))

    # counts for candidates 1..numbers_range
    counts = [smoothing_alpha] * numbers_range
    weights = _weights(len(ds), decay_lambda)
    for idx, d in enumerate(ds):
        w = weights[idx] if idx < len(weights) else 1.0
        for n in d.numbers:
            if 1 <= n <= numbers_range:
                counts[n - 1] += w

    # add jitter for tie-breaking
    if seed is not None:
        jit = _jitter(seed, numbers_range)
        counts = [c + j for c, j in zip(counts, jit)]

    total = sum(counts)
    probs = [c / total if total > 0 else 0.0 for c in counts]

    marginals = sorted([(i + 1, p) for i, p in enumerate(probs)], key=lambda x: x[1], reverse=True)
    ranked = marginals  # same ordering

    special_ranked: List[Tuple[int, float]] | None = None
    if include_special:
        r = special_range or 0
        if r <= 0:
            r = 10
        scounts = [smoothing_alpha] * r
        for idx, d in enumerate(ds):
            w = weights[idx] if idx < len(weights) else 1.0
            if d.special and 1 <= d.special <= r:
                scounts[d.special - 1] += w
        if seed is not None:
            jit2 = _jitter(seed + 1, r)
            scounts = [c + j for c, j in zip(scounts, jit2)]
        stotal = sum(scounts)
        sprobs = [c / stotal if stotal > 0 else 0.0 for c in scounts]
        special_ranked = sorted([(i + 1, p) for i, p in enumerate(sprobs)], key=lambda x: x[1], reverse=True)

    return PredictionResult(ranked=ranked, marginals=marginals, special_ranked=special_ranked)
