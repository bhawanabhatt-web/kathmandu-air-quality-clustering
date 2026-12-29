"""Collection stage only. This command never generates data."""
from .data.validate_data import verify

if __name__ == "__main__":
    print(f"Verified {verify()} original files.")
