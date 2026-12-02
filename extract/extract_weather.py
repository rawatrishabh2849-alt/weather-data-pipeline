import json
import os

import requests

API_URL = "https://api.open-meteo.com/v1/forecast"
OUTPUT_DIR = "data"

CITIES = {
    "Dehradun": (30.32, 78.03),
    "Delhi": (28.61, 77.21),
    "Mumbai": (19.08, 72.88),
    "Bengaluru": (12.97, 77.59),
    "Chennai": (13.08, 80.27),
}


def fetch_city(name, lat, lon):
    """Request hourly weather data for one city and return it as a dictionary."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "timezone": "Asia/Kolkata",
    }
    response = requests.get(API_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def save_raw(name, data):
    """Save the raw API response to data/raw_<city>.json."""
    path = os.path.join(OUTPUT_DIR, f"raw_{name.lower()}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return path


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    succeeded = 0

    for name, (lat, lon) in CITIES.items():
        try:
            data = fetch_city(name, lat, lon)
            path = save_raw(name, data)
            print(f"OK    {name}: saved {path}")
            succeeded += 1
        except requests.RequestException as error:
            print(f"FAIL  {name}: {error}")

    print(f"Done: {succeeded}/{len(CITIES)} cities fetched.")


if __name__ == "__main__":
    main()
