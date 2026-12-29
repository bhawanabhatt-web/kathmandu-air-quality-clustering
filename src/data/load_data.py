"""Read source files and the verified hourly table."""
import csv
import json
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = yaml.safe_load((ROOT / "config/config.yaml").read_text(encoding="utf8"))
RAW = ROOT / CONFIG["raw"]
HOURLY = ROOT / CONFIG["processed"] / "hourly_station_weather.csv"


def inventory():
    """Return the original source register."""
    with (ROOT / CONFIG["manifest"]).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def load_openaq():
    files = sorted((RAW / "OpenAQ").glob("*.csv.gz"))
    return pd.concat((pd.read_csv(path) for path in files), ignore_index=True)


def load_power(filename):
    with (RAW / "NASA_POWER" / filename).open(encoding="utf-8") as stream:
        header = []
        for line in stream:
            header.append(line)
            if line.strip() == "-END HEADER-":
                break
        else:
            raise ValueError(f"Missing POWER header terminator in {filename}")
        if "in UTC" not in "".join(header):
            raise ValueError(f"Expected UTC timestamps in {filename}")
        frame = pd.read_csv(stream)
    keys = ["YEAR", "MO", "DY", "HR"]
    dates = frame[keys].set_axis(["year", "month", "day", "hour"], axis=1)
    frame.index = pd.to_datetime(dates, utc=True)
    return frame.drop(columns=keys).add_prefix("power_")


def load_era5():
    source = json.loads((RAW / "OpenMeteo/era5.json").read_text(encoding="utf-8"))
    if source["utc_offset_seconds"] != 0:
        raise ValueError("ERA5 timestamps must be in UTC")
    frame = pd.DataFrame(source["hourly"])
    frame.index = pd.to_datetime(frame.pop("time"), utc=True)
    return frame.astype(float).add_prefix("era5_")


def load_hourly(path=HOURLY):
    frame = pd.read_csv(path, parse_dates=["utc", "local_time"], index_col="utc",
                        dtype={"pm10_below_pm25": "boolean"}, float_precision="round_trip")
    frame["local_time"] = frame.local_time.dt.tz_convert(CONFIG["timezone"])
    return frame
