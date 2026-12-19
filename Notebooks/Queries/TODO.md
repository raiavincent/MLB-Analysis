# TODO: convert these queries from BigQuery to DuckDB

These were written for the old BigQuery setup (`valuesheet.MLB.*`). The data now
lives in one DuckDB table, `statcast`, in `mlb.duckdb` (or MotherDuck's `mlb`
database when `MOTHERDUCK_TOKEN` is set; connect with `mlbdb.connect()`).

## Changes every file needs

- [ ] Replace table names. There is one table now: `statcast`.
  - `valuesheet.MLB.statcast` -> `statcast`
  - `pitching_view`, `hitting_data`, `game_data` -> `statcast` (all the columns are in it)
  - `pitch_ref` -> not needed, `statcast` has `pitch_name`
  - `player_ids` -> see "Player names" below
  - Drop the backticks around table names.
- [ ] `CREATE TEMP FUNCTION getYear(...)` -> just use `year(game_date)`.
  https://duckdb.org/docs/stable/sql/functions/date
- [ ] `CREATE TEMP FUNCTION decround(...)` -> `CREATE TEMP MACRO decround(x) AS round(x, 2);`
  or just call `round(x, 2)`.
  https://duckdb.org/docs/stable/sql/statements/create_macro
- [ ] `DECLARE seam4 STRING DEFAULT 'FF';` -> `SET VARIABLE seam4 = 'FF';` and use
  `getvariable('seam4')` in the query (or just write `'FF'` inline).
  https://duckdb.org/docs/stable/sql/statements/set
- [ ] Types: `INT64` -> `BIGINT`, `FLOAT64` -> `DOUBLE`, `STRING` -> `VARCHAR`.
  https://duckdb.org/docs/stable/sql/data_types/overview
- [ ] `FORMAT("%'d", COUNT(*))` -> `format('{:,}', count(*))` (gives 1,234,567).
  https://duckdb.org/docs/stable/sql/functions/text
- [ ] Double-quoted strings like `"Aroldis Chapman"` -> single quotes `'Aroldis Chapman'`.
  In DuckDB, double quotes mean a column name.
- [ ] Decide whether to filter `game_type`: 'R' regular season, 'S' spring training,
  'F'/'D'/'L'/'W' postseason rounds. Right now everything is mixed together.

## Bugs to fix (these were wrong in BigQuery too)

- [ ] `pitch_id = CONCAT(game_pk, at_bat_number, pitch_number)` is not unique: with no
  separator, at-bat 11 pitch 2 and at-bat 1 pitch 12 give the same id. 548 pitches
  collide in the current data. Join on the three columns instead:
  `ON a.game_pk = b.game_pk AND a.at_bat_number = b.at_bat_number AND a.pitch_number = b.pitch_number`
  (or build the id with a separator: `concat_ws('-', game_pk, at_bat_number, pitch_number)`).
  The same issue applies to `at_bat_id` and `inning_id`.
- [ ] Player names: `playerIDMapping.csv` is out of date and is missing 587 of 869
  pitchers and 418 of 663 batters from 2026.
  - Pitcher names: `statcast.player_name` already has them ("Last, First"), so the
    Chapman filter becomes `player_name = 'Chapman, Aroldis'`.
  - Batter/fielder names: build a fresh lookup table with pybaseball's
    `playerid_reverse_lookup(ids, key_type='mlbam')` and save it to DuckDB.
  - Reading a CSV in DuckDB, if you need it: https://duckdb.org/docs/stable/data/csv/overview

## Per file

- [ ] `15FastestPitches.sql`: table names, `getYear`.
- [ ] `chapmanPitches.sql`: table names, `getYear`, double quotes, `pitch_id` join,
  pitcher name -> `player_name = 'Chapman, Aroldis'`.
- [ ] `chapmanPitchesNoFF.sql`: same as above, plus `DECLARE` -> `SET VARIABLE`.
- [ ] `deadliestPitches.sql`: table names, `FORMAT`, `pitch_id` join. The count is
  labelled `outs` but only counts strikeouts; rename it or widen the filter.
- [ ] `field_data_view.sql`: table names, `pitch_id`/`at_bat_id`/`inning_id`, player names.
- [ ] `game_data_view.sql`: just the table name.
- [ ] `hitting_data_view.sql`: table names, ids, batter names.
- [ ] `pitchSpeedXZ.sql`: table names, `pitch_id` join.
- [ ] `pitch_data_view.sql`: two missing commas: `at_bat_number pitch_number`
  (renames the column by accident) and `plate_z` before `CONCAT`. Also table names, ids.
- [ ] `pitch_ref_view.sql`: probably delete; `statcast` has `pitch_name`.
- [ ] `rbiSources.sql`: table name, `decround` -> macro or `round`.
- [ ] `runsbyinning.sql`: table name, `decround`. (The trailing comma before `FROM` is fine in DuckDB.)
- [ ] `zones.sql`: identical to `pitchSpeedXZ.sql`. Rewrite or delete.

## Useful while converting

- Views (to replace `pitching_view` etc. if you want to keep them):
  https://duckdb.org/docs/stable/sql/statements/create_view
- DuckDB's shortcuts (`GROUP BY ALL`, `SELECT * EXCLUDE (...)`, trailing commas, ...):
  https://duckdb.org/docs/stable/sql/dialect/friendly_sql
- New columns since you last worked on this: `bat_speed`, `swing_length`,
  `attack_angle`, `arm_angle`. Run `DESCRIBE statcast;` to see all 119.
