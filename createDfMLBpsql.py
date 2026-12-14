from sportsipy.mlb.teams import Teams
import os
import pandas as pd
import duckdb
import mlbvars
# import datevars
# import gspread
from datetime import datetime
# import mlbSecrets

# TODO bring in all completed seasons and find a way to bring in new data only

today = datetime.now()

year = today.year

for year in range(2015, year):

print('Running createDfMLB.py')
# Teams() pulls every team's stats in one pass. Building Team(abbr) for each
# team re-scrapes Baseball-Reference ~2x per team and trips its rate limit (HTTP 429).
print('Gathering team statistics.')
teams = Teams(year=year)
league_df = teams.dataframes

# calculate ewp
print('Running EWP calculations.')

league_df['ewp'] = round(((league_df['runs']**mlbvars.exponent)/
((league_df['runs']**mlbvars.exponent)+(league_df['runs_against']**mlbvars.exponent))),2)
league_df['pw'] = league_df['games'] * league_df['ewp']
league_df['pw'] = league_df['pw'].apply(lambda x: round(x, mlbvars.decimals))
league_df['pl'] = league_df['games'] * (1-league_df['ewp'])
league_df['pl'] = league_df['pl'].apply(lambda x: round(x, mlbvars.decimals))
league_df['pw_season'] = mlbvars.gamesInSeason * league_df['ewp']
league_df['pw_season'] = league_df['pw_season'].apply(lambda x: round(x,mlbvars.decimals))
league_df['pl_season'] = mlbvars.gamesInSeason * (1-league_df['ewp'])
league_df['pl_season'] = league_df['pl_season'].apply(lambda x: round(x,mlbvars.decimals))
league_df['ahead/behind'] = league_df['wins'] - league_df['pw']

# calculate differentials
print('Calculating differentials.')

league_df['runs/g'] = league_df['runs']/league_df['games']
league_df['runs_against/g'] = league_df['runs_against']/league_df['games']
league_df['runs/g'] = league_df['runs/g'].apply(lambda x: round(x,2))
league_df['runs_against/g'] = league_df['runs_against/g'].apply(lambda x: round(x,2))
league_df['runs/g_diff'] = league_df['runs/g']-league_df['runs_against/g']
league_df['runs_diff'] = league_df['runs']-league_df['runs_against']

league_df = league_df.reindex(sorted(league_df.columns), axis=1)

dateString = datetime.strftime(datetime.now(), '%Y_%m_%d')

# save to DuckDB: replace the 'season' table with today's standings
print('Writing to DuckDB.')
db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mlb.duckdb')
with duckdb.connect(db_path) as con:
    con.execute('CREATE OR REPLACE TABLE season AS SELECT * FROM league_df')

print('Script complete.')