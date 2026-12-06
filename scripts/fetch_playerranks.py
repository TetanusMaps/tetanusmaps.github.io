#!/usr/bin/env python3
"""Read-only SFTP pull of ONE file: PlayerRanks.json (the Player Ranks data file).

By default this looks at oxide/data/PlayerRanks.json. If that path is missing, a
bounded read-only search looks for a file of that exact name under an oxide/data
(or carbon/data) folder. No other filename is ever downloaded, so player.blueprints*
and player.*.db cannot be fetched. The connection is used only to stat, listdir
(on a miss), and get that one file. Nothing is written or deleted on the server.

Env: SFTP_HOST, SFTP_PORT, SFTP_USER, SFTP_PASSWORD
     SFTP_REMOTE_PATH   optional, default oxide/data/PlayerRanks.json
     SFTP_HOSTKEY_SHA256 optional, pin the server host key (base64 sha256 fingerprint)
Writes: --out FILE and FILE.mtime (ISO UTC time the plugin last saved the file).
"""
import argparse, base64, hashlib, json, os, posixpath, stat, sys
from datetime import datetime, timezone

import paramiko

ALLOWED_NAME = "PlayerRanks.json"
SKIP_DIRS = {
    ".git", "node_modules", "RustDedicated_Data", "steamapps", "Bundles",
    ".cache", "logs", "Log", "unity_crash", "tmp", "temp",
}
MAX_DIRS = 250


def is_allowed_path(path):
    return posixpath.basename(path) == ALLOWED_NAME and ".." not in path.split("/")


def looks_like_data_file(path):
    n = path.replace("\\", "/").lower()
    return n.endswith("/data/playerranks.json") or n.endswith("/data/playerranks/playerranks.json")


def find_data_files(sftp):
    """Read-only walk. Returns (data_candidates, other PlayerRanks.json paths, root names)."""
    root_names = []
    try:
        for a in sftp.listdir_attr("."):
            kind = "dir" if stat.S_ISDIR(a.st_mode) else "file"
            root_names.append(f"{kind}:{a.filename}")
    except IOError as e:
        root_names.append(f"(could not list root: {e})")

    found = []
    visited = 0
    queue = ["."]
    seen = set()
    while queue and visited < MAX_DIRS:
        path = queue.pop(0)
        if path in seen:
            continue
        seen.add(path)
        visited += 1
        try:
            attrs = sftp.listdir_attr("." if path == "." else path)
        except IOError:
            continue
        for a in attrs:
            name = a.filename
            if name in (".", ".."):
                continue
            full = name if path == "." else posixpath.join(path, name)
            if stat.S_ISDIR(a.st_mode):
                if name not in SKIP_DIRS:
                    queue.append(full)
            elif name == ALLOWED_NAME:
                found.append(full)
    data = [p for p in found if looks_like_data_file(p)]
    other = [p for p in found if p not in data]
    return data, other, root_names, visited


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    missing = [k for k in ("SFTP_HOST", "SFTP_USER", "SFTP_PASSWORD") if not os.environ.get(k)]
    if missing:
        sys.exit("Missing required secret(s): " + ", ".join(missing))
    remote = os.environ.get("SFTP_REMOTE_PATH", "").strip() or "oxide/data/PlayerRanks.json"
    if not is_allowed_path(remote):
        sys.exit("Refusing: this job may only fetch PlayerRanks.json.")
    port = int(os.environ.get("SFTP_PORT", "").strip() or 22)

    transport = paramiko.Transport((os.environ["SFTP_HOST"].strip(), port))
    transport.banner_timeout = 30
    st = None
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
            print(f"No file at {remote}; searching read-only for PlayerRanks.json under a data folder.")
            data, other, root_names, visited = find_data_files(sftp)
            print("SFTP root contains: " + ", ".join(root_names))
            print(f"Search visited {visited} directories.")
            if other:
                print("Other PlayerRanks.json (not used; usually the plugin config): " + "; ".join(other))
            if len(data) == 1:
                remote = data[0]
                print(f"Using {remote}. Set repo variable SFTP_REMOTE_PATH to this path to skip the search.")
                st = sftp.stat(remote)
            elif len(data) > 1:
                sys.exit("Found more than one data file; set SFTP_REMOTE_PATH to one of: " + "; ".join(data))
            else:
                sys.exit("PlayerRanks.json was not found in an oxide/data or carbon/data folder. "
                         "Set repo variable SFTP_REMOTE_PATH if it lives at a known path.")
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
