import sqlite3

DB_PATH = "data/weather.db"
SQL_PATH = "load/queries.sql"


def main():
    with open(SQL_PATH, "r") as f:
        sql = f.read()

    statements = [s.strip() for s in sql.split(";") if s.strip()]

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    for i, stmt in enumerate(statements, start=1):
        print(f"\n--- Query {i} ---")
        cur.execute(stmt)
        cols = [d[0] for d in cur.description]
        print(" | ".join(cols))
        for row in cur.fetchall():
            print(" | ".join(str(v) for v in row))

    conn.close()


if __name__ == "__main__":
    main()