# Wipe-day checklist: leaderboard

The leaderboard reads Player Ranks' `oxide/data/PlayerRanks.json`. "This Wipe" is that file as-is.
"All Time" = every snapshot in `data/archive/` + the current file. So before Player Ranks data is
wiped, the current stats must be archived once.

Do these in order, within a few minutes of each other:

1. **Archive.** GitHub > Actions > "Update leaderboard" > Run workflow, set `archive_label` to the
   wipe date (e.g. `2027-01-07`). Wait for the green check. It pulls the file one last time and
   writes `data/archive/2027-01-07.json` (stats only: Steam ID, name, counters).
2. **Wipe Player Ranks data** (this is the server-side step, done by Daniel/admin, not by the
   workflow): in-game `/pr wipe` as admin, or console `playerranks.wipe`. Or set
   `WipeOnNewMap` to true in `oxide/config/PlayerRanks.json` and reload the plugin.
   Do not touch `player.blueprints*` or any `player.*.db`.
3. **Check.** Within ~15 minutes (or run the workflow again), "This Wipe" starts again from zero
   and "All Time" shows the old wipe plus anything new.

Notes
- If you forget step 1 and the data is wiped, the Action logs a warning when totals collapse. Nothing
  is lost: the previous `data/this-wipe.json` is in git history. Copy that commit's file's players
  into a new `data/archive/<label>.json` (same shape as the other archives) or ask the assistant.
- Running step 1 and then not wiping does NOT double count: an archived file that is identical to
  the live file is skipped in All Time until the live data changes.
- To drop a bad snapshot from All Time, delete its file in `data/archive/`.

# Setup reference

Repo secrets: `SFTP_HOST`, `SFTP_PORT`, `SFTP_USER`, `SFTP_PASSWORD` (Shockbyte panel > Files > SFTP
Connect; the password is the panel password). Optional: `STEAM_API_KEY` (faster batch avatar lookup via GetPlayerSummaries).
Avatars are also fetched from each player's public Steam profile XML, with no key required.
Letter avatars are used when a profile is private or the picture cannot be read.
Optional repo variables (Settings > Secrets and variables > Actions > Variables):
`SFTP_REMOTE_PATH` (default `oxide/data/PlayerRanks.json`), `SFTP_HOSTKEY_SHA256` (pin the host key).
The fetch script can only ever download a file named `PlayerRanks.json`.

# Score formulas

See "How scores work" on the leaderboard page; the weights live in `scripts/convert.py` (`CATEGORIES`).
