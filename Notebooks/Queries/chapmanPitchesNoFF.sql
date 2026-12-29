-- Declare vars
--  Don't want the 4 seam at a certain point in this query

DECLARE seam4 STRING DEFAULT 'FF';

-- Temp function to get year

CREATE TEMP FUNCTION getYear(x DATE)
    RETURNS INT64
    AS (EXTRACT(year FROM x));

--Get chapman's pitches with year (one row per pitch, so no GROUP BY or pitch_id needed)

WITH pitches AS (SELECT
    getYear(game_date) AS year,
    release_speed AS fastest_pitch,
    pitch_type,
    pitch_name,
    plate_x,
    plate_z
FROM
    statcast
WHERE 
    player_name = 'Chapman, Aroldis'
    AND pitch_type NOT IN (seam4)
),

-- Rank his fastest pitches by pitch

pitchrank AS (SELECT 
    year,
    pitch_type,
    pitch_name,
    fastest_pitch,
    plate_x,
    plate_z,
    RANK() OVER(PARTITION BY pitch_type ORDER BY fastest_pitch DESC) AS Rank
FROM
    pitches
ORDER BY 
    fastest_pitch DESC,
    Rank),

-- Rank his fastest pitches by year

yearrank AS (SELECT
    year,
    fastest_pitch,
    pitch_type,
    pitch_name,
    plate_x,
    plate_z,
    RANK() OVER(PARTITION BY year ORDER BY fastest_pitch DESC) AS rankyear
FROM 
    pitchrank
ORDER BY
    rankyear)

-- Select the best 1 rank pitches by year

SELECT
    year,
    fastest_pitch,
    pitch_name,
    plate_x,
    plate_z
FROM 
    yearrank
WHERE 
    rankyear = 1
ORDER BY 
    fastest_pitch DESC
