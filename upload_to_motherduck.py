# One-time copy of the local mlb.duckdb to the 'mlb' database on MotherDuck.
# Needs MOTHERDUCK_TOKEN set in the environment. Refuses to run if the
# MotherDuck database already has tables, so it can't overwrite anything.

import os
import sys

import duckdb

import mlbdb

if not mlbdb.using_motherduck():
    sys.exit('Set MOTHERDUCK_TOKEN first (setx MOTHERDUCK_TOKEN "...", then open a new terminal).')

if not os.path.exists(mlbdb.LOCAL_PATH):
    sys.exit(f'No local database at {mlbdb.LOCAL_PATH}.')

con = duckdb.connect(f"md:?motherduck_token={os.environ['MOTHERDUCK_TOKEN']}")
exists = con.execute(
    'SELECT count(*) FROM md_information_schema.databases WHERE name = ?', [mlbdb.MD_DATABASE]
).fetchone()[0]
if exists:
    tables = con.execute(
        'SELECT count(*) FROM duckdb_tables() WHERE database_name = ?', [mlbdb.MD_DATABASE]
    ).fetchone()[0]
    if tables:
        sys.exit(f'MotherDuck database "{mlbdb.MD_DATABASE}" already has {tables} table(s); not overwriting.')
    con.execute(f'DROP DATABASE {mlbdb.MD_DATABASE}')

print(f'Uploading {mlbdb.LOCAL_PATH} ({os.path.getsize(mlbdb.LOCAL_PATH) / 1e9:.1f} GB). This can take a while.')
con.execute(f"CREATE DATABASE {mlbdb.MD_DATABASE} FROM '{mlbdb.LOCAL_PATH}'")

for name, rows in con.execute(
    f'SELECT table_name, estimated_size FROM duckdb_tables() WHERE database_name = ?',
    [mlbdb.MD_DATABASE],
).fetchall():
    print(f'  {name}: ~{rows:,} rows')
print('Done.')
