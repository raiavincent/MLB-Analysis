# Shared database connection for the MLB scripts.
#
# If MOTHERDUCK_TOKEN is set, connects to the 'mlb' database on MotherDuck.
# Otherwise uses the local mlb.duckdb file in the repo folder.
# The token is read from the environment only: never put it in a file here.

import os

import duckdb

LOCAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mlb.duckdb')
MD_DATABASE = 'mlb'


def using_motherduck():
    return bool(os.environ.get('MOTHERDUCK_TOKEN'))


def connect():
    if not using_motherduck():
        return duckdb.connect(LOCAL_PATH)

    token = os.environ['MOTHERDUCK_TOKEN']
    con = duckdb.connect(f'md:?motherduck_token={token}')
    con.execute(f'CREATE DATABASE IF NOT EXISTS {MD_DATABASE}')
    con.execute(f'USE {MD_DATABASE}')
    return con


def describe():
    return f'MotherDuck database "{MD_DATABASE}"' if using_motherduck() else LOCAL_PATH
