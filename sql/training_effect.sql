-- Did the intervention change behaviour? Compare people in the target department who were
-- trained with those who were not, in the same weeks: four weeks before (2-5) and four weeks
-- after the ramp-up (10-13). Champions are left out because they behave differently anyway.
-- The untrained group is the comparison: anything that moved both groups (champions in every
-- team, the time of year) shows up in both, and the difference between the changes is what
-- training adds. People were not randomly assigned, so this is evidence, not proof.
WITH active AS (SELECT DISTINCT user_id, week FROM activity),
people AS (
    SELECT user_id, trained_week IS NOT NULL AS trained
    FROM users
    WHERE department = $department AND champion_from_week IS NULL
),
weekly AS (
    SELECT p.trained, w.week, COUNT(a.user_id) AS active, COUNT(*) AS people
    FROM people p
    CROSS JOIN (SELECT range AS week FROM range(2, 14)) w
    LEFT JOIN active a ON a.user_id = p.user_id AND a.week = w.week
    GROUP BY ALL
)
SELECT
    CASE WHEN trained THEN 'Trained' ELSE 'Not trained' END AS grp,
    MAX(people) AS people,
    ROUND(SUM(active) FILTER (WHERE week BETWEEN 2 AND 5)
        / SUM(people) FILTER (WHERE week BETWEEN 2 AND 5), 3) AS before,
    ROUND(SUM(active) FILTER (WHERE week BETWEEN 10 AND 13)
        / SUM(people) FILTER (WHERE week BETWEEN 10 AND 13), 3) AS after
FROM weekly
GROUP BY trained
ORDER BY trained DESC;
