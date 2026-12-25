"""Policy-only composite. The bridge supplies the unchanged v48/v9 trade tape."""

import numpy as np


def generate_events(grid, instrument, params) -> np.ndarray:
    """Add no generic decisions, regardless of bars, session length or policy."""
    return np.empty((0, 7), dtype=np.int64)
