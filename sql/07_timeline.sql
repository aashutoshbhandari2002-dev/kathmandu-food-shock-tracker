-- How do prices move day by day around a shock? 100 = average of the 14 days before.
WITH indexed AS (
    SELECT
        CAST(JULIANDAY(p.date) - JULIANDAY(e.shock_date) AS INTEGER) AS day,
        v.keeps,
        100.0 * p.price / e.price_before AS price_index
    FROM shock_effects e
    JOIN prices p ON p.product = e.product
                 AND p.date BETWEEN DATE(e.shock_date, '-14 days') AND DATE(e.shock_date, '+14 days')
    JOIN vegetables v ON v.product = e.product
)
SELECT day, keeps, ROUND(AVG(price_index), 1) AS price_index, COUNT(*) AS prices
FROM indexed
GROUP BY day, keeps
ORDER BY keeps, day;
