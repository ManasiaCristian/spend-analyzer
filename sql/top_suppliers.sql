SELECT RANK() OVER (ORDER BY SUM(cents) DESC) AS place,
       supplier,
       COUNT(*)                               AS invoices,
       SUM(cents) / 100.0                     AS spend
FROM unique_invoices
GROUP BY supplier
ORDER BY place
LIMIT 10;
