# TODO: setup

Query conversion has its own list: `Notebooks/Queries/TODO.md`.

## Hetzner server (bots-vps: Ubuntu 24.04, 2 CPUs, 3.7 GB RAM, 28 GB free)

The server is the main home for the data and the daily pull.

Done:
- Repo cloned to `~/MLB-Analysis`, Python env set up with `uv`.
- `mlb.duckdb` copied from the PC (checksum matched). The server copy is now the
  main one; the PC copy (through 2026-10-28) is a backup.
- Cron runs the daily pull at 11:00 UTC, March-November, logging to `~/mlb-pull.log`.
- "Pull Statcast" GitHub Action disabled (not deleted).
- Claude Code runs in tmux session `mlb` with Remote Control (MLB-Analysis-server).
- SSH keys for PC, iPad and iPhone (Termius) added.

To do:
- [ ] March: check `~/mlb-pull.log` after the first game day to confirm cron works.
- [ ] Reboot: Remote Control stays down after a restart until the tmux session is
      started again. Automate it (systemd unit or `@reboot` cron) or note the command.
- [ ] Watch memory: the Discord bots share this box. Big backfills could slow them;
      daily pulls are small.
- [ ] Backups: the database lives in one place. Set up a weekly copy (Hetzner
      snapshot, a copy to the PC, or MotherDuck below).

## MotherDuck (optional now)

Account exists, `MOTHERDUCK_TOKEN` is a GitHub repo secret, and `mlbdb.py` uses
MotherDuck when the token is set. Only needed if Power BI or other tools need
a hosted copy, or as the backup.

- [ ] Set `MOTHERDUCK_TOKEN` where the upload runs (server or PC).
- [ ] Upload once: `python upload_to_motherduck.py` (about 1.5 GB).
- [ ] Check the row count matches the server copy.

## Security

- [ ] Rotate any Google Cloud keys that were in `mycreds.txt`. It's removed and
      gitignored, but still in git history (Oct 2021 commit).
