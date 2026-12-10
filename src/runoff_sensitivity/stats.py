"""Statistics used in the manuscript.

Every function here is descriptive: it summarises the retained products and
does not reconstruct the unavailable upstream processing.
"""
from __future__ import annotations

from collections import defaultdict

import numpy as np

from . import config, io


# ---------------------------------------------------------------------------
# Equal-model global sensitivity
# ---------------------------------------------------------------------------

def model_median_slopes(fits: list[dict]) -> dict[str, float]:
    """Median scenario slope for each model, from the retained linear fits."""
    grouped: dict[str, list[float]] = defaultdict(list)
    for row in fits:
        grouped[row["model"]].append(float(row["slope"]))
    return {model: float(np.median(values)) for model, values in grouped.items()}


def percentile_bootstrap(values: np.ndarray, n_boot: int, seed: int) -> np.ndarray:
    """Percentile bootstrap of the median, resampling units with replacement."""
    rng = np.random.default_rng(seed)
    draws = values[rng.integers(0, values.size, size=(n_boot, values.size))]
    return np.median(draws, axis=1)


def equal_model_slope(fits: list[dict]) -> dict:
    """Equal-model global slope with a percentile model-bootstrap interval.

    The resampling unit is the model, not the model-scenario fit, because
    scenario slopes within a model are dependent.
    """
    slopes = model_median_slopes(fits)
    values = np.array(list(slopes.values()), dtype=float)
    boot = percentile_bootstrap(values, config.N_BOOT_SLOPE, config.SEED)
    low, high = np.quantile(boot, [0.025, 0.975])
    return {
        "n_models": int(values.size),
        "n_fits": len(fits),
        "median_model_slope": float(np.median(values)),
        "bootstrap_low": float(low),
        "bootstrap_high": float(high),
        "n_bootstrap": config.N_BOOT_SLOPE,
        "seed": config.SEED,
        "resampling_unit": "model median scenario slope",
    }


def level_summary(members: list[dict]) -> list[dict]:
    """Per-level medians, record counts and distinct-model counts.

    Counts refer to the complete-window sample that enters the preferred
    estimate, not to the warming-date inventory in Table 1.
    """
    records: dict[float, list[dict]] = defaultdict(list)
    for row in members:
        records[float(row["nominal_level"])].append(row)
    summary = []
    for level in sorted(records):
        rows = records[level]
        sensitivity = np.array([float(r["sensitivity_pct_C"]) for r in rows])
        summary.append(
            {
                "level_degC": level,
                "n_records": len(rows),
                "n_models": len({r["model"] for r in rows}),
                "median_sensitivity_pct_C": float(np.median(sensitivity)),
                "q25_sensitivity_pct_C": float(np.quantile(sensitivity, 0.25)),
                "q75_sensitivity_pct_C": float(np.quantile(sensitivity, 0.75)),
            }
        )
    return summary


# ---------------------------------------------------------------------------
# Linearity diagnostics
# ---------------------------------------------------------------------------

def r2_summary(fits: list[dict]) -> dict:
    """Distribution of the retained model-scenario linear-fit R^2 values."""
    r2 = io.column(fits, "R_squared")
    q = np.quantile(r2, [0.0, 0.25, 0.5, 0.75, 1.0])
    return {
        "n_fits": int(r2.size),
        "min": float(q[0]),
        "q25": float(q[1]),
        "median": float(q[2]),
        "q75": float(q[3]),
        "max": float(q[4]),
    }


# ---------------------------------------------------------------------------
# Spatial fractions
# ---------------------------------------------------------------------------

def cell_frequency(values: np.ndarray, edges: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Counts and percentages of cells per bin, normalised by all valid cells.

    The percentages use the full valid-cell count, including the open-ended
    tails, so they sum to 100 for each generation.
    """
    counts, _ = np.histogram(values, bins=edges)
    return counts, 100.0 * counts / values.size


def cosine_weights(lat: np.ndarray) -> np.ndarray:
    """cos(latitude) weights broadcast over a (lat, lon) grid."""
    return np.cos(np.deg2rad(lat))[:, None]


def weighted_fraction(mask: np.ndarray, weights: np.ndarray) -> float:
    """Percentage of the weighted support occupied by ``mask``."""
    return float(100.0 * weights[mask].sum() / weights.sum())


def overlap_category(sensitivity: np.ndarray, support: np.ndarray, threshold: float) -> np.ndarray:
    """Classify cells where all three generation medians share a signed response.

    Returns an integer array: 0 outside the support, 1 dry, 2 wet.
    """
    category = np.zeros(support.shape, dtype=int)
    wet = support & (sensitivity > threshold).all(axis=0)
    dry = support & (sensitivity < -threshold).all(axis=0)
    category[wet] = 2
    category[dry] = 1
    return category


def nested_overlap(sensitivity: np.ndarray, support: np.ndarray, thresholds=config.THRESHOLDS):
    """Dry/wet masks at each threshold, ordered so that stronger classes nest."""
    result = {}
    for threshold in thresholds:
        result[threshold] = overlap_category(sensitivity, support, threshold)
    return result


def fpn_positive_fraction(fpn: np.ndarray) -> np.ndarray:
    """Positive fraction implied by FPN, valid only where no exact zeros occur.

    FPN is (N_positive - N_negative) / N_valid, so (1 + FPN) / 2 equals the
    positive fraction only when exact zeros are absent from the denominator.
    """
    return 0.5 * (1.0 + fpn)
