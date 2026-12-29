"""Station and weather checks before alignment."""
import pandas as pd

from .load_data import CONFIG
from .validate_data import check_hours

UNITS = {
    "pm1": "µg/m³", "pm25": "µg/m³", "pm10": "µg/m³",
    "temperature": "c", "relativehumidity": "%", "um003": "particles/cm³",
}


def clean_station(raw):
    if not raw.location_id.eq(CONFIG["station_id"]).fillna(False).all():
        raise ValueError("Unexpected station")
    if set(raw.parameter) != set(UNITS) or not raw.units.eq(raw.parameter.map(UNITS)).all():
        raise ValueError("Unexpected parameters or units")
    if raw.sensors_id.isna().any() or raw.groupby("parameter").sensors_id.nunique().ne(1).any():
        raise ValueError("Review sensor identifiers before combining observations")

    obs = raw.drop_duplicates().copy()
    obs["utc"] = pd.to_datetime(obs.datetime, utc=True)
    if obs.utc.isna().any() or obs.utc.ne(obs.utc.dt.floor("h")).any():
        raise ValueError("Missing or off-hour station timestamp")
    if obs.duplicated(["utc", "parameter"]).any():
        raise ValueError("Conflicting observations for the same hour and parameter")

    station = obs.pivot(index="utc", columns="parameter", values="value").sort_index()
    station = station.asfreq("h").rename(columns={
        "temperature": "sensor_temp_c", "relativehumidity": "sensor_rh_pct"
    })
    if station[["pm1", "pm25", "pm10", "um003"]].lt(0).any().any():
        raise ValueError("Negative particle measurement")
    if not station.sensor_rh_pct.dropna().between(0, 100).all():
        raise ValueError("Invalid sensor humidity")

    paired = station.pm10.notna() & station.pm25.notna()
    inverted = station.pm10 < station.pm25
    station["pm10_below_pm25"] = inverted.astype("boolean").where(paired)
    station["pair_passes_order_check"] = paired & ~inverted
    return station


def clean_weather(main, extra, era):
    for frame in (main, extra, era):
        check_hours(frame.index)
    power = main.join(extra, how="outer", validate="1:1").replace(-999, float("nan"))
    if era.eq(-999).any().any():
        raise ValueError("Unexpected ERA5 sentinel")
    for values, upper in [(power.power_WD10M, 360), (power.power_RH2M, 100),
                          (era.era5_relative_humidity_2m, 100)]:
        if not values.dropna().between(0, upper).all():
            raise ValueError(f"Out-of-range values in {values.name}")
    for values in (power.power_WS10M, power.power_PRECTOTCORR, era.era5_boundary_layer_height):
        if values.lt(0).any():
            raise ValueError(f"Negative values in {values.name}")
    return power, era
