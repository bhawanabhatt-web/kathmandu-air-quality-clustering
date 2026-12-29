import pandas as pd
import pytest

from src.data.clean_data import clean_station, clean_weather
from src.data.load_data import load_era5, load_hourly, load_openaq, load_power
from src.data.merge_data import merge_hourly, save_hourly


@pytest.fixture(scope="module")
def sources():
    station = clean_station(load_openaq())
    power, era = clean_weather(load_power("POWER_hourly.csv"), load_power("extra.csv"), load_era5())
    return station, power, era


def test_station_snapshot(sources):
    station, power, _ = sources
    assert len(station) == 21265
    assert station.pm25.count() == 16502
    assert station.pm10_below_pm25.count() == 5186
    assert station.pm10_below_pm25.sum() == 1
    assert station.pair_passes_order_check.sum() == 5185
    assert power.power_ALLSKY_SFC_SW_DWN.isna().sum() == 456


def test_alignment_and_export(sources, tmp_path):
    station, _, era = sources
    hourly = merge_hourly(*sources)
    assert hourly.index.equals(station.index)
    assert hourly.loc[hourly.index > era.index.max(), era.columns].isna().all().all()
    path = save_hourly(hourly, tmp_path / "hourly.csv")
    pd.testing.assert_frame_equal(load_hourly(path), hourly, check_freq=False, check_exact=True)


def test_reject_duplicate_weather_hours(sources):
    station, power, era = sources
    with pytest.raises(ValueError, match="unique"):
        merge_hourly(station, pd.concat([power, power.iloc[-1:]]), era)
