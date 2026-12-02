import json
import glob
import pandas as pd

RAW_GLOB = "data/raw_*.json"
OUT_PATH = "data/clean_weather.csv"

RENAME = {
    "time": "timestamp",
    "temperature_2m": "temperature_c",
    "relative_humidity_2m": "humidity_pct",
    "precipitation": "precipitation_mm",
    "wind_speed_10m": "wind_speed_kmh",
}


def load_city(path):
    with open(path, "r") as f:
        data = json.load(f)

    df = pd.DataFrame(data["hourly"])

    city = path.split("raw_")[1].replace(".json", "").capitalize()
    df["city"] = city

    df = df.rename(columns=RENAME)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df


def check(df):
    print("Missing values per column:")
    print(df.isna().sum())

    if df["timestamp"].isna().any():
        raise ValueError("Found missing timestamps")

    bad_temp = ~df["temperature_c"].between(-10, 55)
    if bad_temp.any():
        raise ValueError(f"Found {bad_temp.sum()} temperatures outside -10 to 55 C")

    dup = df.duplicated(subset=["city", "timestamp"]).sum()
    if dup > 0:
        raise ValueError(f"Found {dup} duplicate city+timestamp rows")

    print("All checks passed")


def main():
    frames = [load_city(path) for path in glob.glob(RAW_GLOB)]
    df = pd.concat(frames, ignore_index=True)

    check(df)

    df.to_csv(OUT_PATH, index=False)
    print(f"Saved {len(df)} rows to {OUT_PATH}")


if __name__ == "__main__":
    main()