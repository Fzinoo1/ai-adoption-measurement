-- Adoption metrics. Each query has a name that build.py and the tests use.
-- A "regular user" in a week is someone active on 2 or more days that week.
-- Pilot teams are Finance and Compliance, trained in weeks 5 and 6.

-- name: weekly_rate_by_group
SELECT uw.week_no,
       CASE WHEN u.team IN ('Finance', 'Compliance') THEN 'Pilot teams' ELSE 'Other teams' END AS grp,
       COUNT(*) AS users,
       SUM(CASE WHEN uw.active_days >= 2 THEN 1 ELSE 0 END) AS regular_users,
       ROUND(100.0 * SUM(CASE WHEN uw.active_days >= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS regular_pct
FROM usage_weekly uw
JOIN users u ON u.user_id = uw.user_id
GROUP BY uw.week_no, grp
ORDER BY uw.week_no, grp DESC;

-- name: final_week_rate_by_team
SELECT u.team,
       COUNT(*) AS users,
       SUM(CASE WHEN uw.active_days >= 2 THEN 1 ELSE 0 END) AS regular_users,
       ROUND(100.0 * SUM(CASE WHEN uw.active_days >= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS regular_pct
FROM usage_weekly uw
JOIN users u ON u.user_id = uw.user_id
WHERE uw.week_no = (SELECT MAX(week_no) FROM usage_weekly)
GROUP BY u.team
ORDER BY regular_pct DESC;

-- name: pilot_before_after
-- Baseline is the average of weeks 1 to 4, before any training.
SELECT ROUND(100.0 * SUM(CASE WHEN uw.week_no <= 4 AND uw.active_days >= 2 THEN 1 ELSE 0 END)
             / SUM(CASE WHEN uw.week_no <= 4 THEN 1 ELSE 0 END), 1) AS baseline_pct,
       ROUND(100.0 * SUM(CASE WHEN uw.week_no = 12 AND uw.active_days >= 2 THEN 1 ELSE 0 END)
             / SUM(CASE WHEN uw.week_no = 12 THEN 1 ELSE 0 END), 1) AS week12_pct
FROM usage_weekly uw
JOIN users u ON u.user_id = uw.user_id
WHERE u.team IN ('Finance', 'Compliance');

-- name: retention_week8_to_12
-- Of the people who were regular users in week 8, how many still were in week 12?
SELECT COUNT(*) AS regular_week8,
       SUM(CASE WHEN w12.active_days >= 2 THEN 1 ELSE 0 END) AS still_regular_week12,
       ROUND(100.0 * SUM(CASE WHEN w12.active_days >= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS retained_pct
FROM usage_weekly w8
JOIN usage_weekly w12 ON w12.user_id = w8.user_id AND w12.week_no = 12
WHERE w8.week_no = 8 AND w8.active_days >= 2;

-- name: trained_vs_not_week12
-- Pilot teams only, champions excluded. A comparison, not proof of cause:
-- people who chose to attend may have been keener to begin with.
SELECT CASE WHEN a.user_id IS NULL THEN 'Did not attend' ELSE 'Attended training' END AS grp,
       COUNT(*) AS users,
       ROUND(100.0 * SUM(CASE WHEN uw.active_days >= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS regular_pct
FROM users u
JOIN usage_weekly uw ON uw.user_id = u.user_id AND uw.week_no = 12
LEFT JOIN (SELECT DISTINCT user_id FROM training_attendance) a ON a.user_id = u.user_id
WHERE u.team IN ('Finance', 'Compliance') AND u.is_champion = 0
GROUP BY grp
ORDER BY grp;

-- name: champion_reach
-- Share of non-champion colleagues in the pilot teams who attended a champion-led session.
SELECT COUNT(DISTINCT u.user_id) AS colleagues,
       COUNT(DISTINCT CASE WHEN s.champion_led = 1 THEN a.user_id END) AS reached,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN s.champion_led = 1 THEN a.user_id END)
             / COUNT(DISTINCT u.user_id), 1) AS reach_pct
FROM users u
LEFT JOIN training_attendance a ON a.user_id = u.user_id
LEFT JOIN training_sessions s ON s.session_id = a.session_id
WHERE u.team IN ('Finance', 'Compliance') AND u.is_champion = 0;

-- name: time_saved
-- Self-reported, from the week 12 survey. Median, because a few large answers skew a mean.
-- The weekly estimate applies the median to every regular user, which assumes
-- people who did not answer the survey save about the same as those who did.
WITH ranked AS (
    SELECT minutes_saved_per_week AS m,
           ROW_NUMBER() OVER (ORDER BY minutes_saved_per_week) AS rn,
           COUNT(*) OVER () AS n
    FROM survey_time_saved
),
med AS (
    SELECT AVG(m) AS median_minutes, MAX(n) AS responses
    FROM ranked
    WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
),
reg AS (
    SELECT COUNT(*) AS regular_users FROM usage_weekly WHERE week_no = 12 AND active_days >= 2
)
SELECT med.responses, reg.regular_users,
       ROUND(100.0 * med.responses / reg.regular_users, 1) AS response_pct,
       med.median_minutes,
       ROUND(med.median_minutes * reg.regular_users / 60.0, 1) AS est_hours_per_week
FROM med, reg;
