-- Which vegetables react the most? Only those with prices in at least 10 shocks.
SELECT
    RANK() OVER (ORDER BY AVG(e.extra_pct) DESC) AS place,
    v.label AS vegetable,
    v.keeps,
    COUNT(*) AS shocks,
    ROUND(AVG(e.change_pct), 1) AS avg_change_pct,
    ROUND(AVG(e.extra_pct), 1) AS avg_extra_pct,
    ROUND(MAX(e.change_pct), 1) AS biggest_change_pct,
    SUM(e.extra_pct > 0) AS shocks_above_usual
FROM shock_effects e
JOIN vegetables v ON v.product = e.product
GROUP BY v.product
HAVING COUNT(*) >= 10
ORDER BY place;
