# Pulls pitch-level Statcast data into the 'statcast' table.
# Uses MotherDuck when MOTHERDUCK_TOKEN is set, else the local mlb.duckdb
# (see mlbdb.py). First run backfills every season from FIRST_SEASON; later
# runs only add games played since the latest game_date already stored.
#
# --no-backfill: stop instead of backfilling when the table doesn't exist yet
# (used by the scheduled GitHub Action, so it never re-pulls 10+ seasons).

import os
import sys
from datetime import date, timedelta

import pybaseball
from pybaseball import statcast

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import mlbdb  # noqa: E402

TABLE = 'statcast'
FIRST_SEASON = 2015  # first full season of Statcast data


def table_exists(con):
    return con.execute(
        "SELECT count(*) FROM information_schema.tables WHERE table_name = ?", [TABLE]
    ).fetchone()[0] > 0


def latest_stored_date(con):
    """Latest game_date in the table, or None if the table doesn't exist yet."""
    if not table_exists(con):
        return None
    latest = con.execute(f"SELECT max(game_date) FROM {TABLE}").fetchone()[0]
    return latest.date() if hasattr(latest, 'date') else latest


def clean(df):
    # pybaseball returns duplicate column names with a '.1' suffix
    return df.rename(columns={'pitcher.1': 'pitcher_1', 'fielder_2.1': 'fielder_2_1'})


def save(con, df):
    """Append df to the table, creating it (or any new columns) as needed."""
    if not table_exists(con):
        con.execute(f"CREATE TABLE {TABLE} AS SELECT * FROM df")
        return

    # Statcast adds columns over the years (e.g. bat_speed in 2024)
    existing = {row[0] for row in con.execute(f"DESCRIBE {TABLE}").fetchall()}
    incoming = {row[0]: row[1] for row in con.execute("DESCRIBE SELECT * FROM df").fetchall()}
    for col, col_type in incoming.items():
        if col not in existing:
            con.execute(f'ALTER TABLE {TABLE} ADD COLUMN "{col}" {col_type}')

    con.execute(f"INSERT INTO {TABLE} BY NAME SELECT * FROM df")


def pull_data(end=None, allow_backfill=True):
    # Stop at yesterday so today's in-progress games aren't stored half-finished
    end = end or date.today() - timedelta(days=1)

    # cache downloads so a crash mid-pull doesn't lose progress
    pybaseball.cache.enable()

    print(f'Using {mlbdb.describe()}.')
    with mlbdb.connect() as con:
        latest = latest_stored_date(con)
        if latest is None and not allow_backfill:
            sys.exit(f"No '{TABLE}' table found and --no-backfill was given. "
                     'Upload the existing data first (upload_to_motherduck.py).')
        start = latest + timedelta(days=1) if latest else date(FIRST_SEASON, 1, 1)

        if start > end:
            print(f'Already up to date through {latest}.')
            return

        # one season at a time, so each season is saved before the next starts
        for season in range(start.year, end.year + 1):
            chunk_start = max(start, date(season, 1, 1))
            chunk_end = min(end, date(season, 12, 31))
            print(f'Pulling {chunk_start} to {chunk_end}.')

            df = statcast(start_dt=chunk_start.isoformat(), end_dt=chunk_end.isoformat())
            if df is None or df.empty:
                print('  No games in this range.')
                continue

            save(con, clean(df))
            print(f'  Saved {len(df):,} pitches.')

    print('Done.')


if __name__ == '__main__':
    pull_data(allow_backfill='--no-backfill' not in sys.argv)
