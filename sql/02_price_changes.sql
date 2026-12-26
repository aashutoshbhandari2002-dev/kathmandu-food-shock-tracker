-- For every day and vegetable: how does the average price of the next 7 days compare
-- with the average of the 14 days before? Days with too few prices are left out.

DROP TABLE IF EXISTS price_changes;
CREATE TABLE price_changes AS
WITH RECURSIVE calendar(date) AS (
    SELECT MIN(date) FROM prices
    UNION ALL
    SELECT DATE(date, '+1 day') FROM calendar WHERE date < (SELECT MAX(date) FROM prices)
),
windows AS (
    SELECT
        c.date,
        p.product,
        AVG(CASE WHEN p.date < c.date THEN p.price END) AS price_before,
        AVG(CASE WHEN p.date > c.date THEN p.price END) AS price_after,
        COUNT(CASE WHEN p.date < c.date THEN 1 END) AS days_before,
        COUNT(CASE WHEN p.date > c.date THEN 1 END) AS days_after
    FROM calendar c
    JOIN prices p ON p.date BETWEEN DATE(c.date, '-14 days') AND DATE(c.date, '+7 days')
    GROUP BY c.date, p.product
)
SELECT date, product, price_before, price_after,
       100.0 * (price_after / price_before - 1) AS change_pct
FROM windows
WHERE days_before >= 7 AND days_after >= 4;

CREATE INDEX price_change_dates ON price_changes (date, product);
