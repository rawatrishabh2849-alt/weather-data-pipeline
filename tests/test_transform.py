import json

import pandas as pd
import pytest

from transform.clean_weather import check, load_city


def _write_raw(tmp_path, city="delhi", hours=2):
    payload = {
        "hourly": {
            "time": [f"2026-12-02T0{h}:00" for h in range(hours)],
            "temperature_2m": [15.0 - 0.5 * h for h in range(hours)],
            "relative_humidity_2m": [80 + h for h in range(hours)],
            "precipitation": [0.0 for _ in range(hours)],
            "wind_speed_10m": [1.5 for _ in range(hours)],
        }
    }
    path = tmp_path / f"raw_{city}.json"
    path.write_text(json.dumps(payload))
    return path


def _valid_frame(**overrides):
    data = {
        "timestamp": pd.to_datetime(["2026-12-02T00:00", "2026-12-02T01:00"]),
        "temperature_c": [15.0, 14.5],
        "humidity_pct": [80, 82],
        "precipitation_mm": [0.0, 0.0],
        "wind_speed_kmh": [1.5, 1.2],
        "city": ["Delhi", "Delhi"],
    }
    data.update(overrides)
    return pd.DataFrame(data)


def test_load_city_maps_columns_and_city_name(tmp_path):
    df = load_city(str(_write_raw(tmp_path)))

    assert df["city"].unique().tolist() == ["Delhi"]
    assert set(df.columns) == {
        "timestamp",
        "temperature_c",
        "humidity_pct",
        "precipitation_mm",
        "wind_speed_kmh",
        "city",
    }
    # timestamp should be parsed, not left as strings
    assert pd.api.types.is_datetime64_any_dtype(df["timestamp"])


def test_valid_data_passes_checks():
    check(_valid_frame())  # should not raise


def test_impossible_temperature_is_rejected():
    with pytest.raises(ValueError, match="outside"):
        check(_valid_frame(temperature_c=[15.0, 120.0]))


def test_duplicate_city_timestamp_is_rejected():
    dup_ts = pd.to_datetime(["2026-12-02T00:00", "2026-12-02T00:00"])
    with pytest.raises(ValueError, match="duplicate"):
        check(_valid_frame(timestamp=dup_ts))