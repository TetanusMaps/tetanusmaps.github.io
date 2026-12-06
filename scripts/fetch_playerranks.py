#!/usr/bin/env python3
"""Read-only SFTP pull of ONE file: oxide/data/PlayerRanks.json.

Only `stat` and a single `get` of that exact file are ever issued - no directory listing,
no wildcard, no other path. The script refuses any remote path that is not named
PlayerRanks.json, so player.blueprints*, player.*.db etc. can never be fetched.

Env: SFTP_HOST, SFTP_PORT, SFTP_USER, SFTP_PASSWORD
     SFTP_REMOTE_PATH   optional, default oxide/data/PlayerRanks.json
     SFTP_HOSTKEY_SHA256 optional, pin the server host key (base64 sha256 fingerprint)
Writes: --out FILE and FILE.mtime (ISO UTC time the plugin last saved the file).
"""
import argparse, base64, hashlib, json, os, posixpath, sys
from datetime import datetime, timezone

import paramiko

ALLOWED_NAME = "PlayerRanks.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    missing = [k for k in ("SFTP_HOST", "SFTP_USER", "SFTP_PASSWORD") if not os.environ.get(k)]
    if missing:
        sys.exit("Missing required secret(s): " + ", ".join(missing))
    remote = os.environ.get("SFTP_REMOTE_PATH", "").strip() or "oxide/data/PlayerRanks.json"
    if posixpath.basename(remote) != ALLOWED_NAME or ".." in remote.split("/"):
        sys.exit("Refusing: this job may only fetch PlayerRanks.json.")
    port = int(os.environ.get("SFTP_PORT", "").strip() or 22)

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
        try:
            st = sftp.stat(remote)
        except IOError:
            sys.exit("PlayerRanks.json was not found at the configured SFTP path "
                     "(set repo variable/secret SFTP_REMOTE_PATH if the file lives elsewhere).")
        with sftp.open(remote, "rb") as rf, open(a.out, "wb") as wf:
            wf.write(rf.read())
        sftp.close()
    finally:
        transport.close()

    with open(a.out, "r", encoding="utf-8-sig") as f:
        d = json.load(f)  # validates it parses
    if "PlayerRankData" not in d:
        sys.exit("Downloaded file is not a PlayerRanks data file.")
    mtime = datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(a.out + ".mtime", "w") as f:
        f.write(mtime)
    print(f"Fetched PlayerRanks.json ({st.st_size} bytes), saved by the plugin at {mtime}.")


if __name__ == "__main__":
    main()
