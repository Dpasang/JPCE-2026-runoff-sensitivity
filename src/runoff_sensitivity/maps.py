"""Map helpers for the global panels.

Coastlines come from the Natural Earth 1:110m vector layers shipped in
``data/geo``. The map base is drawn directly in matplotlib so that the panels
do not depend on a cartopy installation.
"""
from __future__ import annotations

import numpy as np

from . import config, io


def draw_coastlines(ax, extent=None, color="0.35", linewidth=0.25):
    """Draw clipped coastlines and set the panel extent with no axis ticks."""
    xmin, xmax, ymin, ymax = extent or config.MAP_EXTENT
    for feature in io.load_coastlines():
        geometry = feature["geometry"]
        lines = [geometry["coordinates"]] if geometry["type"] == "LineString" else geometry["coordinates"]
        for line in lines:
            coords = np.asarray(line, dtype=float)
            inside = (
                (coords[:, 0] >= xmin)
                & (coords[:, 0] <= xmax)
                & (coords[:, 1] >= ymin)
                & (coords[:, 1] <= ymax)
            )
            coords = np.where(inside[:, None], coords, np.nan)
            ax.plot(coords[:, 0], coords[:, 1], color=color, linewidth=linewidth, zorder=3)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor("white")


def ring_interior(lon: np.ndarray, lat: np.ndarray, ring: list[list[float]]) -> np.ndarray:
    """Point-in-polygon test for one ring on a lon/lat grid (ray casting)."""
    xx, yy = np.meshgrid(lon, lat)
    inside = np.zeros(xx.shape, dtype=bool)
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if y1 == y2:
            continue
        crosses = (y1 > yy) != (y2 > yy)
        x_at = (x2 - x1) * (yy - y1) / (y2 - y1) + x1
        inside ^= crosses & (xx < x_at)
    return inside


def greenland_grid_mask(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """Grid cells whose centres fall inside the Natural Earth Greenland polygons."""
    mask = np.zeros((lat.size, lon.size), dtype=bool)
    for ring in io.load_greenland_rings():
        mask |= ring_interior(lon, lat, ring)
    return mask
