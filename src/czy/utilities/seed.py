import os
import random
from typing import Optional


def seed_everything(seed: Optional[int] = 42) -> int:
    """Seed Python, NumPy (if available), and set PYTHONHASHSEED.

    Returns the seed used.
    """
    if seed is None:
        seed = 42

    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)

    try:  # NumPy is optional at runtime
        import numpy as np  # type: ignore

        np.random.seed(seed)
    except Exception:  # pragma: no cover - optional dependency
        pass

    return seed
