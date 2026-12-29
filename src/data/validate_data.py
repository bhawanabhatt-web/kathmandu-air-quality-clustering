"""Read-only verification of original file bytes."""
import hashlib
from .load_data import RAW, inventory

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
