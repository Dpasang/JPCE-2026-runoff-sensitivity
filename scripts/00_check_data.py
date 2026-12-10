"""Verify that the input data archive has been unpacked correctly.

Run this first. It compares every expected file against ``data/manifest.json``
and prints where to obtain anything that is missing or damaged. The binary land
mask ships with the repository, so a fresh clone should already verify 1/1 of
the shipped files; the other seven inputs have to be obtained separately.
"""
from __future__ import annotations

import hashlib
import json
import sys

from runoff_sensitivity import config


def sha256(path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def check(entries):
    """Return (ok, missing, damaged) for one group of manifest entries."""
    missing, damaged, ok = [], [], 0
    for entry in entries:
        path = config.ROOT / entry["path"]
        if not path.exists():
            missing.append(entry)
            continue
        if path.stat().st_size != entry["bytes"] or sha256(path) != entry["sha256"]:
            damaged.append(entry)
            continue
        ok += 1
    return ok, missing, damaged


def main() -> int:
    manifest = json.loads((config.DATA / "manifest.json").read_text(encoding="utf-8"))
    shipped = [entry for entry in manifest["files"] if entry.get("shipped")]
    external = [entry for entry in manifest["files"] if not entry.get("shipped")]

    ok_ship, miss_ship, bad_ship = check(shipped)
    ok_ext, miss_ext, bad_ext = check(external)

    print(f"repository root: {config.ROOT}")
    print(f"shipped with the code:  {ok_ship}/{len(shipped)} verified")
    for entry in shipped:
        print(f"  {entry['path']}")
    print(f"inputs to supply:       {ok_ext}/{len(external)} verified\n")

    if miss_ext or bad_ext:
        print("The repository ships code and the land mask only; the model output is not")
        print("redistributed here. Sources:")
        for label, url in manifest["sources"].items():
            print(f"  {label:<16} {url}")
        print()
    for entry in miss_ext:
        print(f"MISSING  {entry['path']}  ({entry['bytes']:,} bytes)")
    for entry in bad_ext:
        print(f"MISMATCH {entry['path']}  expected sha256 {entry['sha256']}")
    for entry in miss_ship:
        print(f"MISSING  {entry['path']}  (should ship with the repository; re-clone it)")
    for entry in bad_ship:
        print(f"MISMATCH {entry['path']}  expected sha256 {entry['sha256']}")

    if miss_ext or bad_ext:
        print("\nPlace the files so that the paths above match exactly, then rerun this script.")
        print("See data/README.md for the expected tree.")
        return 1
    if miss_ship or bad_ship:
        return 1

    print("All input files match the manifest. You can run scripts/01 to scripts/04.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
