#!/usr/bin/env python3
"""Build the PUBLIC leaderboard JSON (top 10 per category, anonymous by default).

Inputs (all local files; this script never touches the server):
  --playerranks  PlayerRanks.json  (Player Ranks data file: has "PlayerRankData")
  --raidlog      RaidEventLog.json (Raid Tracker event log; optional, gives walls destroyed + C4)
  --funstats     TetanusFunStats.json (staged plugin data: {"HumanMeatEaten": {"<steamid>": n}}; optional)
  --optin        optin.json        (public list of players who chose to show their Steam name:
                                    [{"steamid":"765...","name":"...","avatar":"https://...steamstatic.com/..."}])
  --archive-dir  folder of normalised snapshots from earlier wipes (for "Last wipe" / "All time")
  --salt         secret text kept in CI. Anonymous aliases are sha256(salt + steamid), so they are stable
                 during a wipe but nobody can reverse them to a Steam ID. Never commit the salt.
Names by default (Daniel, Dec 11 2026: players are opted in by playing and opt out with /lbhide).
Players in the plugin's OptOut list are shown under an anonymous alias "Survivor XXXX".
Output JSON never contains Steam IDs. Names are sanitised and length-capped.
"""
import argparse, glob, hashlib, json, os, re, sys
from datetime import datetime, timezone

# Never on the board, named or anonymous. Owner account + the undercover account. Extra: env EXCLUDE_IDS=a,b
EXCLUDE_IDS = {"76561198040633460", "76561198598166688"}
# Names that must never be shown even if someone opted in (real name of the owner).
NAME_BLOCK = re.compile(r"krumenacker", re.I)
MIN_KILLS_FOR_RATIOS = 10   # K/D and headshot % need this many PvP kills to qualify
TOP_N = 10

COUNTERS = ["PVPKills", "Deaths", "Suicides", "HeadShots", "NPCKills", "PVEKills", "HeliKills", "APCKills",
            "RocketsLaunched", "FishCaught", "WallsDestroyed", "C4Used",
            # funny-category counters (Player Ranks)
            "TimesHealed", "TimesWounded",
            # staged plugin TetanusFunStats
            "HumanMeatEaten"]
MAXED = ["PVPDistance"]  # merged with max(), not sum

