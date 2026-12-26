-- Which days count as a "shock"?
-- A shock starts on a day with many landslides and floods in the districts that the
-- main roads into Kathmandu pass through. Later bad days within two weeks belong to the
-- same shock, so one long storm is not counted several times.

DROP TABLE IF EXISTS bad_days;
CREATE TABLE bad_days AS
SELECT i.date, COUNT(*) AS incidents
FROM incidents i
JOIN route_districts r ON r.district = i.district
WHERE i.date BETWEEN (SELECT MIN(date) FROM prices) AND (SELECT MAX(date) FROM prices)
GROUP BY i.date
HAVING COUNT(*) >= (SELECT min_incidents FROM settings);

DROP TABLE IF EXISTS shocks;
CREATE TABLE shocks AS
WITH RECURSIVE starts(date) AS (
    SELECT MIN(date) FROM bad_days
    UNION ALL
    SELECT (SELECT MIN(b.date) FROM bad_days b WHERE b.date > DATE(starts.date, '+14 days'))
    FROM starts
    WHERE starts.date IS NOT NULL
)
SELECT s.date AS shock_date, b.incidents AS incidents_on_first_day
FROM starts s
JOIN bad_days b ON b.date = s.date;
