"""Run the full pipeline for one or all storms.  Usage: python run_all.py <storm|--all>"""

import subprocess
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent

with open(ROOT / "config.yaml") as f:
    STORMS = yaml.safe_load(f)["storms"]

STEPS = [
    "scripts/download.py",
    "scripts/unzip.py",
    "scripts/render.py",
    "scripts/make_gifs.py",
]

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

        for script in STEPS:
            result = subprocess.run([sys.executable, script, key], cwd=str(ROOT))
            if result.returncode != 0:
                print(f"Error: {script} failed for {key} (exit code {result.returncode})")
                sys.exit(result.returncode)
