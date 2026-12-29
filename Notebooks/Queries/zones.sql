SELECT
  pitch_name,
  ROUND(AVG(plate_x), 4) AS avg_X,
  ROUND(AVG(plate_z), 4) AS avg_Z,
  ROUND(AVG(release_speed), 4) AS avg_speed
FROM
  statcast
WHERE
  events = 'strikeout'
  AND type IN('S')
  AND pitch_type IS NOT NULL
GROUP BY
  pitch_name
ORDER BY
  avg_speed DESC
