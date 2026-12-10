-- The same rate across the whole organisation.
WITH weeks AS (SELECT range AS week FROM range(1, $last_week + 1)),
active AS (SELECT DISTINCT user_id, week FROM activity)
SELECT
    w.week,
    COUNT(DISTINCT u.user_id) AS licensed,
    COUNT(DISTINCT a.user_id) AS active,
    ROUND(COUNT(DISTINCT a.user_id) / COUNT(DISTINCT u.user_id), 3) AS rate
FROM weeks w
JOIN users u ON u.licensed_week <= w.week
LEFT JOIN active a ON a.user_id = u.user_id AND a.week = w.week
GROUP BY ALL
ORDER BY w.week;
