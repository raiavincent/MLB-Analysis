-- Temp function to get year

CREATE TEMP FUNCTION getYear(x DATE)
    RETURNS INT64
    AS (EXTRACT(year FROM x));

SELECT
    getYear(game_date) AS year,
    player_name,
    pitch_name,
    release_speed,
    release_spin_rate,
    plate_x,
    plate_z
FROM 
    statcast
ORDER BY
    release_speed DESC
LIMIT 15
