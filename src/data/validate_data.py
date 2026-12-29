"""Read-only verification of original file bytes."""
import hashlib
import pandas as pd

from .load_data import RAW, inventory


def check_hours(index):
    if index.empty or str(index.tz) != "UTC" or index.hasnans:
        raise ValueError("Expected nonempty UTC timestamps")
    expected = pd.date_range(index.min().floor("h"), index.max(), freq="h")
    if not index.equals(expected):
        raise ValueError("Expected unique, continuous UTC hours in chronological order")

def verify():
    rows = inventory()
    names = {row["file"] for row in rows}
    actual = {p.relative_to(RAW).as_posix() for p in RAW.rglob("*") if p.is_file()}
    if names != actual or len(names) != len(rows):
        raise ValueError(f"Manifest mismatch or duplicate entries: {names ^ actual}")
    for row in rows:
        path = RAW / row["file"]
        if path.stat().st_size != int(row["bytes"]) or hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Source changed: {path}")
    return len(rows)
