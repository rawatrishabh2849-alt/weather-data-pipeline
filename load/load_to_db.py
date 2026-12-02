import sqlite3
import pandas as pd

CSV_PATH = "data/clean_weather.csv"
DB_PATH = "data/weather.db"

CITY_COORDS = {
    "Dehradun": (30.32, 78.03),
    "Delhi": (28.61, 77.21),
    "Mumbai": (19.08, 72.88),
    "Bengaluru": (12.97, 77.59),
    "Chennai": (13.08, 80.27),
}

CREATE_CITIES = """
CREATE TABLE IF NOT EXISTS cities (
    city_id INTEGER PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    latitude REAL,
    longitude REAL
)
"""

CREATE_READINGS = """
CREATE TABLE IF NOT EXISTS weather_readings (
    reading_id INTEGER PRIMARY KEY,
    city_id INTEGER NOT NULL,
    timestamp TEXT NOT NULL,
    temperature_c REAL,
    humidity_pct REAL,
    precipitation_mm REAL,
    wind_speed_kmh REAL,
    FOREIGN KEY (city_id) REFERENCES cities(city_id)
)
"""


def main():
    df = pd.read_csv(CSV_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("DROP TABLE IF EXISTS weather_readings")
    cur.execute("DROP TABLE IF EXISTS cities")
    cur.execute(CREATE_CITIES)
    cur.execute(CREATE_READINGS)

    for name, (lat, lon) in CITY_COORDS.items():
        cur.execute(
            "INSERT INTO cities (name, latitude, longitude) VALUES (?, ?, ?)",
            (name, lat, lon),
        )

    cur.execute("SELECT city_id, name FROM cities")
    city_ids = {name: cid for cid, name in cur.fetchall()}

    rows = [
        (
            city_ids[r.city],
            r.timestamp,
            r.temperature_c,
            r.humidity_pct,
            r.precipitation_mm,
            r.wind_speed_kmh,
        )
        for r in df.itertuples(index=False)
    ]
    cur.executemany(
        """INSERT INTO weather_readings
           (city_id, timestamp, temperature_c, humidity_pct, precipitation_mm, wind_speed_kmh)
           VALUES (?, ?, ?, ?, ?, ?)""",
        rows,
    )

    conn.commit()

    n_cities = cur.execute("SELECT COUNT(*) FROM cities").fetchone()[0]
    n_readings = cur.execute("SELECT COUNT(*) FROM weather_readings").fetchone()[0]
    print(f"Inserted {n_cities} cities and {n_readings} readings into {DB_PATH}")

    conn.close()


if __name__ == "__main__":
    main()