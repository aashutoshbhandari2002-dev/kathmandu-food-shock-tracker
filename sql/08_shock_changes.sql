-- Every vegetable after every shock, for the dashboard and for Power BI.
SELECT
    e.shock_date,
    v.label AS vegetable,
    v.keeps,
    ROUND(e.price_before, 1) AS price_before,
    ROUND(e.price_after, 1) AS price_after,
    ROUND(e.change_pct, 1) AS change_pct,
    ROUND(e.usual_change_pct, 1) AS usual_change_pct,
    ROUND(e.extra_pct, 1) AS extra_pct
FROM shock_effects e
JOIN vegetables v ON v.product = e.product
ORDER BY e.shock_date, v.label;
