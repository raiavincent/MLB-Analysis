SELECT
  pitch_type,
  pitch_name,
  ROUND(AVG(release_speed),2) AS avg_speed,
  FORMAT("%'d",COUNT(*)) AS outs
FROM
  statcast
WHERE
  events = 'strikeout'
  AND type IN('S')
  AND pitch_type IS NOT NULL
GROUP BY
  pitch_type,
  pitch_name
ORDER BY
  COUNT(*) DESC,
  avg_speed DESC
