-- Does it stick? Of the people who were habitual users at week 8 (active in at least 3 of
-- weeks 5-8), the share still habitual at the last week (3 of the last 4 weeks).
-- A department can hold its weekly active rate while losing its habitual users, if new
-- triers replace them; this measure catches that.
WITH active AS (SELECT DISTINCT user_id, week FROM activity),
h AS (
    SELECT
        u.user_id,
        u.department,
        COUNT(*) FILTER (WHERE a.week BETWEEN 5 AND 8) >= 3 AS habitual_mid,
        COUNT(*) FILTER (WHERE a.week BETWEEN $last_week - 3 AND $last_week) >= 3 AS habitual_end
    FROM users u
    LEFT JOIN active a USING (user_id)
    GROUP BY u.user_id, u.department
)
SELECT
    COALESCE(department, 'All departments') AS department,
    COUNT(*) FILTER (WHERE habitual_mid) AS habitual_week8,
    COUNT(*) FILTER (WHERE habitual_mid AND habitual_end) AS still_habitual,
    ROUND(COUNT(*) FILTER (WHERE habitual_mid AND habitual_end)
        / NULLIF(COUNT(*) FILTER (WHERE habitual_mid), 0), 3) AS retained
FROM h
GROUP BY ROLLUP (department)
ORDER BY department = 'All departments' DESC NULLS FIRST, department;
