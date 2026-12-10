"""Verify that the input data archive has been unpacked correctly.

Run this first. It compares every expected file against ``data/manifest.json``
and prints where to obtain anything that is missing or damaged.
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


def main() -> int:
    manifest = json.loads((config.DATA / "manifest.json").read_text(encoding="utf-8"))
    missing, damaged, ok = [], [], 0

    for entry in manifest["files"]:
        path = config.ROOT / entry["path"]
        if not path.exists():
            missing.append(entry)
            continue
        if path.stat().st_size != entry["bytes"] or sha256(path) != entry["sha256"]:
            damaged.append(entry)
            continue
        ok += 1

    print(f"data directory: {config.DATA}")
    print(f"verified: {ok}/{len(manifest['files'])} files\n")

    if missing or damaged:
        print("The repository ships code only; the model output is not redistributed here.")
        for label, url in manifest["sources"].items():
            if url.startswith("http"):
                print(f"  {label:<14} {url}")
        print(f"  {'derived':<14} {manifest['sources']['derived_inputs']}\n")
    for entry in missing:
        print(f"MISSING  {entry['path']}  ({entry['bytes']:,} bytes)")
    for entry in damaged:
        print(f"MISMATCH {entry['path']}  expected sha256 {entry['sha256']}")
    if missing or damaged:
        print("\nUnpack the archive so that the paths above match exactly, then rerun this script.")
        print("See data/README.md for the expected tree.")
        return 1

    print("All input files match the manifest. You can run scripts/01 to scripts/04.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
