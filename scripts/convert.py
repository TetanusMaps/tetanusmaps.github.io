#!/usr/bin/env python3
"""Turn Player Ranks' oxide/data/PlayerRanks.json into the PUBLIC leaderboard JSON.

Writes (under --out, default ./data):
  this-wipe.json   current Player Ranks data (this wipe)
  all-time.json    archived wipe snapshots (data/archive/*.json) + current data
  avatars.json     Steam avatar URL cache (only filled when STEAM_API_KEY is set)

Only a whitelist of numeric stats plus Steam ID + display name is ever written.
IPs, last-login dates, online status, clan, opt-out data and everything else in
the raw file are dropped. Admins, OptOut players and the excluded IDs are removed.

Usage:
  convert.py --input PlayerRanks.json --mtime 2026-12-05T22:40:00Z
  convert.py --input PlayerRanks.json --mtime ... --archive-label 2027-01-07   (wipe day)
  convert.py            (no input: rebuild from archives only / empty seed)
"""
import argparse, glob, hashlib, json, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone

# Never shown on the leaderboard (Daniel / LOCUTUS). Extra IDs: env EXCLUDE_IDS=id1,id2
EXCLUDE_IDS = {"76561198040633460"}

# Whitelisted counters copied from Player Ranks (everything else is dropped).
STATS = [
    "PVPKills", "Deaths", "HeadShots", "SleepersKilled", "Suicides",
    "NPCKills", "PVEKills", "HeliKills", "APCKills",
    "ResourcesGathered", "PlantsGathered", "FishCaught", "BarrelsDestroyed",
    "BulletsFired", "ArrowsFired",
    "ExplosivesThrown", "RocketsLaunched", "MLRSFired",
    "StructuresBuilt", "StructuresUpgraded", "ItemsDeployed", "EntitiesRepaired",
    "ItemsCrafted", "StructuresDemolished",
    "WeaponTrapsDestroyed",
]

# Leaderboard categories. score = max(0, sum(weight * stat)).
# A category tab is hidden on the site when nobody has a score > 0 in it.
CATEGORIES = [
    {"id": "pvp", "label": "PvP",
     "weights": {"PVPKills": 10, "HeadShots": 5, "Deaths": -2},
     "desc": "Score = 10 x kills + 5 x headshots - 2 x deaths (never below 0).",
     "columns": [["PVPKills", "Kills"], ["Deaths", "Deaths"], ["KD", "K/D"], ["HeadShots", "Headshots"]]},
    {"id": "resources", "label": "Resources",
     "weights": {"ResourcesGathered": 1, "PlantsGathered": 5, "FishCaught": 25},
     "desc": "Score = resources gathered + 5 x plants gathered + 25 x fish caught.",
     "columns": [["ResourcesGathered", "Resources"], ["PlantsGathered", "Plants"], ["FishCaught", "Fish"], ["BarrelsDestroyed", "Barrels"]]},
    {"id": "weapons", "label": "Weapons",
     "weights": {"BulletsFired": 1, "ArrowsFired": 2},
     "desc": "Score = bullets fired + 2 x arrows fired.",
     "columns": [["BulletsFired", "Bullets"], ["ArrowsFired", "Arrows"], ["PVPKills", "Kills"], ["HeadShots", "Headshots"]]},
    {"id": "npc", "label": "NPC Kills",
     "weights": {"NPCKills": 5, "PVEKills": 2, "HeliKills": 50, "APCKills": 50},
     "desc": "Score = 5 x NPC kills + 2 x animal kills + 50 x helicopter kills + 50 x Bradley kills.",
     "columns": [["NPCKills", "NPC kills"], ["PVEKills", "Animals"], ["HeliKills", "Heli"], ["APCKills", "Bradley"]]},
    {"id": "building", "label": "Building",
     "weights": {"StructuresBuilt": 1, "StructuresUpgraded": 2, "ItemsDeployed": 1, "EntitiesRepaired": 1},
     "desc": "Score = structures built + 2 x upgrades + items deployed + entities repaired.",
     "columns": [["StructuresBuilt", "Built"], ["StructuresUpgraded", "Upgraded"], ["ItemsDeployed", "Deployed"], ["EntitiesRepaired", "Repaired"]]},
    {"id": "traps", "label": "Traps",
     "weights": {"WeaponTrapsDestroyed": 10},
     "desc": "Score = 10 x turrets and shotgun traps destroyed.",
     "columns": [["WeaponTrapsDestroyed", "Traps destroyed"]]},
    {"id": "raiding", "label": "Raiding",
     "weights": {"ExplosivesThrown": 10, "RocketsLaunched": 15, "MLRSFired": 10},
     "desc": "Score = 10 x explosives thrown + 15 x rockets launched + 10 x MLRS rockets fired.",
     "columns": [["ExplosivesThrown", "Explosives"], ["RocketsLaunched", "Rockets"], ["MLRSFired", "MLRS"], ["StructuresDemolished", "Demolished"]]},
]