CATEGORIES = [
 dict(id="pvp_kills", group="Combat", label="PvP kills", unit="kills", fmt="int", src="Player Ranks"),
 dict(id="kd", group="Combat", label="K/D", unit="K/D", fmt="f2", src="Player Ranks",
      desc=f"PvP kills divided by deaths (suicides excluded). Needs {MIN_KILLS_FOR_RATIOS}+ kills to qualify."),
 dict(id="hs_pct", group="Combat", label="Headshot %", unit="%", fmt="pct", src="Player Ranks",
      desc=f"Headshots divided by PvP kills. Needs {MIN_KILLS_FOR_RATIOS}+ kills to qualify."),
 dict(id="deaths", group="Combat", label="Deaths", unit="deaths", fmt="int", src="Player Ranks"),
 dict(id="longest", group="Combat", label="Longest kill", unit="m", fmt="m", src="Player Ranks",
      desc="Longest player kill this wipe, in metres."),
 dict(id="npc", group="PvE", label="Scientist kills", unit="kills", fmt="int", src="Player Ranks",
      desc="Scientists and other NPC humans (not animals)."),
 dict(id="heli", group="PvE", label="Helis", unit="downed", fmt="int", src="Player Ranks",
      desc="Patrol helicopters downed (credit goes to the player who did the most damage)."),
 dict(id="bradley", group="PvE", label="Bradleys", unit="destroyed", fmt="int", src="Player Ranks",
      desc="Bradley APCs destroyed (credit goes to the player who did the most damage)."),
 dict(id="animals", group="PvE", label="Animals", unit="kills", fmt="int", src="Player Ranks"),
 dict(id="walls", group="Raiding", label="Walls destroyed", unit="walls", fmt="int", src="Raid Tracker",
      desc="Wall pieces you destroyed with explosives or weapons."),
 dict(id="rockets", group="Raiding", label="Rockets", unit="rockets", fmt="int", src="Player Ranks"),
 dict(id="c4", group="Raiding", label="C4", unit="C4", fmt="int", src="Raid Tracker",
      desc="C4 charges placed or thrown."),
 dict(id="fishing", group="Other", label="Fishing", unit="fish", fmt="int", src="Player Ranks"),

 # ---- FUNNY: playful titles, lighthearted, never aimed at a real person's identity ----
 dict(id="fun_oops", group="Funny", label="Oops, My Bad", unit="oops", fmt="int", src="Player Ranks: Suicides",
      desc="Most self-inflicted or environmental deaths: suicides, falls, drowning, cold, hunger, radiation and friends, all counted together."),
 dict(id="fun_healed", group="Funny", label="Bandage Addict", unit="heals", fmt="int", src="Player Ranks: TimesHealed",
      desc="Most healing items used. Someone really likes bandages."),
 dict(id="fun_wounded", group="Funny", label="Downed Again", unit="knockdowns", fmt="int", src="Player Ranks: TimesWounded",
      desc="Most times knocked down wounded by another player."),
 dict(id="fun_meat", group="Funny", label="Cannibal King", unit="eaten", fmt="int", src="TetanusFunStats (staged plugin): HumanMeatEaten",
      desc="Most human meat eaten: raw, cooked, burnt or spoiled.", needs_plugin=True),
]
# Resource / wealth stats (ResourcesGathered, ItemsCrafted, DropsLooted, PlantsGathered, BarrelsDestroyed) are
# deliberately NOT published: Daniel, Dec 11 2026 - resource collecting shows raiders who is worth raiding.
FUN_FIELDS = {"fun_oops": "Suicides", "fun_healed": "TimesHealed", "fun_wounded": "TimesWounded", "fun_meat": "HumanMeatEaten"}

def num(v):
    try: return max(0.0, float(v))
    except (TypeError, ValueError): return 0.0

def read_playerranks(path, exclude):
    raw = json.load(open(path, encoding="utf-8-sig"))
    data = raw.get("PlayerRankData")
    if not isinstance(data, dict): sys.exit("not a PlayerRanks data file")
    out = {}
    for key, p in data.items():
        sid = str(p.get("UserID") or key)
        if not (sid.isdigit() and len(sid) == 17): continue
        if sid in exclude or p.get("Admin") or p.get("OptOut"): continue
        s = {k: num(p.get(k)) for k in COUNTERS if k not in ("WallsDestroyed", "C4Used")}
        s["PVPDistance"] = num(p.get("PVPDistance"))
        s["WallsDestroyed"] = 0.0; s["C4Used"] = 0.0
        for k in ("TimesHealed", "TimesWounded"):
            s[k] = num(p.get(k))
        s["HumanMeatEaten"] = 0.0
        # a player whose only activity is a funny stat should still be on the board
        s["_name"] = p.get("Name")
        out[sid] = s
    return out

WALL = re.compile(r"^wall(\.|$)")   # building-block walls ("wall", "wall.half", "wall.frame" ...). Doors/frames filtered below
def apply_raidlog(players, path, exclude):
    """Add WallsDestroyed / C4Used from the Raid Tracker event log (fields: attackerSteamID, weapon, hitEntity)."""
    log = json.load(open(path, encoding="utf-8-sig"))
    c4_seen = set()
    for e in log:
        sid = str(e.get("attackerSteamID", ""))
        if sid not in players or sid in exclude: continue   # only players already on the board (not admin / opted out)
        weapon = (e.get("weapon") or "").split(";")[0]
        kind, _, ent = (e.get("hitEntity") or "").partition(" ")
        if kind == "EVENT.DESTROYED" and WALL.match(ent) and "garagedoor" not in ent and "window" not in ent:
            players[sid]["WallsDestroyed"] += 1
        if weapon.startswith("explosive.timed.deployed"):
            key = (sid, json.dumps(e.get("startPos"), sort_keys=True))
            if key not in c4_seen:
                c4_seen.add(key); players[sid]["C4Used"] += 1

