"""Unzip downloaded products for a storm.  Usage: python scripts/unzip.py <storm|--all>"""

import sys
import zipfile
from storms import STORMS, ROOT


def unzip_storm(key):
    src = ROOT / "downloads" / key
    dst = ROOT / "unzipped" / key
    dst.mkdir(parents=True, exist_ok=True)

    zips = sorted(src.glob("*.zip"))
    print(f"[{key}] Found {len(zips)} zip files")

    for i, zf in enumerate(zips, start=1):
        outdir = dst / zf.stem
        if outdir.exists():
            print(f"  [{i}/{len(zips)}] Skipping existing {zf.name}")
            continue
        outdir.mkdir(parents=True, exist_ok=True)
        print(f"  [{i}/{len(zips)}] Extracting {zf.name}")
        with zipfile.ZipFile(zf, "r") as z:
            z.extractall(outdir)

    print(f"[{key}] Done")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python scripts/unzip.py <{'|'.join(STORMS)}|--all>")
        sys.exit(1)

    keys = list(STORMS) if sys.argv[1] == "--all" else [sys.argv[1]]
    for key in keys:
        if key not in STORMS:
            print(f"Unknown storm: {key}. Choose from: {', '.join(STORMS)}")
            sys.exit(1)
        unzip_storm(key)
