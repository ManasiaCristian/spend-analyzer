WITH months AS (
    SELECT substr(day, 1, 7) AS month, SUM(cents) AS cents
    FROM unique_invoices
    GROUP BY month
)
SELECT month,
       cents / 100.0                                            AS spend,
       (cents - LAG(cents) OVER (ORDER BY month)) / 100.0       AS change_from_last_month
FROM months
ORDER BY month;
