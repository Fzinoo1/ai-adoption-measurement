-- Self-reported minutes saved a week, from the pulse survey, among people who used the
-- assistant in the four weeks before it. Quartiles, not the mean: a few large claims would
-- drag a mean up.
WITH recent AS (SELECT DISTINCT user_id FROM activity WHERE week BETWEEN $survey_week - 3 AND $survey_week),
r AS (SELECT s.* FROM survey s JOIN recent USING (user_id))
SELECT
    (SELECT COUNT(*) FROM survey) AS responses,
    (SELECT COUNT(*) FROM users) AS licensed,
    COUNT(*) AS recent_user_responses,
    QUANTILE_CONT(minutes_saved_per_week, 0.25) AS p25_minutes,
    MEDIAN(minutes_saved_per_week) AS median_minutes,
    QUANTILE_CONT(minutes_saved_per_week, 0.75) AS p75_minutes,
    ROUND(AVG(satisfaction), 2) AS mean_satisfaction
FROM r;
