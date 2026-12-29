"""Creates data/invoices.csv: made-up invoices with the mistakes that real exports have.

No real company or person is in this file. The same seed always gives the same data.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)

# Supplier: the different ways people typed the name, and what they buy there.
SUPPLIERS = {
    "Northwind Paper": (["Northwind Paper Ltd", "NORTHWIND PAPER", "Northwind Paper Ltd."], "Printer paper", (40, 400)),
    "Blue Cloud Hosting": (["Blue Cloud Hosting Inc", "Blue Cloud Hosting", "blue cloud hosting inc."], "Cloud servers", (900, 4000)),
    "Swift Couriers": (["Swift Couriers SRL", "Swift  Couriers", "SWIFT COURIERS SRL"], "Parcel delivery", (15, 250)),
    "Bright Cleaning": (["Bright Cleaning GmbH", "Bright Cleaning"], "Office cleaning", (300, 700)),
    "Desk & Chair Co": (["Desk & Chair Co", "DESK & CHAIR CO."], "Office furniture", (150, 2500)),
    "Penrose Consulting": (["Penrose Consulting LLP", "Penrose Consulting"], "Advisory hours", (2000, 9000)),
}
DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y"]


def main() -> None:
    rows = []
    for number in range(1, 401):
        spellings, description, (low, high) = SUPPLIERS[random.choice(list(SUPPLIERS))]
        day = date(2026, 1, 1) + timedelta(days=random.randrange(334))
        amount = round(random.uniform(low, high), 2)
        text = f"{amount:.2f}"
        if random.random() < 0.3:  # some people use the European format: 1.234,50
            text = f"{amount:,.2f}".translate(str.maketrans(",.", ".,"))
        rows.append([f"INV-{number:04}", random.choice(spellings), day.strftime(random.choice(DATE_FORMATS)), description, text])

    # Twelve invoices were entered twice, and four rows are broken.
    rows += [row[:] for row in random.sample(rows, 12)]
    rows += [["INV-0901", "Swift Couriers", "31/02/2026", "Parcel delivery", "20.00"],
             ["INV-0902", "", "2026-03-04", "Printer paper", "55.00"],
             ["INV-0903", "Bright Cleaning", "2026-05-06", "Office cleaning", "n/a"],
             ["", "Bright Cleaning", "2026-05-07", "Office cleaning", "310.00"]]
    random.shuffle(rows)

    path = Path(__file__).parent / "data" / "invoices.csv"
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["invoice", "supplier", "date", "description", "amount"])
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {path.name}")


if __name__ == "__main__":
    main()
