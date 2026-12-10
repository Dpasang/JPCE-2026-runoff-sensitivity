"""Spatial diagnostics on the retained generation-level fields.

Requires netCDF4 (see requirements.txt).

Outputs
-------
outputs/tables/mask_audit.json
outputs/tables/table_s6_display_limits.csv
outputs/tables/fig4_frequency.csv
outputs/tables/table_s2_overlap_fractions.csv
"""
from __future__ import annotations

import json

import numpy as np

from runoff_sensitivity import config, figures, io, maps, stats


def as_fraction(fpn: np.ndarray) -> np.ndarray:
    """Return FPN as a dimensionless fraction.

    The archived product may store FPN either as a fraction (-1 to 1) or in
    percent (-100 to 100). The scale is detected from the data so that the
    signed filter is applied consistently.
    """
    finite = np.isfinite(fpn)
    if not finite.any():
        return fpn
    return fpn / 100.0 if np.nanmax(np.abs(fpn[finite])) > 1.5 else fpn


def weighted_share(target: np.ndarray, support: np.ndarray, weights: np.ndarray) -> float:
    """Percentage of the cosine-weighted common support occupied by ``target``."""
    denominator = weights[support].sum()
    return float(100.0 * weights[target & support].sum() / denominator)


def main() -> None:
    lat, lon, sensitivity, fpn, field_attrs = io.load_retained_fields()
    mask, mask_attrs = io.load_land_mask()
    support = io.common_support(mask, sensitivity, fpn)
    weights = np.broadcast_to(stats.cosine_weights(lat), mask.shape)

    try:
        greenland = maps.greenland_grid_mask(lon, lat)
        greenland_polygon_cells = int(greenland.sum())
        greenland_cells_in_mask = int((mask & greenland).sum())
        greenland_note = "Natural Earth 1:110m country polygons"
    except FileNotFoundError as exc:
        greenland_polygon_cells = None
        greenland_cells_in_mask = None
        greenland_note = f"unavailable without the Natural Earth layer: {exc}"

    audit = {
        "mask_cells": int(mask.sum()),
        "common_valid_cells": int(support.sum()),
        "cells_south_of_60S_in_mask": int(mask[lat < -60].sum()),
        "greenland_polygon_cells": greenland_polygon_cells,
        "greenland_cells_in_mask": greenland_cells_in_mask,
        "greenland_audit_source": greenland_note,
        "field_attributes": field_attrs,
        "mask_attributes": mask_attrs,
    }

    limits = figures.fig3_display_limits(sensitivity, support)
    frequency_rows = []
    for index, generation in enumerate(config.GENERATIONS):
        _, percent = stats.cell_frequency(sensitivity[index][support], figures.BIN_EDGES)
        for label, share in zip(figures.BIN_LABELS, percent):
            frequency_rows.append(
                {
                    "generation": generation,
                    "bin_pct_C": label,
                    "percentage_valid_cells": float(share),
                }
            )

    fpn_fraction = np.stack([as_fraction(fpn[i]) for i in range(fpn.shape[0])])
    overlap_rows = []
    for threshold in config.THRESHOLDS:
        for direction, name in ((-1, "Dry"), (1, "Wet")):
            signed = (direction * sensitivity > threshold).all(axis=0)
            filtered = signed & (direction * fpn_fraction >= config.FPN_CUTOFF).all(axis=0)
            overlap_rows.append(
                {
                    "class": f"{name}-{int(threshold)}",
                    "threshold_pct_C": threshold,
                    "cosine_weighted_pct": weighted_share(signed, support, weights),
                    "cosine_weighted_pct_signed_fpn": weighted_share(filtered, support, weights),
                    "unweighted_pct": float(100.0 * (signed & support).sum() / support.sum()),
                    "unweighted_pct_signed_fpn": float(100.0 * (filtered & support).sum() / support.sum()),
                }
            )

    config.TABLES_OUT.mkdir(parents=True, exist_ok=True)
    (config.TABLES_OUT / "mask_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    io.write_table("table_s6_display_limits.csv", limits)
    io.write_table("fig4_frequency.csv", frequency_rows)
    io.write_table("table_s2_overlap_fractions.csv", overlap_rows)

    print(json.dumps({k: v for k, v in audit.items() if not k.endswith("attributes")}, indent=2))
    print("\nTable S6, fractions outside the ±15 %/degC display limits:")
    for row in limits:
        print(
            f"  CMIP{row['generation']}: below -15 {row['below_minus15_pct']:.2f} %, "
            f"above +15 {row['above_plus15_pct']:.2f} %"
        )
    print("\nCandidate median-overlap fractions (cosine weighted / signed-FPN filtered):")
    for row in overlap_rows:
        print(
            f"  {row['class']:>7}: {row['cosine_weighted_pct']:.2f} % "
            f"-> {row['cosine_weighted_pct_signed_fpn']:.2f} %"
        )


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as exc:
        raise SystemExit(f"\n{exc}\n") from None
