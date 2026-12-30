"""Render 3 products × 3 crops for a storm.  Usage: python scripts/render.py <storm|--all>"""

import sys
import re
from datetime import datetime

from satpy import Scene
from pyresample import create_area_def
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import warnings

from storms import STORMS, PRODUCTS, CROPS, ROOT

warnings.filterwarnings("ignore", message="invalid value encountered in sin")
warnings.filterwarnings("ignore", message="invalid value encountered in cos")
warnings.filterwarnings("ignore", message="invalid value encountered in cast")
warnings.filterwarnings("ignore", message="No 'platform_name'")
warnings.filterwarnings("ignore", message="No sensor name specified")
warnings.filterwarnings("ignore", message="SEVIRI quality flag")


def render_storm(key, cfg):
    src_root = ROOT / "unzipped" / key
    nat_files = sorted(src_root.glob("**/*.nat"))

    base_out = ROOT / "renders" / key
    tmp_dir = base_out / "_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for product in PRODUCTS:
        for crop in CROPS:
            (base_out / product / crop).mkdir(parents=True, exist_ok=True)

    print(f"[{key}] Found {len(nat_files)} .nat files")
    print(f"[{key}] Rendering {len(PRODUCTS)} products × {len(CROPS)} crops = {len(PRODUCTS)*len(CROPS)} variants per timestep")

    storm_label = cfg["label"]

    for i, nat in enumerate(nat_files, start=1):
        m = re.search(r"(\d{14})\.", nat.name)
        if not m:
            print(f"  Skipping {nat.name}: no timestamp found")
            continue

        stamp = m.group(1)
        dt = datetime.strptime(stamp, "%Y%m%d%H%M%S")
        label = f"{storm_label} | {dt:%d %b %Y %H} UTC"

        scn = Scene(filenames=[str(nat)], reader="seviri_l1b_native")
        scn.load(PRODUCTS)

        for crop_key, crop_cfg in CROPS.items():
            lon_min, lat_min, lon_max, lat_max = crop_cfg["extent"]

            area_def = create_area_def(
                area_id=crop_key,
                projection={"proj": "longlat", "datum": "WGS84"},
                area_extent=(lon_min, lat_min, lon_max, lat_max),
                resolution=0.02,
                units="degrees",
            )

            regional = scn.resample(area_def)

            for product in PRODUCTS:
                outdir = base_out / product / crop_key
                tmp_png = tmp_dir / f"{product}_{crop_key}_{stamp}.png"
                out_png = outdir / f"{product}_{crop_key}_{stamp}.png"

                if out_png.exists():
                    continue

                regional.save_dataset(product, filename=str(tmp_png))

                img = mpimg.imread(tmp_png)

                fig = plt.figure(figsize=crop_cfg["figsize"], dpi=crop_cfg["dpi"])
                ax = plt.axes(projection=ccrs.PlateCarree())
                ax.set_facecolor("black")

                imshow_kwargs = dict(
                    origin="upper",
                    extent=[lon_min, lon_max, lat_min, lat_max],
                    transform=ccrs.PlateCarree(),
                )
                if img.ndim == 2:
                    imshow_kwargs["cmap"] = "gray"

                ax.imshow(img, **imshow_kwargs)

                ax.coastlines(color="white", linewidth=1.0, resolution="50m")
                ax.add_feature(cfeature.BORDERS, edgecolor="white", linewidth=0.4)
                ax.set_extent([lon_min, lon_max, lat_min, lat_max], crs=ccrs.PlateCarree())
                ax.set_axis_off()

                ax.text(
                    0.015, 0.03, label,
                    transform=ax.transAxes,
                    ha="left", va="bottom",
                    color="white", fontsize=11,
                    bbox=dict(facecolor="black", alpha=0.45, edgecolor="none", pad=4),
                )

                plt.savefig(out_png, bbox_inches="tight", pad_inches=0, facecolor="black")
                plt.close(fig)

        print(f"  [{i}/{len(nat_files)}] {stamp}")

    print(f"[{key}] Done")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python scripts/render.py <{'|'.join(STORMS)}|--all>")
        sys.exit(1)

    keys = list(STORMS) if sys.argv[1] == "--all" else [sys.argv[1]]
    for key in keys:
        if key not in STORMS:
            print(f"Unknown storm: {key}. Choose from: {', '.join(STORMS)}")
            sys.exit(1)
        render_storm(key, STORMS[key])
