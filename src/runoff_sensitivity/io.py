"""Readers for the retained tables, archived fields and coastline geometry.

The archived products are the processed fields that accompany the manuscript.
No raw CMIP output is included in this repository, so these loaders read only
derived NetCDF/NumPy products and comma-separated tables.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from . import config


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

def _missing(kind: str, name: str, path: Path) -> FileNotFoundError:
    """Build a consistent, actionable error for absent input files."""
    return FileNotFoundError(
        f"{kind} '{name}' was not found at {path}.\n"
        f"This repository ships code only. The model output is available from ESGF "
        f"({config.ESGF_CMIP6} for CMIP6, {config.ESGF_CMIP5} for CMIP5). The derived "
        f"inputs that the scripts read are available from the corresponding author on "
        f"reasonable request; see data/README.md for the expected names and checksums."
    )


def read_table(name: str) -> list[dict]:
    """Read one CSV table from ``data/tables`` as a list of dictionaries."""
    path = config.TABLES / name
    if not path.exists():
        raise _missing("Table", name, path)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_table(name: str, rows: list[dict]) -> Path:
    """Write a list of dictionaries to ``outputs/tables`` and return the path."""
    config.TABLES_OUT.mkdir(parents=True, exist_ok=True)
    path = config.TABLES_OUT / name
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path


def column(rows: list[dict], key: str) -> np.ndarray:
    """Return one column of a table as a float array."""
    return np.array([float(row[key]) for row in rows], dtype=float)


def text_column(rows: list[dict], key: str) -> list[str]:
    """Return one column of a table as a list of strings."""
    return [row[key] for row in rows]


# ---------------------------------------------------------------------------
# Archived gridded fields
# ---------------------------------------------------------------------------

def _clean(array: np.ndarray) -> np.ndarray:
    """Replace archived fill values with NaN."""
    values = np.ma.filled(array, np.nan).astype(float).squeeze()
    values[(values <= config.FILL_THRESHOLD) | (np.abs(values) > config.FILL_ABS_LIMIT)] = np.nan
    return values


def load_retained_fields(path: Path | None = None):
    """Load the retained CMIP3/5/6 sensitivity and FPN fields.

    Returns ``(lat, lon, sensitivity, fpn, attrs)`` where ``sensitivity`` and
    ``fpn`` have shape ``(3, nlat, nlon)`` ordered CMIP3, CMIP5, CMIP6.
    """
    from netCDF4 import Dataset  # imported here so table-only scripts run without it

    path = path or config.DERIVED / "archived_fpn_sen_cmips_1971-2000.nc"
    if not path.exists():
        raise _missing("Archived field", path.name, path)
    with Dataset(path) as ds:
        lat = np.asarray(ds["lat"][:]).squeeze().astype(float)
        lon = np.asarray(ds["lon"][:]).squeeze().astype(float)
        sensitivity = np.stack([_clean(ds[f"cmip{g}sen"][:]) for g in config.GENERATIONS])
        fpn = np.stack([_clean(ds[f"cmip{g}fpn"][:]) for g in config.GENERATIONS])
        attrs = {name: str(ds.getncattr(name)) for name in ds.ncattrs()}
    return lat, lon, sensitivity, fpn, attrs


def load_land_mask(path: Path | None = None):
    """Load the binary land mask as a boolean array plus its attributes.

    The mask ships with the repository in ``masks/``. A copy placed in
    ``data/derived/`` is used if it is present, so an unpacked author archive
    still works without changes.
    """
    from netCDF4 import Dataset

    if path is None:
        path = config.MASK_FILE
        if not path.exists():
            path = config.DERIVED / "common_binary_land_mask.nc"
    if not path.exists():
        raise _missing("Land mask", path.name, path)
    with Dataset(path) as ds:
        mask = _clean(ds["mask_array"][:]) == 1
        attrs = {name: str(ds.getncattr(name)) for name in ds.ncattrs()}
    return mask, attrs


def common_support(mask: np.ndarray, sensitivity: np.ndarray, fpn: np.ndarray) -> np.ndarray:
    """Cells valid in the mask and finite for all three generations and both metrics."""
    return mask & np.isfinite(sensitivity).all(axis=0) & np.isfinite(fpn).all(axis=0)


def load_cmip6_level_maps(level: float = 2.0):
    """Load the equal-model CMIP6 relative/absolute maps archived for one level."""
    path = config.DERIVED / f"cmip6_corrected_maps_level_{level:.1f}.npz"
    if not path.exists():
        raise _missing("Archived field", path.name, path)
    with np.load(path) as data:
        return {key: data[key] for key in data.files}


# ---------------------------------------------------------------------------
# Coastline geometry
# ---------------------------------------------------------------------------

def _read_geojson(name: str) -> list[dict]:
    """Read a Natural Earth layer, downloading it once into ``data/geo``.

    The coastline layers are public-domain reference geometry and are not
    redistributed with this repository. The first call fetches the file from
    the Natural Earth vector mirror and caches it locally.
    """
    path = config.GEO / f"{name}.geojson"
    if not path.exists():
        import urllib.error
        import urllib.request

        url = config.NATURAL_EARTH + f"{name}.geojson"
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(url, timeout=45) as response:
                path.write_bytes(response.read())
        except (urllib.error.URLError, OSError) as exc:
            raise FileNotFoundError(
                f"Could not download {url} ({exc}). Download {name}.geojson "
                f"manually from the Natural Earth 1:110m vector set and place it at {path}."
            ) from exc
    return json.loads(path.read_text(encoding="utf-8"))["features"]


def load_coastlines() -> list[dict]:
    """Natural Earth 1:110m coastline features.

    The outlines are decoration, not evidence. If the layer is unavailable and
    cannot be downloaded, the maps are drawn without coastlines and a warning is
    printed, so the field content is still reproducible offline.
    """
    try:
        return _read_geojson("ne_110m_coastline")
    except FileNotFoundError as exc:
        print(f"Warning: coastlines unavailable, maps will be drawn without outlines. {exc}")
        return []


def load_greenland_rings() -> list[list[list[float]]]:
    """Exterior rings of the Greenland polygon set, used for the mask audit."""
    features = _read_geojson("ne_110m_admin_0_countries")
    geometry = next(f["geometry"] for f in features if f["properties"].get("ADMIN") == "Greenland")
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    return [polygon[0] for polygon in polygons]
