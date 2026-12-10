# Input data

This repository ships **code and the land mask only**. The model output is not
redistributed here.

## Where the data come from

| Data | Source |
|---|---|
| CMIP6 monthly total runoff (`mrro`, Lmon) and near-surface air temperature (`tas`, Amon), historical plus SSP1-2.6, SSP2-4.5, SSP3-7.0 and SSP5-8.5, 31 models | <https://esgf-node.llnl.gov/search/cmip6/> |
| CMIP5 comparison fields | <https://esgf-node.llnl.gov/search/cmip5/> |
| CMIP3 comparison fields | <https://esgf-node.llnl.gov/search/cmip3/> |
| Coastline geometry (Natural Earth 1:110m) | downloaded automatically on first use and cached in `data/geo/` |

Search the ESGF portal for the experiment, variable and model of interest, then
download through the node's HTTPS or Globus transfer option. The CMIP3 and CMIP5
comparison fields used here are the retained products associated with Tang and
Lettenmaier (2012) and Zhang et al. (2014); the CMIP6 analysis is described in
Section 2 of the manuscript.

## Direct inputs to the scripts

The scripts read eight derived files, not the raw model output: five summary
tables and three gridded products. One of them, the binary land mask, is
included in this repository under `masks/` because it contains no model output.
The remaining seven are the processed stage that the manuscript reports, and they
are **available from the corresponding author on reasonable request**.

Expected location and names:

```
masks/
└── common_binary_land_mask.nc          <- included in this repository

data/
├── tables/
│   ├── cmip6_corrected_global_members.csv
│   ├── cmip6_corrected_linearity.csv
│   ├── cmip6_corrected_equal_model_summary.csv
│   ├── cmip6_corrected_low_runoff_agreement.csv
│   └── archived_hotspot_threshold_sweep.csv
└── derived/
    ├── archived_fpn_sen_cmips_1971-2000.nc
    └── cmip6_corrected_maps_level_2.0.npz
```

A copy of the mask placed in `data/derived/` is also accepted, so an archive
supplied by the author works without moving anything.

## Verifying an installation

```bash
python scripts/00_check_data.py
```

The checker compares each file against `data/manifest.json` (byte size and
SHA-256) and reports anything missing or altered, together with the download
sources above. The land mask is reported separately: it should verify 1/1 on a
fresh clone, while the other seven files read 0/7 until they are supplied.

## File list

| File | Bytes | SHA-256 (first 12) | Content |
|---|---:|---|---|
| `tables/cmip6_corrected_global_members.csv` | 103,481 | `c3f0069ae467` | 485 complete-window CMIP6 responses; input to the preferred equal-model estimate |
| `tables/cmip6_corrected_linearity.csv` | 13,892 | `73ad0da1e3de` | 70 model-scenario linear fits; input to the slope and R² summaries |
| `tables/cmip6_corrected_equal_model_summary.csv` | 1,564 | `bf5b63f30dbe` | Level-specific medians and bootstrap intervals |
| `tables/cmip6_corrected_low_runoff_agreement.csv` | 43,897 | `4b3d1abf62b9` | Baseline-runoff screen at 0, 1, 5, 10, 25 and 50 mm yr⁻¹ |
| `tables/archived_hotspot_threshold_sweep.csv` | 56,707 | `f37493be3978` | Complete 0–20 % °C⁻¹ threshold sweep; input to Fig. S3 |
| `derived/archived_fpn_sen_cmips_1971-2000.nc` | 8,332,981 | `47d031370f35` | Retained CMIP3/5/6 sensitivity and FPN fields on the common 0.5° grid |
| `masks/common_binary_land_mask.nc` **(included)** | 1,045,840 | `e5e0d46ff941` | Binary land mask (1 = land, 0 = ocean), no fractional coastal weights, excludes Antarctica and Greenland |
| `derived/cmip6_corrected_maps_level_2.0.npz` | 767,472 | `546138002c08` | Equal-model CMIP6 relative/absolute maps at nominal 2 °C; input to Fig. S2 |

Column-level descriptions of every table and field are in
`../docs/DATA_DESCRIPTION.md`.

## Coverage limits

The code reproduces the reported statistics and figures from these products. It
does not contain, and cannot reconstruct:

- the original processing chain that produced the archived generation-level
  sensitivity and FPN fields, whose upstream order and weights of the model,
  scenario and warming-level reductions are not recoverable from the retained
  products;
- the numerical 2014–2015 historical-to-SSP seam test, which requires the
  original time series.
