import sqlite3

import pandas as pd
import pytest

import load.load_to_db as loader


@pytest.fixture()
def sample_csv(tmp_path):
    df = pd.DataFrame(
        [
            ["Delhi", "2026-12-02T00:00", 15.0, 80.0, 0.0, 1.5],
            ["Delhi", "2026-12-02T01:00", 14.5, 82.0, 0.0, 1.2],
            ["Mumbai", "2026-12-02T00:00", 28.0, 70.0, 0.0, 3.0],
        ],
        columns=[
            "city",
            "timestamp",
            "temperature_c",
            "humidity_pct",
            "precipitation_mm",
            "wind_speed_kmh",
        ],
    )
    path = tmp_path / "clean.csv"
    df.to_csv(path, index=False)
    return path


@pytest.fixture()
def db_path(tmp_path, sample_csv, monkeypatch):
    db = tmp_path / "weather.db"
    monkeypatch.setattr(loader, "CSV_PATH", str(sample_csv))
    monkeypatch.setattr(loader, "DB_PATH", str(db))
    return db


def test_schema_and_foreign_key_join(db_path):
    loader.main()

    conn = sqlite3.connect(db_path)
    try:
        n_cities = conn.execute("SELECT COUNT(*) FROM cities").fetchone()[0]
        n_rows = conn.execute("SELECT COUNT(*) FROM weather_readings").fetchone()[0]

        assert n_cities == 5
        assert n_rows == 3

        joined = conn.execute(
            """SELECT c.name, w.temperature_c
               FROM weather_readings w
               JOIN cities c ON c.city_id = w.city_id
               ORDER BY w.temperature_c"""
        ).fetchall()
    finally:
        conn.close()

    assert joined[0] == ("Delhi", 14.5)
    assert joined[-1] == ("Mumbai", 28.0)


def test_reloading_does_not_duplicate_rows(db_path):
    loader.main()
    loader.main()

    conn = sqlite3.connect(db_path)
    try:
        n_rows = conn.execute("SELECT COUNT(*) FROM weather_readings").fetchone()[0]
    finally:
        conn.close()

    assert n_rows == 3