def apply_funstats(players, path):
    """Add HumanMeatEaten from the staged TetanusFunStats plugin data. Only players already on the board
    (so admins, opt-outs and excluded IDs stay excluded)."""
    raw = json.load(open(path, encoding="utf-8-sig"))
    for sid, n in (raw.get("HumanMeatEaten") or {}).items():
        sid = str(sid)
        if sid in players:
            players[sid]["HumanMeatEaten"] = num(n)

def merge(snaps):
    m = {}
    for snap in snaps:
        for sid, s in snap.items():
            t = m.setdefault(sid, {k: 0.0 for k in COUNTERS + MAXED})
            for k in COUNTERS: t[k] += s.get(k, 0)
            for k in MAXED: t[k] = max(t[k], s.get(k, 0))
    return m

def metric(cid, s):
    k, d, su = s["PVPKills"], s["Deaths"], s["Suicides"]
    real_d = max(1.0, d - su)
    if cid == "pvp_kills": return k, f"{int(d)} deaths"
    if cid == "kd":
        return (round(k / real_d, 2), f"{int(k)} kills / {int(real_d)} deaths") if k >= MIN_KILLS_FOR_RATIOS else (0, "")
    if cid == "hs_pct":
        return (round(min(100.0, 100.0 * s["HeadShots"] / k), 1), f"{int(s['HeadShots'])} headshots / {int(k)} kills") if k >= MIN_KILLS_FOR_RATIOS else (0, "")
    if cid == "deaths": return d, f"{int(k)} kills"
    if cid == "longest": return round(s["PVPDistance"], 1), ""
    if cid == "npc": return s["NPCKills"], ""
    if cid == "heli": return s["HeliKills"], ""
    if cid == "bradley": return s["APCKills"], ""
    if cid == "animals": return s["PVEKills"], ""
    if cid == "walls": return s["WallsDestroyed"], ""
    if cid == "rockets": return s["RocketsLaunched"], ""
    if cid == "c4": return s["C4Used"], ""
    if cid == "fishing": return s["FishCaught"], ""
    if cid in FUN_FIELDS: return s.get(FUN_FIELDS[cid], 0), ""
    raise KeyError(cid)

NAMES = {}   # steamid -> sanitised display name (never written with the id)

def clean_name(n):
    """Strip control / invisible / bidi characters, collapse spaces, cap at 32 chars. HTML escaping is done by the page (textContent)."""
    import unicodedata
    n = str(n or "")
    n = "".join(ch for ch in n if ch.isprintable() and unicodedata.category(ch) not in ("Cf", "Cc", "Cs", "Co", "Cn"))
    n = " ".join(n.split())[:32].strip()
    return n

def remember_names(players):
    for sid, s in players.items():
        nm = clean_name(s.get("_name"))
        if nm:
            NAMES[sid] = nm

OPTOUT = set()

def load_optout(path):
    """Opted-out SteamIDs from the plugin data file: {"OptOut": ["765...", ...]} (a dict is accepted too)."""
    if not path or not os.path.exists(path):
        return set()
    raw = json.load(open(path, encoding="utf-8-sig"))
    o = raw.get("OptOut") if isinstance(raw, dict) else None
    if isinstance(o, dict):
        o = [k for k, v in o.items() if v]
    return {str(x) for x in (o or [])}

def alias(salt, sid, tag):
    return "Survivor " + hashlib.sha256(f"{salt}|{tag}|{sid}".encode()).hexdigest()[:4].upper()

