"""Statistics that more than one study uses."""

import numpy as np
import numpy.typing as npt


def describe(values: npt.NDArray[np.float64]) -> dict[str, int | float]:
    """Return n, mean, std (population), min, p50, p95 and max of values, with numpy."""
    return {
        "n": int(values.size),
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "min": float(np.min(values)),
        "p50": float(np.median(values)),
        "p95": float(np.percentile(values, 95)),
        "max": float(np.max(values)),
    }
