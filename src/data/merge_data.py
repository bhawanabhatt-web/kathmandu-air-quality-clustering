"""Align weather to station hours and publish the verified CSV."""
from tempfile import NamedTemporaryFile
from pathlib import Path

import pandas as pd

from .load_data import CONFIG, HOURLY, load_hourly
from .validate_data import check_hours


def merge_hourly(station, power, era):
    hours = station.index
    check_hours(hours)
    hourly = station.copy()
    for weather in (power, era):
        check_hours(weather.index)
        common = hours.intersection(weather.index)
        if common.empty:
            raise ValueError("Weather and station periods do not overlap")
        hourly = hourly.join(weather, how="left", validate="1:1")
        pd.testing.assert_frame_equal(
            hourly.loc[common, weather.columns], weather.loc[common],
            check_names=False, check_freq=False, check_exact=True
        )
    pd.testing.assert_frame_equal(hourly[station.columns], station,
                                  check_names=False, check_exact=True)
    hourly.insert(0, "local_time", hours.tz_convert(CONFIG["timezone"]))
    return hourly


def save_hourly(hourly, path=HOURLY):
    check_hours(hourly.index)
    if not hourly.local_time.dt.tz_convert("UTC").equals(hourly.index.to_series()):
        raise ValueError("Local and UTC timestamps disagree")
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as temp:
        staged = Path(temp.name)
    try:
        hourly.to_csv(staged, index_label="utc")
        pd.testing.assert_frame_equal(load_hourly(staged), hourly, check_freq=False, check_exact=True)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)
    return path
