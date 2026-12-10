-- Depth of use over the last four weeks, per active person-week: how many times they used it
-- and in how many different apps. Rising depth is the sign of a habit, not a trial.
WITH pw AS (
    SELECT a.user_id, u.department, a.week, SUM(a.actions) AS actions, COUNT(DISTINCT a.app) AS apps
    FROM activity a JOIN users u USING (user_id)
    WHERE a.week BETWEEN $last_week - 3 AND $last_week
    GROUP BY ALL
)
SELECT department,
       COUNT(*) AS active_person_weeks,
       MEDIAN(actions) AS median_actions,
       ROUND(AVG(apps), 2) AS mean_apps
FROM pw
GROUP BY department
ORDER BY department;