def top_boards(players, optin, salt, tag):
    boards = {}
    for c in CATEGORIES:
        rows = []
        for sid, s in players.items():
            v, detail = metric(c["id"], s)
            if v > 0: rows.append((v, sid, detail))
        rows.sort(key=lambda r: (-r[0], r[1]))
        out = []
        for i, (v, sid, detail) in enumerate(rows[:TOP_N], 1):
            row = {"rank": i, "value": v, "detail": detail, "alias": alias(salt, sid, tag)}
            nm = NAMES.get(sid)
            # Named by default. Opted-out players, and names that are missing, look like a SteamID, or contain the blocked
            # owner name, are shown under the anonymous alias instead.
            if sid in OPTOUT or not nm or NAME_BLOCK.search(nm) or re.fullmatch(r"\d{17}", nm):
                row.update(named=False)
            else:
                row.update(named=True, name=nm)
            out.append(row)
        boards[c["id"]] = out
    return boards

def load_optin(path, exclude):
    out = {}
    if path and os.path.exists(path):
        for o in json.load(open(path, encoding="utf-8")):
            sid, name = str(o.get("steamid", "")), "".join(ch for ch in str(o.get("name", "")) if ch.isprintable()).strip()[:32]
            if sid.isdigit() and len(sid) == 17 and name and sid not in exclude and not NAME_BLOCK.search(name):
                av = o.get("avatar") or ""
                out[sid] = {"name": name, "avatar": av if re.match(r"^https://([a-z0-9.-]+\.)?steamstatic\.com/", av) else None}
    return out

def build(current, archives, optin, salt, wipe_label, example=False, updated=None, have_funstats=False):
    whens = [{"id": "wipe", "label": "This wipe", "boards": top_boards(current, optin, salt, "wipe")}]
    if archives:
        last_label, last = archives[-1]
        whens.append({"id": "last", "label": f"Last wipe ({last_label})", "boards": top_boards(last, optin, salt, "last")})
        whens.append({"id": "all", "label": "All time", "boards": top_boards(merge([a for _, a in archives] + [current]), optin, salt, "all")})
    # Hide plugin-only categories (Cannibal King) until the plugin data exists.
    meta = [{k: c.get(k) for k in ("id", "group", "label", "unit", "fmt", "src", "desc")}
            for c in CATEGORIES if have_funstats or not c.get("needs_plugin")]
    return {"example": example, "updated": updated or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "wipe_label": wipe_label, "top_n": TOP_N, "names_default": True, "optout_available": have_funstats,
            "categories": meta, "whens": whens}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--playerranks", required=True); ap.add_argument("--raidlog"); ap.add_argument("--optin")
    ap.add_argument("--funstats"); ap.add_argument("--archive-dir"); ap.add_argument("--salt", default=os.environ.get("BOARD_SALT", ""))
    ap.add_argument("--wipe-label", default="Current wipe"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not a.salt: sys.exit("Set --salt or BOARD_SALT (keeps anonymous aliases unguessable)")
    exclude = EXCLUDE_IDS | set(filter(None, os.environ.get("EXCLUDE_IDS", "").split(",")))
    cur = read_playerranks(a.playerranks, exclude)
    if a.raidlog: apply_raidlog(cur, a.raidlog, exclude)
    if a.funstats: apply_funstats(cur, a.funstats)
    remember_names(cur)
    OPTOUT.update(load_optout(a.funstats))
    arch = []
    if a.archive_dir:
        for p in sorted(glob.glob(os.path.join(a.archive_dir, "*.json"))):
            j = json.load(open(p))
            # Accept both normalised snapshots and convert.py archives ({"label","players":{sid:{"name","s":{...}}}}).
            pl = {}
            for k, v in j["players"].items():
                if k in exclude or not isinstance(v, dict): continue
                pl[k] = v["s"] if isinstance(v.get("s"), dict) else v
                if isinstance(v.get("name"), str) and k not in NAMES and clean_name(v["name"]):
                    NAMES[k] = clean_name(v["name"])   # older wipes: name from the archive
            arch.append((j.get("label") or os.path.basename(p)[:-5], pl))
    board = build(cur, arch, load_optin(a.optin, exclude), a.salt, a.wipe_label, have_funstats=bool(a.funstats))
    json.dump(board, open(a.out, "w"), separators=(",", ":"))
    print("wrote", a.out, "players:", len(cur), "opted-in named:", len(load_optin(a.optin, exclude)))

if __name__ == "__main__":
    main()
