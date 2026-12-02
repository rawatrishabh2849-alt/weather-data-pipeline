import logging
import subprocess
import sys
from datetime import datetime

logging.basicConfig(
    filename="pipeline.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

STEPS = [
    ("extract", [sys.executable, "extract/extract_weather.py"]),
    ("transform", [sys.executable, "transform/clean_weather.py"]),
    ("load", [sys.executable, "load/load_to_db.py"]),
    ("query", [sys.executable, "load/run_queries.py"]),
]


def run_step(name, cmd):
    logging.info(f"Starting {name}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        logging.error(f"{name} failed:\n{result.stderr}")
        print(f"{name} FAILED — see pipeline.log")
        sys.exit(1)
    logging.info(f"{name} finished OK")
    print(f"{name} OK")


def main():
    logging.info(f"Pipeline run started at {datetime.now()}")
    for name, cmd in STEPS:
        run_step(name, cmd)
    logging.info("Pipeline run finished")
    print("Pipeline complete — see pipeline.log")


if __name__ == "__main__":
    main()