AVATAR_REFRESH_SECONDS = 7 * 24 * 3600


def to_int(v):
    try:
        return max(0, int(float(v)))
    except (TypeError, ValueError):
        return 0


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def clean_name(n, sid):
    n = (n or "").strip()
    n = "".join(ch for ch in n if ch.isprintable())[:40]
    return n or sid


def read_players(path, exclude):
    """PlayerRanks.json -> {steamid: {"name":..., "s": {stat: int}}} (public whitelist only)."""
    with open(path, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)
    data = raw.get("PlayerRankData")
    if not isinstance(data, dict):
        raise SystemExit("Input does not look like PlayerRanks.json (no PlayerRankData).")
    out = {}
    for key, p in data.items():
        if not isinstance(p, dict):
            continue
        sid = str(p.get("UserID") or key)
        if not (sid.isdigit() and len(sid) == 17):
            continue
        if sid in exclude or p.get("Admin") or p.get("OptOut"):
            continue
        s = {k: to_int(p.get(k)) for k in STATS}
        if not any(s.values()):
            continue
        out[sid] = {"name": clean_name(p.get("Name"), sid), "s": s}
    return out


def fingerprint(players):
    blob = json.dumps({k: v["s"] for k, v in sorted(players.items())}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


def load_archives(folder):
    archives = []
    for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
        try:
            with open(p, "r", encoding="utf-8") as f:
                a = json.load(f)
            if isinstance(a.get("players"), dict):
                archives.append(a)
        except Exception as e:  # keep going; a broken archive must not kill the update
            print(f"::warning::Skipping unreadable archive {os.path.basename(p)}: {e}")
    return archives


def merge(player_maps):
    merged = {}
    for pm in player_maps:
        for sid, p in pm.items():
            m = merged.setdefault(sid, {"name": p["name"], "s": {k: 0 for k in STATS}})
            m["name"] = p["name"]  # later snapshots win (maps are ordered oldest -> newest)
            for k in STATS:
                m["s"][k] += p["s"].get(k, 0)
    return merged


def build_rows(players, avatars):
    rows = []
    for sid, p in sorted(players.items()):
        s = dict(p["s"])
        s["KD"] = round(s["PVPKills"] / s["Deaths"], 2) if s["Deaths"] else float(s["PVPKills"])
        score = {c["id"]: max(0, sum(w * s[k] for k, w in c["weights"].items())) for c in CATEGORIES}
        rows.append({"id": sid, "name": p["name"], "avatar": avatars.get(sid, {}).get("u"), "s": s, "score": score})
    return rows


def cats_meta():
    return [{"id": c["id"], "label": c["label"], "desc": c["desc"], "columns": c["columns"]} for c in CATEGORIES]


def refresh_avatars(path, ids):
    try:
        with open(path, "r", encoding="utf-8") as f:
            cache = json.load(f)
    except Exception:
        cache = {}
    key = os.environ.get("STEAM_API_KEY", "").strip()
    if not key:
        return cache
    now = int(time.time())
    need = [i for i in ids if i not in cache or now - cache[i].get("t", 0) > AVATAR_REFRESH_SECONDS]
    for i in range(0, len(need), 100):
        chunk = need[i:i + 100]
        url = ("https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/?"
               + urllib.parse.urlencode({"key": key, "steamids": ",".join(chunk)}))
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                resp = json.load(r)
            for pl in resp.get("response", {}).get("players", []):
                cache[pl["steamid"]] = {"u": pl.get("avatarmedium") or pl.get("avatar"), "t": now}
        except Exception:
            print("::warning::Steam avatar lookup failed (continuing with cached/default avatars).")
            break
    return cache


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def total_activity(players):
    return sum(sum(p["s"].values()) for p in players.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", help="PlayerRanks.json pulled from the server")
    ap.add_argument("--mtime", help="ISO time the plugin last saved the file (server file mtime)")
    ap.add_argument("--out", default="data")
    ap.add_argument("--archive-label", help="wipe day: also store a sanitized snapshot as archive/<label>.json")
    a = ap.parse_args()

    os.makedirs(os.path.join(a.out, "archive"), exist_ok=True)
    exclude = set(EXCLUDE_IDS) | {x.strip() for x in os.environ.get("EXCLUDE_IDS", "").split(",") if x.strip()}
    archives = load_archives(os.path.join(a.out, "archive"))

    current, updated = {}, None
    if a.input:
        current = read_players(a.input, exclude)
        updated = a.mtime or now_iso()
    this_path = os.path.join(a.out, "this-wipe.json")

    # Wipe safety net: totals collapsing means the plugin data was wiped without an archive run.
    if a.input and os.path.exists(this_path):
        try:
            with open(this_path, "r", encoding="utf-8") as f:
                prev = json.load(f)
            prev_total = sum(sum(v for k, v in r["s"].items() if k in STATS) for r in prev.get("players", []))
            if prev_total > 500 and total_activity(current) < prev_total * 0.5:
                print("::warning::Player Ranks totals dropped a lot since the last update. If the data was wiped "
                      "without the wipe-day archive step, restore data/this-wipe.json from git history "
                      "and add it to data/archive/ (see docs/WIPE-DAY.md).")
        except Exception:
            pass

    if a.archive_label:
        if not a.input:
            raise SystemExit("--archive-label needs --input")
        label = "".join(ch for ch in a.archive_label if ch.isalnum() or ch in "-_")[:40]
        snap = {"label": label, "archived": now_iso(), "source_mtime": updated,
                "fingerprint": fingerprint(current), "players": current}
        write_json(os.path.join(a.out, "archive", f"{label}.json"), snap)
        archives = load_archives(os.path.join(a.out, "archive"))
        print(f"Archived {len(current)} players as archive/{label}.json")

    # If the live file is byte-for-byte the stats we already archived (archived, not yet wiped),
    # don't count it twice in all-time.
    archived_prints = {x.get("fingerprint") for x in archives}
    cur_fp = fingerprint(current) if current else None
    current_for_all = {} if cur_fp in archived_prints else current

    ids = set(current) | {sid for x in archives for sid in x["players"]}
    avatars = refresh_avatars(os.path.join(a.out, "avatars.json"), sorted(ids))
    write_json(os.path.join(a.out, "avatars.json"), {k: avatars[k] for k in sorted(avatars) if k in ids})

    cats = cats_meta()
    write_json(this_path, {"period": "this-wipe", "updated": updated, "categories": cats,
                           "players": build_rows(current, avatars)})
    all_players = merge([x["players"] for x in archives] + [current_for_all])
    write_json(os.path.join(a.out, "all-time.json"),
               {"period": "all-time", "updated": updated, "wipes_archived": len(archives),
                "categories": cats, "players": build_rows(all_players, avatars)})
    print(f"Wrote this-wipe ({len(current)} players), all-time ({len(all_players)} players, {len(archives)} archived wipes).")


if __name__ == "__main__":
    main()
