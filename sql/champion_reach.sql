-- Is the champions network reaching people? In the target department, the share of
-- colleagues (champions themselves excluded) who attended a training session a champion led.
SELECT
    COUNT(*) AS colleagues,
    COUNT(*) FILTER (WHERE champion_led_training = 1) AS reached,
    ROUND(COUNT(*) FILTER (WHERE champion_led_training = 1) / COUNT(*), 3) AS reach
FROM users
WHERE department = $department AND champion_from_week IS NULL;
