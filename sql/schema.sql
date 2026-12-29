CREATE TABLE invoices (
    id       INTEGER PRIMARY KEY,
    invoice  TEXT    NOT NULL,
    supplier TEXT    NOT NULL,
    day      TEXT    NOT NULL,  -- 2026-03-31
    category TEXT    NOT NULL,
    cents    INTEGER NOT NULL
);

-- The same invoice number, supplier, day and amount twice is one invoice typed in twice.
-- Every total uses this view, so duplicates are not counted.
CREATE VIEW unique_invoices AS
SELECT DISTINCT invoice, supplier, day, category, cents
FROM invoices;
