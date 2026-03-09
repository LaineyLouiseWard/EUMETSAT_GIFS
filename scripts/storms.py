"""Load pipeline config from config.yaml and credentials.yaml."""

from datetime import datetime
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent

with open(ROOT / "config.yaml") as f:
    _cfg = yaml.safe_load(f)

with open(ROOT / "credentials.yaml") as f:
    _creds = yaml.safe_load(f)

COLLECTION_ID = _cfg["collection_id"]
CONSUMER_KEY = _creds["consumer_key"]
CONSUMER_SECRET = _creds["consumer_secret"]
PRODUCTS = _cfg["products"]
CROPS = _cfg["crops"]

STORMS = {}
for key, val in _cfg["storms"].items():
    STORMS[key] = {
        "label": val["label"],
        "dtstart": datetime.fromisoformat(val["dtstart"]),
        "dtend": datetime.fromisoformat(val["dtend"]),
    }
