"""Cleans an invoice export, loads it into SQLite and answers questions with SQL.

    python analyze.py                      uses data/invoices.csv
    python analyze.py other_file.csv

The answers are printed and also saved as CSV files in output/, ready for Excel or Power BI.
"""
import csv
import sqlite3
import sys
from pathlib import Path

from cleaning import clean_amount, clean_date, clean_supplier, find_category

HERE = Path(__file__).parent


def load(csv_path: Path, db: sqlite3.Connection) -> list[str]:
    """Fills the invoices table. Returns one message for every row that had to be left out."""
    db.executescript((HERE / "sql" / "schema.sql").read_text(encoding="utf-8"))
    problems = []
    with csv_path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                if not row["invoice"].strip():
                    raise ValueError("the invoice number is missing")
                values = (
                    row["invoice"].strip(),
                    clean_supplier(row["supplier"]),
                    clean_date(row["date"]).isoformat(),
                    find_category(row["description"]),
                    # Money is stored in whole cents, so adding it up never causes rounding errors.
                    int(round(clean_amount(row["amount"]) * 100)),
                )
            except ValueError as error:
                problems.append(f"line {reader.line_num}: {error}")
                continue
            db.execute("INSERT INTO invoices (invoice, supplier, day, category, cents) VALUES (?, ?, ?, ?, ?)", values)
    db.commit()
    return problems


def run_query(db: sqlite3.Connection, name: str) -> tuple[list[str], list[tuple]]:
    cursor = db.execute((HERE / "sql" / f"{name}.sql").read_text(encoding="utf-8"))
    return [column[0] for column in cursor.description], cursor.fetchall()


def print_table(title: str, header: list[str], rows: list[tuple]) -> None:
    print(f"\n{title}")
    cells = [header] + [[f"{value:,.2f}" if isinstance(value, float) else str(value) for value in row] for row in rows]
    widths = [max(len(line[i]) for line in cells) for i in range(len(header))]
    for line in cells:
        print("  " + "  ".join(cell.ljust(width) for cell, width in zip(line, widths)).rstrip())


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "data" / "invoices.csv"
    db = sqlite3.connect(":memory:")
    problems = load(csv_path, db)

    output = HERE / "output"
    output.mkdir(exist_ok=True)
    for name, title in [
        ("spend_by_category", "Spend by category"),
        ("top_suppliers", "Top suppliers"),
        ("spend_by_month", "Spend by month"),
        ("possible_duplicates", "Invoices that were probably entered twice"),
    ]:
        header, rows = run_query(db, name)
        print_table(title, header, rows)
        with (output / f"{name}.csv").open("w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerows([header, *rows])

    print(f"\n{len(problems)} rows were left out")
    for problem in problems:
        print("  " + problem)


if __name__ == "__main__":
    main()
