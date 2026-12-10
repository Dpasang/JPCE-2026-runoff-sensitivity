"""Render the manuscript and supplementary figures from the retained products.

The table-based figures (Fig. 1, S1, S3, S4) need only matplotlib and NumPy.
The field-based figures (Fig. 3, 4, 5, S2, S5) additionally need netCDF4 and
the archived NetCDF products; if either is unavailable they are skipped with a
message rather than aborting the whole run.

Outputs
-------
outputs/figures/Fig1_global_response_median.{pdf,svg,png}
outputs/figures/Fig3_generation_fields.{pdf,svg,png}
outputs/figures/Fig4_cell_frequency_zonal.{pdf,svg,png}
outputs/figures/Fig5_candidate_overlap.{pdf,svg,png}
outputs/figures/FigS1_level_sensitivity.{pdf,svg,png}
outputs/figures/FigS2_relative_absolute.{pdf,svg,png}
outputs/figures/FigS3_threshold_sweep.{pdf,svg,png}
outputs/figures/FigS4_linearity_distribution.{pdf,svg,png}
outputs/figures/FigS5_regional_overlap.{pdf,svg,png}
"""
from __future__ import annotations

from runoff_sensitivity import figures, io, stats


def table_figures() -> None:
    """Figures built from the archived tables only."""
    members = io.read_table("cmip6_corrected_global_members.csv")
    fits = io.read_table("cmip6_corrected_linearity.csv")
    sweep = io.read_table("archived_hotspot_threshold_sweep.csv")

    figures.save(figures.fig1_median_curves(members), "Fig1_global_response_median")
    figures.save(figures.figs1_level_sensitivity(stats.level_summary(members)), "FigS1_level_sensitivity")
    figures.save(figures.figs3_threshold_sweep(sweep), "FigS3_threshold_sweep")
    figures.save(figures.figs4_linearity(fits), "FigS4_linearity_distribution")


def field_figures() -> None:
    """Figures that need the archived gridded fields."""
    level_maps = io.load_cmip6_level_maps(2.0)
    lat, lon, sensitivity, fpn, _ = io.load_retained_fields()
    mask, _ = io.load_land_mask()
    support = io.common_support(mask, sensitivity, fpn)

    figures.save(figures.figs2_relative_absolute(level_maps), "FigS2_relative_absolute")
    figures.save(figures.fig3_fields(lat, lon, sensitivity, fpn, support), "Fig3_generation_fields")
    fig4, _ = figures.fig4_frequency_zonal(lat, sensitivity, support)
    figures.save(fig4, "Fig4_cell_frequency_zonal")
    figures.save(figures.fig5_overlap(lat, lon, sensitivity, support), "Fig5_candidate_overlap")
    figures.save(figures.figs5_regions(lat, lon, sensitivity, support), "FigS5_regional_overlap")


def main() -> None:
    table_figures()
    try:
        field_figures()
    except ImportError as exc:
        print(f"Skipped the field-based figures: {exc}")
        print("Install netCDF4 (pip install -r requirements.txt) to render Fig. 3-5, S2 and S5.")
    print(f"figures written to {figures.config.FIGURES}")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as exc:
        raise SystemExit(f"\n{exc}\n") from None
