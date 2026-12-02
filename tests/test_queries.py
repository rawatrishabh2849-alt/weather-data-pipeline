from pathlib import Path

QUERIES = Path(__file__).resolve().parents[1] / "load" / "queries.sql"


def test_five_queries_present():
    statements = [s for s in QUERIES.read_text().split(";") if s.strip()]
    assert len(statements) == 5


def test_every_query_mentions_the_fact_table():
    text = QUERIES.read_text()
    # each of the five blocks should read from weather_readings
    assert text.count("weather_readings") >= 5