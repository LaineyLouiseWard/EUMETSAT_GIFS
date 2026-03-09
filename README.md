# EUMETSAT Storm GIFs

Satellite animations of storms over Ireland from EUMETSAT MSG SEVIRI data,
for the UCD Aimsir exhibition in Science North.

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
