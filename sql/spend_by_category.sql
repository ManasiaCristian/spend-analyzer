SELECT category,
       COUNT(*)                                                    AS invoices,
       SUM(cents) / 100.0                                          AS spend,
       ROUND(100.0 * SUM(cents) / SUM(SUM(cents)) OVER (), 1)      AS percent
FROM unique_invoices
GROUP BY category
ORDER BY spend DESC;
