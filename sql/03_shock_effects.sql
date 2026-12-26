-- Prices also move with the seasons, so a rise after a shock proves nothing by itself.
-- Each shock is compared with calm days from the same time of year (within 45 days, any
-- year). "Extra" is the change after the shock minus the usual change for that season.

DROP TABLE IF EXISTS calm_days;
CREATE TABLE calm_days AS
SELECT DISTINCT c.date
FROM price_changes c
WHERE NOT EXISTS (
    SELECT 1 FROM bad_days b
    WHERE b.date BETWEEN DATE(c.date, '-14 days') AND DATE(c.date, '+14 days')
);

DROP TABLE IF EXISTS season_matches;
CREATE TABLE season_matches AS
SELECT s.shock_date, c.date AS calm_date
FROM shocks s
JOIN calm_days c
  ON MIN(ABS(STRFTIME('%j', s.shock_date) - STRFTIME('%j', c.date)),
         365 - ABS(STRFTIME('%j', s.shock_date) - STRFTIME('%j', c.date))) <= 45;

DROP TABLE IF EXISTS shock_effects;
CREATE TABLE shock_effects AS
WITH usual AS (
    SELECT m.shock_date, c.product, AVG(c.change_pct) AS usual_change_pct
    FROM season_matches m
    JOIN price_changes c ON c.date = m.calm_date
    GROUP BY m.shock_date, c.product
)
SELECT s.shock_date, c.product, c.price_before, c.price_after, c.change_pct,
       u.usual_change_pct, c.change_pct - u.usual_change_pct AS extra_pct
FROM shocks s
JOIN price_changes c ON c.date = s.shock_date
JOIN usual u ON u.shock_date = s.shock_date AND u.product = c.product;
