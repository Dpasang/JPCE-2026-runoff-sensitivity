# Data description

All files are derived products. No raw CMIP output is redistributed here.

The seven tables and archived fields described below are **not** stored in this
repository. CMIP6 and CMIP5 model output is available from ESGF (see
`../data/README.md` for the exact portals, experiments and variables). The
derived inputs that the scripts read are available from the corresponding author
on reasonable request; place them under `data/tables/` and `data/derived/` and
verify with `scripts/00_check_data.py`. The one exception is the binary land
mask, which ships in `masks/` and is described at the end of this file.

## `data/tables/`

### `cmip6_corrected_global_members.csv` (485 rows)

One row per complete 30-year window that enters the preferred CMIP6 estimate.

| Column | Meaning |
|---|---|
| `model` | CMIP6 model name (31 distinct models) |
| `scenario` | `ssp126`, `ssp245`, `ssp370` or `ssp585` |
| `nominal_level` | Target GMT level above 1971-2000 (°C) |
| `actual_warming` | Window-mean GMT anomaly used as the denominator (°C) |
| `start`, `end` | First and last year of the 30-year window |
| `global_change_pct` | Global relative runoff change `G` for the window (%) |
| `sensitivity_pct_C` | `G / actual_warming` (% °C⁻¹) |
| `support_cells` | Number of valid cells used in the ratio of sums |
| `note` | Window selection rule |

Windows start in 2001 or later, so they do not overlap the 1971-2000 reference
period, and the window-mean anomaly lies within 0.25 °C of the nominal level.

### `cmip6_corrected_linearity.csv` (70 rows)

One row per model-scenario sequence with at least four warming levels. Columns:
`model`, `scenario`, `n_levels`, `slope` (% °C⁻¹), `intercept` (%), `R_squared`,
`RMSE`, `quadratic_RMSE`, `note`. Windows overlap across warming levels, so the
fits are descriptive rather than independent replicates.

### `cmip6_corrected_equal_model_summary.csv` (8 rows)

Level-specific summaries. Columns: `level` (°C), `unique_models`,
`model_scenarios`, `median` (% °C⁻¹), `bootstrap_low`, `bootstrap_high`, `note`.
The interval resamples models, not model-scenario records.

### `cmip6_corrected_low_runoff_agreement.csv` (576 rows)

Baseline-runoff screen for the separate CMIP6 analysis. Columns: `level`,
`baseline_cutoff_mm_yr` (0, 1, 5, 10, 25, 50), `magnitude` (5 or 10 % °C⁻¹),
`direction` (-1 drying, +1 wetting), `unique_model_sign_fraction` (0, 0.667 or
0.75), `eligible_area_pct_fixed_mask`, `hotspot_area_pct_fixed_mask`,
`hotspot_area_pct_eligible`. Area percentages use the cosine-weighted fixed mask
as the reporting denominator.

### `archived_hotspot_threshold_sweep.csv` (328 rows)

Complete 0-20 % °C⁻¹ sweep of the candidate median-overlap extent. Columns:
`magnitude`, `min_signed_FPN` (0, 0.667, 0.75 or 0.875), `direction`,
`cell_fraction_pct` (unweighted valid cells), `area_fraction_pct`
(cosine-weighted), `interpretation`.

## `data/derived/`

### `archived_fpn_sen_cmips_1971-2000.nc`

Generation-level fields on a common 0.5° grid. Variables: `lat`, `lon`,
`cmip3sen`, `cmip5sen`, `cmip6sen` (sensitivity, % °C⁻¹), `cmip3fpn`,
`cmip5fpn`, `cmip6fpn` (fraction-of-positive-negative index). These are fixed
archived summaries across the available scenarios and warming levels; the
upstream reduction order and weights cannot be reconstructed from them.
Missing values use a fill value at or below -999.

### `masks/common_binary_land_mask.nc`

Included in this repository. NetCDF-3 file with `mask_array` (int32, 360 × 720,
0.5° grid), `lat` and `lon`. Cells equal to one are included with the full
cosine-latitude weight, without fractional coastal-area multiplication; the file
contains 59,076 land cells. The mask excludes Antarctica and Greenland;
`03_spatial_diagnostics.py` reports the retained cell counts south of 60° S and
inside the Natural Earth Greenland polygons as an audit rather than relying on
the file name. A copy under `data/derived/` is also accepted.

### `cmip6_corrected_maps_level_2.0.npz`

Equal-model CMIP6 maps at nominal 2 °C. Arrays: `lat`, `lon`, `relative`
(% °C⁻¹), `absolute` (mm yr⁻¹ °C⁻¹), `baseline` (mm yr⁻¹), `FPN`,
`unique_model_count`.

## `data/geo/`

Natural Earth 1:110m `ne_110m_coastline.geojson` and
`ne_110m_admin_0_countries.geojson`, used only to draw map outlines and to
locate Greenland for the mask audit. Public domain.

## Reproducibility note

`scripts/01` and `scripts/02` regenerate the headline statistics directly from
the tables and reproduce the values reported in the manuscript (2.88 % °C⁻¹,
95 % interval 2.51-3.58 % °C⁻¹; median R² 0.977, interquartile range
0.910-0.991). `scripts/03` and `scripts/04` additionally require the archived
NetCDF fields and the plotting stack.
