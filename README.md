# EUMETSAT Storm GIFs

![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Satpy](https://img.shields.io/badge/Satpy-0.60-blue)
![Cartopy](https://img.shields.io/badge/Cartopy-green)
![EUMETSAT API](https://img.shields.io/badge/EUMETSAT-API-orange)

Satellite animations of storms over Ireland from EUMETSAT MSG SEVIRI data,
produced for the UCD AIMSIR exhibition at Science North. Part of a broader
science communication effort alongside PhD research in AI for weather and
climate prediction.

---

## Tech Stack

| Category | Tools |
|----------|-------|
| **Satellite processing** | Satpy, Pyresample, Pyspectral |
| **Visualisation** | Matplotlib, Cartopy |
| **Animation** | ImageIO (FFmpeg backend) |
| **Data access** | EUMETSAT Data Access Client (eumdac) |

---

## Quick start

```bash
# 1. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your EUMETSAT API credentials
cp credentials.example.yaml credentials.yaml
# edit credentials.yaml with your keys (register at https://api.eumetsat.int/)

# 4. Run the full pipeline for all storms
python run_all.py --all
```

Output GIFs and MP4s land in `outputs/{storm}/` — 9 of each per storm
(3 products x 3 crops).

## Running individual storms or steps

```bash
python run_all.py ophelia       # one storm end-to-end
```

Or run steps separately (each takes a storm key or `--all`):

```bash
python scripts/download.py ophelia
python scripts/unzip.py ophelia
python scripts/render.py ophelia
python scripts/make_gifs.py ophelia
```

## Configuration

Edit `config.yaml` to change storms, time windows, products, or crop extents.

| Key | What |
|-----|------|
| `storms` | Name, label, UTC time window per storm |
| `products` | Satpy composites/channels to render (`airmass`, `IR_108`, `natural_color`) |
| `crops` | Named geographic extents with figure size and DPI |

## Utilities

```bash
python scripts/inspect_nat.py              # auto-finds first .nat under unzipped/
python scripts/inspect_nat.py path/to.nat  # specific file
```

Lists available channels and composites for a SEVIRI `.nat` file.

## Disk space / cleanup

Satellite data is large. When using `run_all.py`, intermediate files
(`downloads/`, `unzipped/`, `renders/`) are automatically deleted after
each storm finishes, so only one storm's worth of temp data exists at a time.

If running steps manually, you can free space afterwards:

```bash
rm -rf downloads/ unzipped/ renders/
```

These are regenerated if the pipeline runs again.
Do **not** delete `outputs/` (final GIFs + MP4s).

## Directory layout

```
run_all.py                       # run full pipeline (entry point)
config.yaml                      # storms, products, crops
credentials.yaml                 # API keys (gitignored)
credentials.example.yaml         # template for credentials
scripts/
  storms.py                      # loads config (used by all scripts)
  download.py                    # step 1: download .zip from EUMETSAT
  unzip.py                       # step 2: extract .nat files
  render.py                      # step 3: render labelled PNGs (3 products x 3 crops)
  make_gifs.py                   # step 4: assemble GIFs + MP4s
  inspect_nat.py                 # utility: list available channels/composites
downloads/{storm}/               # downloaded .zip files (gitignored)
unzipped/{storm}/                # extracted .nat files (gitignored)
renders/{storm}/                 # intermediate PNGs (gitignored)
outputs/{storm}/                 # final GIFs + MP4s
```
