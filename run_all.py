"""Run the full pipeline for one or all storms.  Usage: python run_all.py <storm|--all>

Processes one zip at a time to minimise disk usage:
  download all zips → for each zip: extract → render → delete .nat → next zip → make GIFs
"""

import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent

with open(ROOT / "config.yaml") as f:
    STORMS = yaml.safe_load(f)["storms"]


def run(script, key):
    result = subprocess.run([sys.executable, script, key], cwd=str(ROOT))
    if result.returncode != 0:
        print(f"Error: {script} failed for {key} (exit code {result.returncode})")
        sys.exit(result.returncode)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python run_all.py <{'|'.join(STORMS)}|--all>")
        sys.exit(1)

    keys = list(STORMS) if sys.argv[1] == "--all" else [sys.argv[1]]
    for key in keys:
        if key not in STORMS:
            print(f"Unknown storm: {key}. Choose from: {', '.join(STORMS)}")
            sys.exit(1)

    for key in keys:
        label = STORMS[key]["label"]
        print(f"\n{'='*60}")
        print(f"  {label}  ({key})")
        print(f"{'='*60}\n")

        # Step 1: download all zips (small-ish, ~2-4 GB compressed)
        run("scripts/download.py", key)

        # Step 2+3: extract and render one zip at a time to save disk
        unzip_dir = ROOT / "unzipped" / key
        zips = sorted((ROOT / "downloads" / key).glob("*.zip"))
        print(f"[{key}] Processing {len(zips)} zips one at a time")

        for i, zf in enumerate(zips, start=1):
            outdir = unzip_dir / zf.stem
            # Extract single zip
            outdir.mkdir(parents=True, exist_ok=True)
            print(f"  [{i}/{len(zips)}] Extracting {zf.name}")
            with zipfile.ZipFile(zf, "r") as z:
                z.extractall(outdir)

            # Render (processes whatever .nat files exist, skips done frames)
            run("scripts/render.py", key)

            # Delete extracted .nat files to free disk
            shutil.rmtree(outdir)

        # Clean up empty unzipped dir
        shutil.rmtree(unzip_dir, ignore_errors=True)

        # Step 4: assemble GIFs + MP4s from rendered PNGs
        run("scripts/make_gifs.py", key)

        # Clean up renders and downloads
        for folder in ["renders", "downloads"]:
            p = ROOT / folder / key
            if p.exists():
                shutil.rmtree(p)
                print(f"Cleaned up {folder}/{key}/")
