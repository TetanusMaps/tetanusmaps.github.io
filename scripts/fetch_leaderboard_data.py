#!/usr/bin/env python3
"""STAGED CHANGE (not deployed). Read-only SFTP pull of the leaderboard source files.

Always fetches PlayerRanks.json, exactly like the current scripts/fetch_playerranks.py.
Optionally ALSO fetches, only when asked with --also, these exact file names and nothing else:
  RaidEventLog.json        Raid Tracker event log (oxide/data/RaidTracker/RaidEventLog.json): C4 + walls
  TetanusFunStats.json     staged plugin data (oxide/data/TetanusFunStats.json): human meat eaten
player.blueprints* and player.*.db can never be fetched: the allow-list is exact names only.
The connection is used only to stat and get files. Nothing is written or deleted on the server.

Env: SFTP_HOST, SFTP_PORT, SFTP_USER, SFTP_PASSWORD, SFTP_REMOTE_PATH (optional), SFTP_HOSTKEY_SHA256 (optional)
Usage:
  fetch_leaderboard_data.py --out PlayerRanks.json
  fetch_leaderboard_data.py --out PlayerRanks.json --also raidlog=RaidEventLog.json --also funstats=TetanusFunStats.json
Optional files that are missing on the server are skipped with a warning (the board still builds).
"""
import argparse, base64, hashlib, json, os, posixpath, sys
from datetime import datetime, timezone

import paramiko

ALLOWED_NAME = "PlayerRanks.json"
# extra name -> (default remote path, top-level key that must exist)
OPTIONAL = {
    "RaidEventLog.json": ("oxide/data/RaidTracker/RaidEventLog.json", None),
    "TetanusFunStats.json": ("oxide/data/TetanusFunStats.json", "HumanMeatEaten"),
}


def is_allowed_path(path, name):
    return posixpath.basename(path) == name and ".." not in path.split("/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="where to write PlayerRanks.json")
    ap.add_argument("--also", action="append", default=[], metavar="LABEL=FILENAME",
                    help="optional extra file, e.g. funstats=TetanusFunStats.json")
    a = ap.parse_args()

    extras = []
    for spec in a.also:
        label, _, name = spec.partition("=")
        if name not in OPTIONAL or not label.isalnum():
            sys.exit(f"Refusing: {spec!r} is not an allowed optional file ({', '.join(OPTIONAL)}).")
        extras.append((label, name))

    missing = [k for k in ("SFTP_HOST", "SFTP_USER", "SFTP_PASSWORD") if not os.environ.get(k)]
    if missing:
        sys.exit("Missing required secret(s): " + ", ".join(missing))
    remote = os.environ.get("SFTP_REMOTE_PATH", "").strip() or "oxide/data/PlayerRanks.json"
    if not is_allowed_path(remote, ALLOWED_NAME):
        sys.exit("Refusing: this job may only fetch PlayerRanks.json as the main file.")
    port = int(os.environ.get("SFTP_PORT", "").strip() or 22)
    outdir = os.path.dirname(os.path.abspath(a.out))

    transport = paramiko.Transport((os.environ["SFTP_HOST"].strip(), port))
    transport.banner_timeout = 30
    try:
        transport.connect(username=os.environ["SFTP_USER"].strip(), password=os.environ["SFTP_PASSWORD"])
        pin = os.environ.get("SFTP_HOSTKEY_SHA256", "").strip()
        if pin:
            fp = base64.b64encode(hashlib.sha256(transport.get_remote_server_key().asbytes()).digest()).decode().rstrip("=")
            if fp != pin.replace("SHA256:", "").rstrip("="):
                sys.exit("SFTP host key does not match SFTP_HOSTKEY_SHA256 - aborting.")
        sftp = paramiko.SFTPClient.from_transport(transport)

        st = sftp.stat(remote)
        sftp.get(remote, a.out)
        d = json.load(open(a.out, encoding="utf-8-sig"))
        if "PlayerRankData" not in d:
            sys.exit("Downloaded file is not a PlayerRanks data file.")
        mtime = datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        open(a.out + ".mtime", "w").write(mtime)
        print(f"Fetched PlayerRanks.json ({st.st_size} bytes), saved by the plugin at {mtime}.")

        for label, name in extras:
            path, key = OPTIONAL[name]
            # The SFTP login lands above the server folder; follow wherever PlayerRanks.json lives.
            base = posixpath.dirname(remote)            # .../oxide/data
            oxide_dir = posixpath.dirname(base)         # .../oxide
            tail = path.split("oxide/", 1)[1]           # data/... or data/RaidTracker/...
            path = posixpath.join(oxide_dir, tail) if oxide_dir else "oxide/" + tail
            dest = os.path.join(outdir, f"{label}.json")
            try:
                sftp.stat(path)
                sftp.get(path, dest)
                j = json.load(open(dest, encoding="utf-8-sig"))
                if key and not (isinstance(j, dict) and key in j):
                    raise ValueError(f"{name} has no {key}")
                if name == "RaidEventLog.json" and not isinstance(j, list):
                    raise ValueError("RaidEventLog.json is not a list")
                print(f"Fetched {name}.")
            except (IOError, ValueError) as e:
                if os.path.exists(dest):
                    os.remove(dest)
                print(f"::warning::Optional {name} not fetched ({e}); continuing without it.")
        sftp.close()
    finally:
        transport.close()


if __name__ == "__main__":
    main()
