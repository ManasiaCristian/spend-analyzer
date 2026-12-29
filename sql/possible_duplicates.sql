SELECT invoice,
       supplier,
       day,
       COUNT(*)                          AS times_entered,
       cents / 100.0                     AS amount,
       (COUNT(*) - 1) * cents / 100.0    AS paid_too_much_if_real
FROM invoices
GROUP BY invoice, supplier, day, cents
HAVING COUNT(*) > 1
ORDER BY paid_too_much_if_real DESC;
