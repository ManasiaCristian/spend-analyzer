# Spend Analyzer

Takes a messy invoice export, cleans it and shows where the money goes: by category, by supplier and by month. It also finds invoices that were probably entered twice.

**Built with:** Python, SQL (SQLite), standard library only

## Run it

You need Python 3.10 or newer.

```
python analyze.py
```

The results are printed and saved as CSV files in `output/`, which Excel and Power BI can open. Use `python analyze.py other_file.csv` for your own file.

Run the tests with `python -m unittest discover tests`.

The sample data is made up. `make_sample_data.py` creates it, with the kinds of mistakes that real exports have.

## What gets cleaned

| Problem | Example |
| --- | --- |
| One supplier, several spellings | `NORTHWIND PAPER`, `Northwind Paper Ltd.` |
| Three date formats | `2026-03-04`, `04/03/2026`, `04.03.2026` |
| Two number formats | `1,234.50` and `1.234,50` |
| The same invoice entered twice | Counted once and listed in the report |
| Rows that cannot be fixed | Left out and listed with their line number |

## How it is built

| Part | Job |
| --- | --- |
| `cleaning.py` | One small function for each kind of value |
| `analyze.py` | Loads the clean rows, runs the queries and saves the results |
| `sql/` | One file per question, using `GROUP BY`, window functions and a view |

## Choices worth explaining

- **Nothing disappears silently.** Every row that is left out is listed with the reason, so somebody can fix the source.
- **Money is stored in whole cents.** Adding up decimal numbers such as 0.1 on a computer gives small errors.
- **Duplicates are removed in one place.** Every total reads the `unique_invoices` view, so no query can forget it.

## Limits

- `03/04/2026` is always read as 3 April. American dates would need a setting.
- `1,234` is read as 1.234, because the last separator marks the decimals. Amounts are expected to have two decimals.
