# Cross-generation comparison of global runoff sensitivity and candidate hotspots

Analysis code for the manuscript

> Zhang X., Huang Z., Zhang J., Qiu B., Luo Y., Li C., Ning L.
> *Cross-generation comparison of global runoff sensitivity and candidate hotspots.*
> Physics and Chemistry of the Earth (manuscript JPCE-D-26-01670R1).

The study estimates how global runoff responds to global mean temperature (GMT)
rise in CMIP6, and compares the retained CMIP3, CMIP5 and CMIP6 sensitivity
fields to identify **candidate** regions where the three generation-level
medians share a signed response above a common magnitude threshold.

This repository contains **code only**, released under the MIT licence (see
[`LICENSE`](LICENSE)). The input data are archived separately (see
[Input data](#input-data)); the CMIP model output is not redistributed here and
remains subject to the terms of the ESGF archives and of the modelling centres
that produced it.

## Repository layout

| Path | Content |
|---|---|
| `src/runoff_sensitivity/` | Analysis and plotting modules |
| `scripts/00_check_data.py` | Verify that the input data archive is unpacked correctly |
| `scripts/01_global_sensitivity.py` | Preferred equal-model estimate and its bootstrap interval |
| `scripts/02_linearity.py` | Linearity diagnostics of the retained model-scenario fits |
| `scripts/03_spatial_diagnostics.py` | Mask audit, display limits, frequency table, overlap fractions |
| `scripts/04_figures.py` | All main and supplementary figures |
| `masks/` | Binary land mask used by the spatial diagnostics (included) |
| `data/README.md` | Where to download the input data and how to install it |
| `data/manifest.json` | Expected file names, sizes and SHA-256 checksums |
| `docs/DATA_DESCRIPTION.md` | Column-level description of every table and field |
| `outputs/` | Created at run time; figures and regenerated tables are written here |

## Input data

Model output is not redistributed with this repository.

- **CMIP6:** <https://esgf-node.llnl.gov/search/cmip6/> — `mrro` (Lmon) and `tas`
  (Amon), historical plus SSP1-2.6, SSP2-4.5, SSP3-7.0 and SSP5-8.5, 31 models
- **CMIP5:** <https://esgf-node.llnl.gov/search/cmip5/>
- **CMIP3:** <https://esgf-node.llnl.gov/search/cmip3/>
- **Coastlines:** fetched automatically on first use from the Natural Earth 1:110m
  vector set and cached in `data/geo/` (public domain)

The scripts read eight derived files (five summary tables, three gridded
products) rather than the raw model output. One of them, the binary land mask,
ships with the repository in `masks/`: it is a 0/1 mask on the model grid,
contains no model output, and is redistributed so that the spatial diagnostics
can be rerun. The other seven are available from the corresponding author on
reasonable request; [`data/README.md`](data/README.md) lists the expected names,
sizes and checksums, and `scripts/00_check_data.py` verifies an installation.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .

python scripts/00_check_data.py             # verifies the unpacked data against the manifest
python scripts/01_global_sensitivity.py     # 2.88 %/°C, 95 % model bootstrap 2.51-3.58
python scripts/02_linearity.py              # R^2 median 0.977, IQR 0.910-0.991
python scripts/03_spatial_diagnostics.py    # mask audit, display limits, overlap fractions
python scripts/04_figures.py                # all main and supplementary figures
```

`01` and `02` need only NumPy. `03` and `04` also need netCDF4 and matplotlib.
If the data are missing, every script stops with the download location instead of
a traceback.

Expected console output for the headline estimate:

```
models: 31, model-scenario fits: 70
median model slope: 2.88 %/degC (95% model bootstrap 2.51-3.58)
```

## Definitions used in the code

- **Global relative change.** `G = 100 * Σ w(R - R0) / Σ w R0` with `w = cos(latitude)`
  on identical valid cells. Spatial aggregation happens **before** the division,
  so this is a ratio of sums and not an average of grid-cell percentages.
- **Preferred estimate.** Ordinary least squares of `G` against actual warming,
  with an intercept, fitted to each model-scenario sequence with at least four
  levels; scenario slopes are combined by the within-model median, then the
  median across models. The interval is a percentile bootstrap that resamples
  the 31 model medians with replacement (10,000 draws, seed 20261024).
- **FPN.** `(N_positive - N_negative) / N_valid`. Exact zeros stay in the
  denominator and contribute to neither signed count, so `(1 + FPN) / 2` equals
  the positive fraction only when no zeros occur.
- **Candidate median-overlap region.** A cell where all three generation-level
  median fields share a sign and exceed the threshold. This describes overlap
  among three median maps; it does not establish agreement among individual
  models within a generation.

## Coverage and limits

The code reproduces the reported statistics and figures from the archived
products. It does **not** contain:

- raw CMIP3, CMIP5 or CMIP6 model output (CMIP6 is available from ESGF under the
  historical and SSP experiments described in the manuscript);
- the original processing chain that produced the archived generation-level
  sensitivity and FPN fields, whose upstream order and weights of the model,
  scenario and warming-level reductions cannot be reconstructed from the
  retained products;
- the numerical 2014-2015 historical-to-SSP seam test, which requires the
  original time series.

The generation-level fields are therefore analysed as fixed archived products.

## Citation

See `CITATION.cff`. Please cite the article, the data archive and this repository.

## Licence

Code is released under the MIT licence (`LICENSE`). The Natural Earth layers
fetched at run time are public domain.
