SELECT
  DISTINCT(pitch_type),
  pitch_name
FROM
  statcast
WHERE
  pitch_type IS NOT NULL