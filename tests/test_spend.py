"""Run with: python -m unittest discover tests"""
import sqlite3
import sys
import tempfile
import unittest
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analyze import load, run_query
from cleaning import clean_amount, clean_date, clean_supplier, find_category


class CleaningTests(unittest.TestCase):
    def test_different_spellings_become_one_supplier(self):
        for text in ("Northwind Paper Ltd", "NORTHWIND PAPER", " northwind  paper ltd. "):
            self.assertEqual(clean_supplier(text), "Northwind Paper")

    def test_all_three_date_formats_give_the_same_day(self):
        for text in ("2026-03-04", "04/03/2026", "04.03.2026"):
            self.assertEqual(clean_date(text), date(2026, 3, 4))

    def test_amounts_in_both_number_formats(self):
        for text in ("1234.50", "1,234.50", "1.234,50", "1234,50"):
            self.assertEqual(clean_amount(text), Decimal("1234.50"))

    def test_impossible_values_are_refused(self):
        for clean, text in ((clean_date, "31/02/2026"), (clean_amount, "n/a"), (clean_amount, "NaN"), (clean_supplier, " Ltd. ")):
            with self.assertRaises(ValueError):
                clean(text)

    def test_the_category_comes_from_a_word_in_the_description(self):
        self.assertEqual(find_category("Cloud servers, March"), "IT")
        self.assertEqual(find_category("Birthday cake"), "Other")


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invoices.csv"
            path.write_text(
                "invoice,supplier,date,description,amount\n"
                "A1,Blue Cloud Inc,2026-01-10,Cloud servers,100.10\n"
                'A1,BLUE CLOUD,10/01/2026,Cloud servers,"100,10"\n'  # A1 again, typed differently
                "A2,Swift Couriers,2026-02-01,Parcel delivery,300.00\n"
                "A3,Swift Couriers,2026-02-30,Parcel delivery,10.00\n",  # 30 February
                encoding="utf-8",
            )
            self.problems = load(path, self.db)

    def tearDown(self):
        self.db.close()

    def test_a_broken_row_is_reported_and_left_out(self):
        self.assertEqual(self.problems, ["line 5: unknown date '2026-02-30'"])

    def test_a_duplicate_is_found_but_counted_once(self):
        _, duplicates = run_query(self.db, "possible_duplicates")
        self.assertEqual(duplicates, [("A1", "Blue Cloud", "2026-01-10", 2, 100.10, 100.10)])

        _, categories = run_query(self.db, "spend_by_category")
        self.assertEqual(categories, [("Logistics", 1, 300.0, 75.0), ("IT", 1, 100.10, 25.0)])

    def test_each_month_is_compared_with_the_month_before(self):
        _, months = run_query(self.db, "spend_by_month")
        self.assertEqual(months, [("2026-01", 100.10, None), ("2026-02", 300.0, 199.90)])


if __name__ == "__main__":
    unittest.main()
