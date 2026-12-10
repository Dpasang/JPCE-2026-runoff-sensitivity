"""Shared paths and constants for the JPCE runoff-sensitivity analysis.

All paths are resolved relative to the repository root, so the scripts can be
run from any working directory.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
TABLES = DATA / "tables"
DERIVED = DATA / "derived"
GEO = DATA / "geo"
MASKS = ROOT / "masks"
OUTPUTS = ROOT / "outputs"
FIGURES = OUTPUTS / "figures"
TABLES_OUT = OUTPUTS / "tables"

#: The binary land mask ships with the repository: it is a 0/1 mask derived from
#: the model grid and contains no model output, so it can be redistributed.
MASK_FILE = MASKS / "common_binary_land_mask.nc"

#: Where the input data come from. The model output is not redistributed with
#: this repository; it is obtained from the ESGF archives. The derived tables
#: listed in data/manifest.json are available from the corresponding author on
#: reasonable request.
ESGF_CMIP6 = "https://esgf-node.llnl.gov/search/cmip6/"
ESGF_CMIP5 = "https://esgf-node.llnl.gov/search/cmip5/"
ESGF_CMIP3 = "https://esgf-node.llnl.gov/search/cmip3/"
NATURAL_EARTH = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"

# ---------------------------------------------------------------------------
# Analysis constants
# ---------------------------------------------------------------------------

#: Nominal global mean temperature levels above the 1971-2000 reference (degC).
LEVELS = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0)

#: Magnitude thresholds used for the candidate median-overlap regions (% degC-1).
THRESHOLDS = (5.0, 10.0)

#: Complete threshold sweep shown in Fig. S3 (% degC-1).
SWEEP = tuple(round(0.5 * i, 1) for i in range(0, 41))

#: Signed fraction-of-positive-negative index cutoffs used as a directional filter.
FPN_CUTOFF = 0.75

#: Baseline-runoff screens tested for the low-runoff sensitivity analysis (mm yr-1).
RUNOFF_CUTOFFS = (1, 5, 10, 25, 50)

#: Bootstrap settings reported in the manuscript.
N_BOOT_SLOPE = 10_000
N_BOOT_LEVEL = 4_000
SEED = 20261024

#: Display limits for the sensitivity colour scale (Fig. 3).
SENS_DISPLAY_LIMIT = 15.0
FPN_DISPLAY_LIMIT = 100.0

#: Colour-blind-safe palette used for the three CMIP generations.
GEN_COLORS = {3: "#0072B2", 5: "#009E73", 6: "#D55E00"}
GENERATIONS = (3, 5, 6)

#: Scenario colours for Fig. 1.
SCENARIO_COLORS = {
    "ssp126": "#1B7837",
    "ssp245": "#F2E30A",
    "ssp370": "#5A5A5A",
    "ssp585": "#3B6FD4",
}
SCENARIO_MARKERS = {"ssp126": "s", "ssp245": "o", "ssp370": "^", "ssp585": "v"}
SCENARIO_LABELS = {
    "ssp126": "SSP1-2.6",
    "ssp245": "SSP2-4.5",
    "ssp370": "SSP3-7.0",
    "ssp585": "SSP5-8.5",
}

#: Regional windows enlarged in Fig. S5 (name, [lon_min, lon_max, lat_min, lat_max]).
REGIONS = (
    ("Mediterranean", [-15.0, 45.0, 20.0, 55.0]),
    ("North America", [-135.0, -55.0, 15.0, 65.0]),
    ("East Africa", [20.0, 55.0, -20.0, 20.0]),
    ("South Asia", [55.0, 110.0, 0.0, 40.0]),
    ("Northern Eurasia", [0.0, 180.0, 40.0, 80.0]),
)

#: Map extent used for the global panels.
MAP_EXTENT = (-180.0, 180.0, -60.0, 85.0)

#: Fill values that appear in the archived NetCDF products.
FILL_THRESHOLD = -999.0
FILL_ABS_LIMIT = 1e18
