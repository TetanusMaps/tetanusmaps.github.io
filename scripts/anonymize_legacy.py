#!/usr/bin/env python3
"""Strip player identities from the legacy public files data/this-wipe.json and data/all-time.json.

The old leaderboard published every player's Steam ID, name and avatar. The new board is anonymous by
default, so those legacy files keep only aggregate totals (no players). Archives in data/archive/ are
left untouched (they are needed to build All Time)."""
import json, os, sys

folder = sys.argv[1] if len(sys.argv) > 1 else "data"
for name in ("this-wipe.json", "all-time.json"):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        continue
    d = json.load(open(path, encoding="utf-8"))
    players = d.get("players") or []
    totals = {}
    for p in players:
        for k, v in (p.get("s") or {}).items():
            if isinstance(v, (int, float)):
                totals[k] = totals.get(k, 0) + v
    out = {"period": d.get("period"), "updated": d.get("updated"), "categories": d.get("categories", []),
           "players": [], "player_count": len(players), "totals": totals,
           "note": "Player identities removed: the leaderboard is anonymous by default. See data/board.json."}
    if "wipes_archived" in d:
        out["wipes_archived"] = d["wipes_archived"]
    json.dump(out, open(path, "w", encoding="utf-8"), separators=(",", ":"), sort_keys=True)
    print(f"Anonymized {name} ({len(players)} players -> totals only).")
