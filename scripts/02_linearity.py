"""Summarise the linearity diagnostics of the retained model-scenario fits.

Outputs
-------
outputs/tables/linearity_summary.json
outputs/tables/linearity_fits.csv
"""
from __future__ import annotations

import json

from runoff_sensitivity import config, io, stats


def main() -> None:
    fits = io.read_table("cmip6_corrected_linearity.csv")
    summary = stats.r2_summary(fits)

    config.TABLES_OUT.mkdir(parents=True, exist_ok=True)
    (config.TABLES_OUT / "linearity_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    io.write_table("linearity_fits.csv", fits)

    print(f"retained fits: {summary['n_fits']}")
    print(
        "R^2 median {median:.3f}, interquartile range {q25:.3f}-{q75:.3f}, "
        "range {min:.3f}-{max:.3f}".format(**summary)
    )
    print("These are descriptive fits to dependent warming states, not independent replicates.")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as exc:
        raise SystemExit(f"\n{exc}\n") from None
