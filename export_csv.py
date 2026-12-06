import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EXPORT_MARKER = "-- EXPORT:"
REPORT_MARKER = "-- REPORT ONLY"


def export_queries(sql_file):
    queries = {}
    current_name = None
    current_lines = []

    def save_current():
        if current_name is not None:
            queries[current_name] = "\n".join(current_lines).strip()

    for line in sql_file.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith(EXPORT_MARKER):
            save_current()
            current_name = stripped[len(EXPORT_MARKER):].strip()
            current_lines = []
        elif stripped == REPORT_MARKER:
            save_current()
            current_name = None
            current_lines = []
        elif current_name is not None:
            current_lines.append(line)
    save_current()

    expected = {"sku_plan.csv", "focus_weeks.csv"}
    if queries.keys() != expected or any(not query for query in queries.values()):
        raise ValueError("04_plan.sql must contain both non-empty marked export queries")
    return queries


def write_csv(connection, filename, query):
    cursor = connection.execute(query)
    with (ROOT / filename).open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow([column[0] for column in cursor.description])
        writer.writerows(cursor.fetchall())


def main():
    queries = export_queries(ROOT / "04_plan.sql")
    with sqlite3.connect(ROOT / "zepto_festive.db") as connection:
        for filename, query in queries.items():
            write_csv(connection, filename, query)
    print("sku_plan.csv and focus_weeks.csv created from 04_plan.sql.")


if __name__ == "__main__":
    main()
