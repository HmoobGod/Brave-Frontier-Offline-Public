#!/usr/bin/env python3
"""Writes rare_drops.txt ("item mission" per line): recipe materials that no quest drops.

Usage: make_rare_drops.py recipe_mst.json item_mst.json mission.json
Spheres are left out; only materials (the user's choice).
"""
import json
import sys
from pathlib import Path

recipes, items, missions = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:4])
kind = {i["kixHbe54"]: i["h0K7wjeH"] for i in items}
crafted = {r["kixHbe54"] for r in recipes}
wanted = {part.split(":")[0] for r in recipes for part in r["75YV2q1i"].split(",") if part}
BROKEN_CHIP, BEYOND_MACHINE = 802007, 8301397  # its original first-clear quest

dropped = {}
for m in missions:
    for stage in m["stages"]:
        for monster in stage["battle_monsters"]:
            if monster.get("treasure_chest_chance"):
                for d in monster["treasure_drops"]:
                    if d["target_type"] == 4 and d["weight"]:
                        dropped.setdefault(int(d["target_id"]), set()).add(m["id"])
missing = sorted(int(i) for i in wanted
                 if kind.get(i) in ("1", "2") and i not in crafted and int(i) not in dropped)

# Story and Vortex quests, which the app can open.
openable = {m["id"]: m for m in missions
            if (m["id"] < 100000 or 8300000 <= m["id"] < 8400000) and "[Daily]" not in m["name"]}
groups = {}
for m in openable.values():
    if m["id"] >= 8300000 and m["energy_cost"] >= 20 and any(s["is_boss"] for s in m["stages"]):
        best = groups.get(m["id"] // 10)
        if best is None or m["energy_cost"] > best["energy_cost"]:
            groups[m["id"] // 10] = m
bosses = [m["id"] for m in sorted(groups.values(), key=lambda m: (-m["energy_cost"], m["id"]))]


def hardest(ids):
    return sorted(ids, key=lambda i: (-openable[i]["energy_cost"], i))


rows, family_seen, other = [], {}, 0
for item in missing:
    if item == BROKEN_CHIP:
        rows.append((item, BEYOND_MACHINE))
        continue
    family = item // 100
    siblings = set()
    if item < 100000:  # basic materials: the quests that drop the same kind
        for sibling, ids in dropped.items():
            if sibling // 100 == family:
                siblings |= ids & openable.keys()
    if siblings:
        pool = hardest(siblings)[:30]
        n = family_seen[family] = family_seen.get(family, -1) + 1
        rows.extend((item, pool[(n * 3 + j) % len(pool)]) for j in range(min(3, len(pool))))
    else:
        rows.append((item, bosses[other % len(bosses)]))
        other += 1
Path(__file__).with_name("rare_drops.txt").write_text(
    "".join(f"{item} {mission}\n" for item, mission in rows))
print(len(missing), "materials,", len(rows), "rows,", other, "on Vortex bosses of", len(bosses))
