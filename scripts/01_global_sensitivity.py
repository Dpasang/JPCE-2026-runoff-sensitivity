"""Reproduce the preferred equal-model CMIP6 sensitivity and its interval.

Outputs
-------
outputs/tables/global_sensitivity.json
outputs/tables/level_summary.csv
"""
from __future__ import annotations

import json

from runoff_sensitivity import config, io, stats


def main() -> None:
    fits = io.read_table("cmip6_corrected_linearity.csv")
    members = io.read_table("cmip6_corrected_global_members.csv")

    headline = stats.equal_model_slope(fits)
    levels = stats.level_summary(members)
    headline["level_summary"] = levels

    config.TABLES_OUT.mkdir(parents=True, exist_ok=True)
    (config.TABLES_OUT / "global_sensitivity.json").write_text(
        json.dumps(headline, indent=2), encoding="utf-8"
    )
    io.write_table("level_summary.csv", levels)

    print(f"models: {headline['n_models']}, model-scenario fits: {headline['n_fits']}")
    print(
        "median model slope: "
        f"{headline['median_model_slope']:.2f} %/degC "
        f"(95% model bootstrap {headline['bootstrap_low']:.2f}-{headline['bootstrap_high']:.2f})"
    )
    print("distinct models per nominal level:")
    for row in levels:
        print(
            f"  {row['level_degC']:.1f} degC: {row['n_models']:>2} models, "
            f"{row['n_records']:>3} records, median {row['median_sensitivity_pct_C']:.2f} %/degC"
        )


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as exc:
        raise SystemExit(f"\n{exc}\n") from None
