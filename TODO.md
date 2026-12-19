# TODO: setup

Query conversion has its own list: `Notebooks/Queries/TODO.md`.

## MotherDuck (hosted copy of the data)

Already done: account created, `MOTHERDUCK_TOKEN` added as a GitHub Actions repo
secret, scripts use MotherDuck automatically when the token is set (`mlbdb.py`),
daily GitHub Action is on main.

- [ ] Set the token on the PC (PowerShell), then restart the Claude app / open a new terminal:
      `setx MOTHERDUCK_TOKEN "paste-token-here"`
- [ ] Upload the local database once (about 1.5 GB, 8.5M pitches):
      `python upload_to_motherduck.py`
- [ ] Check it: row count in MotherDuck should be 8,565,721 (through 2026-10-28).
- [ ] Optional: add `MOTHERDUCK_TOKEN` to the claude.ai/code environment and as a
      Codespaces secret, so cloud sessions can reach the data.
- [ ] Before mid-February: push something, or re-enable the "Pull Statcast" workflow
      in the Actions tab in March. GitHub turns off schedules on public repos after
      60 days with no pushes.
- [ ] March: check the first scheduled run in the Actions tab (Actions -> Pull Statcast).

## Hetzner server (bots-vps: Ubuntu 24.04, 2 CPUs, 3.7 GB RAM, 28 GB free)

Goal: project, data and a Claude Code session on an always-on machine, so the PC can be off.

- [ ] Decide: is the server the main home for the data, or does MotherDuck stay the
      main copy? If the server holds the data, the GitHub Action and MotherDuck
      become optional (keep MotherDuck only if Power BI or other tools need it).
- [ ] Clone the repo on the server: `git clone https://github.com/raiavincent/MLB-Analysis.git`
- [ ] Python setup: `python3 -m venv .venv && .venv/bin/pip install pybaseball duckdb pandas`
- [ ] Copy the database from the PC (about 1.5 GB):
      `scp mlb.duckdb bots-vps:~/MLB-Analysis/`
- [ ] Daily pull with cron during the season (March-November, after games finish), e.g.
      `0 11 * 3-11 * cd ~/MLB-Analysis && .venv/bin/python PbP/pullAllPbPpy.py >> pull.log 2>&1`
      Turn off the GitHub Action if the server does this instead.
- [ ] Install Claude Code on the server, sign in (browser login, do it yourself),
      and run it with Remote Control inside tmux so it stays up after you disconnect.
      Then open it from the iPad.
- [ ] Watch memory: the Discord bots share this box. Big backfills could slow them;
      daily pulls are small.
- [ ] Backups: the database only lives in one place unless MotherDuck or a copy
      elsewhere is kept. Consider a weekly copy (Hetzner snapshot, or keep MotherDuck).
