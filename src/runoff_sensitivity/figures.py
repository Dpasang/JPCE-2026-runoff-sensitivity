"""Figure builders.

Each function returns a matplotlib figure and writes PDF, SVG and PNG copies to
``outputs/figures``. Panel designs follow the published figure set; the plotted
values always come from the retained products in ``data``.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

from . import config, io, maps, stats

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial"],
        "font.size": 8,
        "axes.titlesize": 9,
        "axes.labelsize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def save(fig, name: str) -> None:
    """Write the three release formats and close the figure."""
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    for suffix in ("pdf", "svg", "png"):
        fig.savefig(config.FIGURES / f"{name}.{suffix}", dpi=350 if suffix == "png" else None)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Fig. 1 - global response at each nominal warming level
# ---------------------------------------------------------------------------

def fig1_median_curves(members: list[dict]):
    """Scenario medians, interquartile band and multi-model median by level.

    This is the median-summary rendering of the same complete-window sample
    used for the preferred estimate. Values are cumulative percentage change
    in global runoff aggregated as a ratio of sums, not an average of
    grid-cell percentages. The origin anchor is added because a zero warming
    anomaly implies a zero relative change by construction.
    """
    levels = sorted({float(row["nominal_level"]) for row in members})
    by_level = {level: [r for r in members if float(r["nominal_level"]) == level] for level in levels}

    fig, ax = plt.subplots(figsize=(7.1, 4.4))
    low, high, median = [], [], []
    for level in levels:
        values = np.array([float(r["global_change_pct"]) for r in by_level[level]])
        low.append(np.quantile(values, 0.25))
        high.append(np.quantile(values, 0.75))
        median.append(np.median(values))
    x = np.array([0.0] + levels)
    low = np.array([0.0] + low)
    high = np.array([0.0] + high)
    median = np.array([0.0] + median)

    ax.fill_between(x, low, high, color="0.72", alpha=0.75, linewidth=0, label="interquartile", zorder=1)

    for scenario, color in config.SCENARIO_COLORS.items():
        xs, ys = [0.0], [0.0]
        for level in levels:
            subset = [float(r["global_change_pct"]) for r in by_level[level] if r["scenario"] == scenario]
            if subset:
                xs.append(level)
                ys.append(np.median(subset))
        ax.plot(
            xs,
            ys,
            marker=config.SCENARIO_MARKERS[scenario],
            markersize=5,
            linewidth=1.5,
            color=color,
            markeredgecolor="0.25",
            markeredgewidth=0.4,
            label=config.SCENARIO_LABELS[scenario],
            zorder=3,
        )

    ax.plot(x, median, "o", color="#D62728", markersize=6.5, label="multi-model median", zorder=5)
    ax.axhline(0, color="0.55", linewidth=0.6, zorder=0)
    ax.set_xlabel("GMT warming above 1971–2000 average (°C)")
    ax.set_ylabel("Relative change in global runoff (%)")
    ax.set_xlim(-0.1, 4.2)
    ax.set_ylim(0, None)
    ax.legend(loc="upper left", frameon=False, ncol=2, columnspacing=1.6, handletextpad=0.6)
    return fig


# ---------------------------------------------------------------------------
# Fig. 3 - generation-level sensitivity and FPN fields
# ---------------------------------------------------------------------------

def fig3_fields(lat, lon, sensitivity, fpn, support):
    fig, axes = plt.subplots(3, 2, figsize=(7.1, 7.1))
    order = [2, 1, 0]  # CMIP6 on top
    images = []
    for row, index in enumerate(order):
        for col in range(2):
            ax = axes[row, col]
            maps.draw_coastlines(ax)
            values = sensitivity[index] if col == 0 else fpn[index]
            limit = config.SENS_DISPLAY_LIMIT if col == 0 else config.FPN_DISPLAY_LIMIT
            image = ax.pcolormesh(
                lon,
                lat,
                np.where(support, values, np.nan),
                vmin=-limit,
                vmax=limit,
                cmap="RdBu",
                shading="auto",
                rasterized=True,
            )
            generation = config.GENERATIONS[index]
            metric = "sensitivity" if col == 0 else "FPN"
            ax.set_title(f"{chr(97 + row * 2 + col)}  CMIP{generation} {metric}", loc="left")
            if row == 2:
                images.append(image)
    for col in range(2):
        cax = fig.add_axes([0.06 + col * 0.5, 0.05, 0.38, 0.014])
        label = "Sensitivity (% °C⁻¹)" if col == 0 else "FPN (%)"
        fig.colorbar(images[col], cax=cax, orientation="horizontal", extend="both", label=label)
    fig.subplots_adjust(left=0.03, right=0.98, top=0.97, bottom=0.12, hspace=0.12, wspace=0.06)
    return fig


def fig3_display_limits(sensitivity, support) -> list[dict]:
    """Fractions of common-valid cells outside the ±15 % °C⁻¹ display limits."""
    rows = []
    total = int(support.sum())
    for index, generation in enumerate(config.GENERATIONS):
        values = sensitivity[index]
        rows.append(
            {
                "generation": generation,
                "common_valid_cells": total,
                "below_minus15_pct": float(100 * ((values < -15) & support).sum() / total),
                "above_plus15_pct": float(100 * ((values > 15) & support).sum() / total),
                "outside_limits_pct": float(100 * ((np.abs(values) > 15) & support).sum() / total),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Fig. 4 - unweighted cell frequency and zonal mean
# ---------------------------------------------------------------------------

BIN_EDGES = np.array([-np.inf, -15, -10, -5, 0, 5, 10, 15, np.inf])
BIN_LABELS = ["<−15", "−15 to −10", "−10 to −5", "−5 to 0", "0 to 5", "5 to 10", "10 to 15", "≥15"]
BIN_DISPLAY = ["<−15", "−15\nto −10", "−10\nto −5", "−5\nto 0", "0\nto 5", "5\nto 10", "10\nto 15", "≥15"]


def fig4_frequency_zonal(lat, sensitivity, support):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 4.0))
    rows = []
    for index, generation in enumerate(config.GENERATIONS):
        values = sensitivity[index][support]
        counts, percent = stats.cell_frequency(values, BIN_EDGES)
        axes[0].bar(
            np.arange(len(BIN_LABELS)) + (index - 1) * 0.24,
            percent,
            width=0.24,
            color=config.GEN_COLORS[generation],
            edgecolor="white",
            linewidth=0.3,
            label=f"CMIP{generation}",
        )
        for label, count, share in zip(BIN_LABELS, counts, percent):
            rows.append(
                {
                    "generation": generation,
                    "bin_pct_C": label,
                    "cells": int(count),
                    "percentage_valid_cells": float(share),
                }
            )
        profile = np.where(support, sensitivity[index], np.nan)
        axes[1].plot(
            np.array([np.nanmean(row) if np.isfinite(row).any() else np.nan for row in profile]),
            lat,
            color=config.GEN_COLORS[generation],
            linewidth=1.2,
            label=f"CMIP{generation}",
        )
    axes[0].set_xticks(range(len(BIN_LABELS)), BIN_DISPLAY)
    axes[0].set(xlabel="Runoff sensitivity (% °C⁻¹)", ylabel="Percentage of valid land grid cells")
    axes[0].set_title("a  Unweighted grid-cell frequency", loc="left")
    axes[1].set(xlabel="Zonal mean sensitivity (% °C⁻¹)", ylabel="Latitude (°)", ylim=(-60, 85))
    axes[1].axvline(0, color="0.6", linewidth=0.6)
    axes[1].set_title("b  Zonal mean", loc="left")
    fig.legend(
        handles=[Patch(facecolor=config.GEN_COLORS[g], label=f"CMIP{g}") for g in config.GENERATIONS],
        loc="upper center",
        ncol=3,
        frameon=False,
    )
    fig.subplots_adjust(top=0.85, bottom=0.14, left=0.09, right=0.97, wspace=0.3)
    return fig, rows


# ---------------------------------------------------------------------------
# Fig. 5 and Fig. S5 - candidate median-overlap regions
# ---------------------------------------------------------------------------

OVERLAP_COLORS = ["#D98C64", "#B33B22", "#62B8C8", "#2857A0"]
OVERLAP_LABELS = ["Dry-5", "Dry-10", "Wet-5", "Wet-10"]


def overlap_field(sensitivity, support):
    """Four-class field: Dry-5, Dry-10, Wet-5 and Wet-10 (10 % nested inside 5 %).

    Cells inside the support but below every threshold stay NaN, so the map
    shows only the classified overlap regions. Class values map to the colour
    list as 1 Dry-5, 2 Dry-10, 3 Wet-5, 4 Wet-10.
    """
    field = np.full(support.shape, np.nan)
    dry5 = stats.overlap_category(sensitivity, support, 5.0) == 1
    dry10 = stats.overlap_category(sensitivity, support, 10.0) == 1
    wet5 = stats.overlap_category(sensitivity, support, 5.0) == 2
    wet10 = stats.overlap_category(sensitivity, support, 10.0) == 2
    field[dry5] = 1
    field[wet5] = 3
    field[dry10] = 2
    field[wet10] = 4
    return field


def _overlap_cmap():
    return ListedColormap(OVERLAP_COLORS), BoundaryNorm([0.5, 1.5, 2.5, 3.5, 4.5], 4)


def fig5_overlap(lat, lon, sensitivity, support):
    field = overlap_field(sensitivity, support)
    cmap, norm = _overlap_cmap()
    fig, ax = plt.subplots(figsize=(7.1, 3.8))
    maps.draw_coastlines(ax)
    ax.pcolormesh(lon, lat, field, cmap=cmap, norm=norm, shading="auto", rasterized=True)
    fig.legend(
        handles=[Patch(facecolor=c, label=l) for c, l in zip(OVERLAP_COLORS, OVERLAP_LABELS)],
        loc="lower center",
        ncol=4,
        frameon=False,
    )
    fig.subplots_adjust(bottom=0.1, top=0.98, left=0.02, right=0.98)
    return fig


def figs5_regions(lat, lon, sensitivity, support):
    field = overlap_field(sensitivity, support)
    cmap, norm = _overlap_cmap()
    fig, axes = plt.subplots(3, 2, figsize=(7.1, 7.5))
    flat = axes.ravel()
    for ax, (name, extent) in zip(flat, config.REGIONS):
        maps.draw_coastlines(ax, extent)
        ax.set_aspect("auto")
        ax.pcolormesh(lon, lat, field, cmap=cmap, norm=norm, shading="auto", rasterized=True)
        ax.set_title(name, loc="left")
    flat[-1].set_axis_off()
    fig.legend(
        handles=[Patch(facecolor=c, label=l) for c, l in zip(OVERLAP_COLORS, OVERLAP_LABELS)],
        loc="lower center",
        ncol=4,
        frameon=False,
    )
    fig.subplots_adjust(bottom=0.1, top=0.97, left=0.03, right=0.98, hspace=0.2, wspace=0.1)
    return fig


# ---------------------------------------------------------------------------
# Supplementary figures
# ---------------------------------------------------------------------------

def figs1_level_sensitivity(summary: list[dict]):
    levels = np.array([row["level_degC"] for row in summary])
    median = np.array([row["median_sensitivity_pct_C"] for row in summary])
    low = np.array([row["q25_sensitivity_pct_C"] for row in summary])
    high = np.array([row["q75_sensitivity_pct_C"] for row in summary])
    fig, ax = plt.subplots(figsize=(7.1, 3.7))
    ax.errorbar(levels, median, yerr=[median - low, high - median], fmt="o-", color="#0072B2", capsize=3, lw=1.2)
    for level, row in zip(levels, summary):
        ax.text(level, 0.35, row["n_models"], ha="center", fontsize=7)
    ax.text(0.98, 0.96, "Numbers below points: distinct models", transform=ax.transAxes, ha="right", va="top", fontsize=7)
    ax.set(xlabel="Nominal GMT rise (°C)", ylabel="Global runoff sensitivity (% °C⁻¹)", ylim=(0, 5))
    return fig


def figs2_relative_absolute(fields: dict):
    fig, axes = plt.subplots(2, 1, figsize=(7.1, 6.4))
    for ax, key, limit, unit, title in (
        (axes[0], "relative", 15.0, "% °C⁻¹", "a  Relative sensitivity"),
        (axes[1], "absolute", 50.0, "mm yr⁻¹ °C⁻¹", "b  Absolute sensitivity"),
    ):
        maps.draw_coastlines(ax)
        image = ax.pcolormesh(
            fields["lon"],
            fields["lat"],
            fields[key],
            vmin=-limit,
            vmax=limit,
            cmap="BrBG",
            shading="auto",
            rasterized=True,
        )
        ax.set_title(title, loc="left")
        fig.colorbar(image, ax=ax, orientation="horizontal", extend="both", label=unit, fraction=0.05, pad=0.02)
    fig.subplots_adjust(top=0.97, bottom=0.04, left=0.03, right=0.97, hspace=0.12)
    return fig


def figs3_threshold_sweep(sweep: list[dict]):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.7))
    for ax, direction in zip(axes, (-1, 1)):
        for cutoff, style, color, label in (
            (0.0, "-", "#0072B2", "Median overlap"),
            (0.75, "--", "#D55E00", "With signed FPN filter"),
        ):
            rows = [
                r
                for r in sweep
                if int(r["direction"]) == direction and float(r["min_signed_FPN"]) == cutoff
            ]
            rows.sort(key=lambda r: float(r["magnitude"]))
            ax.plot(
                [float(r["magnitude"]) for r in rows],
                [float(r["area_fraction_pct"]) for r in rows],
                linestyle=style,
                color=color,
                linewidth=1.4,
                label=label,
            )
        ax.set(xlabel="Magnitude threshold (% °C⁻¹)", ylabel="Weighted land fraction (%)", xlim=(0, 20))
        ax.set_title("a  Drying" if direction < 0 else "b  Wetting", loc="left")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False)
    fig.subplots_adjust(top=0.82, bottom=0.16, left=0.09, right=0.97, wspace=0.3)
    return fig


def figs4_linearity(fits: list[dict]):
    r2 = io.column(fits, "R_squared")
    fig, ax = plt.subplots(figsize=(7.1, 3.6))
    ax.hist(r2, bins=np.linspace(0, 1, 21), color="#0072B2", edgecolor="white")
    ax.set(xlabel="R² of model–scenario linear fit", ylabel="Number of fits", xlim=(0, 1))
    return fig
