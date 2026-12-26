-- One row per shock: all vegetables together, and the most common tomato on its own.
-- Shocks with no usable price data stay in the list with empty values.
SELECT
    s.shock_date,
    s.incidents_on_first_day,
    COUNT(e.product) AS vegetables,
    ROUND(AVG(e.change_pct), 1) AS avg_change_pct,
    ROUND(AVG(e.extra_pct), 1) AS avg_extra_pct,
    ROUND(MAX(CASE WHEN e.product = 'Tomato Small(Local)' THEN e.change_pct END), 1)
        AS tomato_change_pct
FROM shocks s
LEFT JOIN shock_effects e ON e.shock_date = s.shock_date
GROUP BY s.shock_date
ORDER BY s.shock_date;
