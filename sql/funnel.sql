-- Adoption funnel at the last week. Each stage is a subset of the one before.
--   licensed       has a licence
--   activated      used it at least once in their first two licensed weeks
--   weekly_active  used it in the last week
--   habitual       used it in at least 3 of the last 4 weeks
WITH active AS (SELECT DISTINCT user_id, week FROM activity),
lic AS (SELECT user_id, licensed_week FROM users WHERE licensed_week <= $last_week),
flags AS (
    SELECT
        l.user_id,
        COUNT(*) FILTER (WHERE a.week BETWEEN l.licensed_week AND l.licensed_week + 1) > 0
            AS activated,
        COUNT(*) FILTER (WHERE a.week = $last_week) > 0 AS weekly_active,
        COUNT(*) FILTER (WHERE a.week BETWEEN $last_week - 3 AND $last_week) >= 3 AS habitual
    FROM lic l
    LEFT JOIN active a ON a.user_id = l.user_id
    GROUP BY l.user_id
)
SELECT stage, users, ROUND(users / (SELECT COUNT(*) FROM lic), 3) AS share_of_licensed
FROM (
    SELECT 1 AS ord, 'Licensed' AS stage, COUNT(*) AS users FROM flags
    UNION ALL SELECT 2, 'Activated', COUNT(*) FILTER (WHERE activated) FROM flags
    UNION ALL SELECT 3, 'Weekly active', COUNT(*) FILTER (WHERE weekly_active) FROM flags
    UNION ALL SELECT 4, 'Habitual', COUNT(*) FILTER (WHERE habitual) FROM flags
)
ORDER BY ord;
