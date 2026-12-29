"""Read source metadata without modifying observations."""
import csv
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = yaml.safe_load((ROOT / "config/config.yaml").read_text(encoding="utf8"))
RAW = ROOT / CONFIG["raw"]

def inventory():
    """Return the original source register."""
    with (ROOT / CONFIG["manifest"]).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))
