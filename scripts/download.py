"""Download HRSEVIRI products for a storm.  Usage: python scripts/download.py <storm|--all>"""

import sys
import eumdac
from storms import STORMS, COLLECTION_ID, CONSUMER_KEY, CONSUMER_SECRET, ROOT


def download_storm(key, cfg):
    outdir = ROOT / "downloads" / key
    outdir.mkdir(parents=True, exist_ok=True)

    token = eumdac.AccessToken((CONSUMER_KEY, CONSUMER_SECRET))
    datastore = eumdac.DataStore(token)
    collection = datastore.get_collection(COLLECTION_ID)

    products = list(collection.search(dtstart=cfg["dtstart"], dtend=cfg["dtend"]))
    print(f"[{key}] Found {len(products)} products ({cfg['dtstart']:%Y-%m-%d %H:%M} → {cfg['dtend']:%Y-%m-%d %H:%M})")

    for i, product in enumerate(products, start=1):
        outfile = outdir / f"{product}.zip"
        if outfile.exists():
            print(f"  [{i}/{len(products)}] Skipping existing: {outfile.name}")
            continue

        print(f"  [{i}/{len(products)}] Downloading: {product}")
        with product.open() as fsrc:
            outfile.write_bytes(fsrc.read())

    print(f"[{key}] Done")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"Usage: python scripts/download.py <{'|'.join(STORMS)}|--all>")
        sys.exit(1)

    keys = list(STORMS) if sys.argv[1] == "--all" else [sys.argv[1]]
    for key in keys:
        if key not in STORMS:
            print(f"Unknown storm: {key}. Choose from: {', '.join(STORMS)}")
            sys.exit(1)
        download_storm(key, STORMS[key])
