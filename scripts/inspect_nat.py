"""List available channels and composites from a .nat file.

Usage: python scripts/inspect_nat.py <path_to_nat_file>
       python scripts/inspect_nat.py   (uses first .nat found under unzipped/)
"""

import sys
from pathlib import Path
from satpy import Scene
from storms import ROOT

if len(sys.argv) > 1:
    fname = sys.argv[1]
else:
    nats = sorted((ROOT / "unzipped").glob("**/*.nat"))
    if not nats:
        print("No .nat files found under unzipped/. Pass a path as argument.")
        sys.exit(1)
    fname = str(nats[0])
    print(f"Using: {fname}\n")

scn = Scene(filenames=[fname], reader="seviri_l1b_native")

print("Available datasets:")
print(sorted(list(scn.available_dataset_names()))[:50])

print("\nAvailable composites:")
print(sorted(list(scn.available_composite_names()))[:50])
