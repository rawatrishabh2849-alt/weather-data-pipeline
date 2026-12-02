import json
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

CITIES = {
    "Dehradun": (30.32, 78.03),
    "Delhi": (28.61, 77.21),
    "Mumbai": (19.08, 72.88),
    "Bengaluru": (12.97, 77.59),
    "Chennai": (13.08, 80.27),
}

API_URL = "https://api.open-meteo.com/v1/forecast"

HOURLY_VARS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
]


def make_session():
    """Session with retry/backoff for transient API failures."""
    session = requests.Session()
    retries = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    session.mount("https://", HTTPAdapter(max_retries=retries))
    return session


def fetch_city(name, lat, lon, session):
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(HOURLY_VARS),
        "timezone": "Asia/Kolkata",
    }
    response = session.get(API_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def save_raw(name, data):
    path = f"data/raw_{name.lower()}.json"
    with open(path, "w") as f:
        json.dump(data, f)
    return path


def main():
    session = make_session()
    ok = 0

    for name, (lat, lon) in CITIES.items():
        try:
            data = fetch_city(name, lat, lon, session)
            path = save_raw(name, data)
            print(f"OK    {name}: saved {path}")
            ok += 1
        except Exception as exc:
            print(f"FAIL  {name}: {exc}")

    print(f"Done: {ok}/{len(CITIES)} cities fetched.")


if __name__ == "__main__":
    main()