# Alola's content against Ultra Moon's file (12-01, Region Checklist "Canon content checker (items, trainers, teams)"):
#   1. trainers - every pool smpools.py takes from Ultra Moon (kanto_handoff/alola_rom_tools/smpools.py POOLS, its trainer
#      ids by area and batch; the last batch to set an area wins): each is rebuilt from the file's own trainer record
#      (content/um.json) and must match the area's pool in assets/data/alola_area_data.json - name, team, levels
#   2. items - every walked place's item balls and hidden items, zone by zone, against the file's EI records in
#      dev/builders/town_maps/alola_geo.json: each is on the map (a ball, or a hidden item at its tile), or its tile is off
#      the walk grid (a ledge, a cliff top, rocks - counted, listed in CANON's note), never quietly lost
# It reads the game's data and the built maps only. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_canon
import importlib.util as _u
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


T = os.path.join(_handoff(), "alola_rom_tools")
_spec = _u.spec_from_file_location("smpools_canon", os.path.join(T, "smpools.py"))
sp = _u.module_from_spec(_spec); _spec.loader.exec_module(sp)
UM = json.load(open(os.path.join(T, "content", "um.json"), encoding="utf-8"))["trainers"]
AD = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
GEO = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))

print("1) trainers: Ultra Moon's own records against the area pools")
ON_A_MAP = {340: "ULAULA_BEACH"}   # (12-15: Swimmer Sara swims off Ula'ula Beach, a person there; Route 12 has no sea to stand in)
last = {}
for batch, areas in sp.POOLS.items():
    for area, rows in areas.items():
        last[area] = (batch, rows)
met, diff = 0, []
for area, (batch, rows) in sorted(last.items()):
    pool = list(AD.get(area, {}).get("trainer_pool", []))
    for i, (tid, _c, _s) in enumerate(rows):
        if tid in ON_A_MAP:   # (her battle, put back at her place in the pool's order)
            pool[i:i] = [_o["event"]["battle"] for _p in TM[ON_A_MAP[tid]]["people"] for _o in (_p if isinstance(_p, list) else [_p])
                         if ((_o.get("event") or {}).get("battle") or {}).get("name") == sp.entry(UM[tid], _c, _s)["name"]][:1]
    for i, (tid, cls, spr) in enumerate(rows):
        e = sp.entry(UM[tid], cls, spr)
        mine = pool[i] if i < len(pool) else None
        if mine and mine["name"] == e["name"] and mine["team"] == e["team"] and mine.get("levels") == e["levels"]:
            met += 1
        else:
            diff.append((area, tid, e["name"], (mine or {}).get("team"), e["team"]))
AGREED = {("POKE_PLAINS_DEXIO",)}   # (none so far: a difference here is a finding)
check(not diff, f"{met} trainers rebuilt from the file match their pools across {len(last)} places ({len(diff)} differ: {diff[:6]})")

print("2) items: the file's balls and hidden items on every walked place")
ALOLA = [k for k, v in AD.items() if isinstance(v, dict) and k in TM]


def _maps(m):
    yield m
    for r in (m.get("rooms") or {}).values():
        yield r


def _geo_of(m):
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    k = os.path.splitext(os.path.basename(pic))[0][2:]
    return k if k in GEO else None


placed = hidden = offgrid = lost = water = 0
lost_list, water_list = [], []
for area in ALOLA:
    for m in _maps(TM[area]):
        gk = _geo_of(m)
        if not gk:
            continue
        art = m["art"]
        balls = {}
        ns = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == "N"]
        for (x, y), o in zip(ns, m.get("people") or []):
            for c in (o if isinstance(o, list) else [o]):
                if isinstance(c, dict) and c.get("text") == "Poke Ball":
                    balls[(x, y)] = list(((c.get("event") or {}).get("gift_item") or {}).keys())
        hid = {tuple(int(v) for v in k.split(",")) for k in (m.get("hidden") or {})}
        for it in GEO[gk].get("items") or []:
            if not it.get("name"):
                continue
            x, y = it["x"], it["y"]
            if it["hidden"]:
                if (x, y) in hid:
                    hidden += 1
                elif not (0 <= y < len(art) and 0 <= x < len(art[0])) or art[y][x] == "c":
                    offgrid += 1
                else:
                    lost += 1; lost_list.append((area, gk, it["name"], (x, y)))
                continue
            near = [p for p in balls if abs(p[0] - x) + abs(p[1] - y) <= 2]
            if near:
                placed += 1
            elif not (0 <= y < len(art) and 0 <= x < len(art[0])) or art[y][x] in "c#":
                offgrid += 1
            elif art[y][x] == "o":
                water += 1; water_list.append((area, it["name"]))
            else:
                lost += 1; lost_list.append((area, gk, it["name"], (x, y)))
check(lost == 0, f"{placed} item balls and {hidden} hidden items on the maps as the file has them; {offgrid} on tiles off the "
                 f"walk grid (ledges, cliff tops, rocks); {water} out on water no walk reaches {water_list}; {lost} lost {lost_list}")
print(f"\n##### {len(fails)} failures")
