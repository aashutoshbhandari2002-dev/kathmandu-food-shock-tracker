-- Do vegetables that spoil quickly react more than ones that can be stored?
SELECT
    v.keeps,
    COUNT(DISTINCT v.product) AS vegetables,
    ROUND(AVG(e.change_pct), 1) AS avg_change_pct,
    ROUND(AVG(e.usual_change_pct), 1) AS avg_usual_change_pct,
    ROUND(AVG(e.extra_pct), 1) AS avg_extra_pct
FROM shock_effects e
JOIN vegetables v ON v.product = e.product
GROUP BY v.keeps
ORDER BY avg_extra_pct DESC;
