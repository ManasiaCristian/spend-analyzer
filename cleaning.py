"""Turns messy values from a spreadsheet export into clean ones."""
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

LEGAL_FORMS = {"ltd", "inc", "srl", "gmbh", "llp", "llc", "sa"}
DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y", "%d.%m.%Y")

# The first word found in the description decides the category.
CATEGORIES = {
    "cloud": "IT",
    "paper": "Office supplies",
    "furniture": "Office supplies",
    "delivery": "Logistics",
    "cleaning": "Facilities",
    "advisory": "Consulting",
}


def clean_supplier(text: str) -> str:
    """'NORTHWIND  PAPER Ltd.' and 'Northwind Paper' both become 'Northwind Paper'."""
    words = re.sub(r"[.,]", " ", text).split()
    while words and words[-1].lower() in LEGAL_FORMS:
        words.pop()
    if not words:
        raise ValueError("the supplier is missing")
    return " ".join(word.capitalize() for word in words)


def clean_date(text: str) -> date:
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(text.strip(), date_format).date()
        except ValueError:
            pass
    raise ValueError(f"unknown date '{text}'")


def clean_amount(text: str) -> Decimal:
    """Understands 1234.50, 1,234.50 and 1.234,50. The last separator marks the decimals."""
    text = text.strip().replace(" ", "")
    if text.rfind(",") > text.rfind("."):
        text = text.replace(".", "").replace(",", ".")
    else:
        text = text.replace(",", "")
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"unknown amount '{text}'") from None
    if not amount.is_finite():
        raise ValueError(f"unknown amount '{text}'")
    return amount


def find_category(description: str) -> str:
    for word in re.findall(r"[a-z]+", description.lower()):
        if word in CATEGORIES:
            return CATEGORIES[word]
    return "Other"
