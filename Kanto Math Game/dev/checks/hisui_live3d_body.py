# Hisui step 0 (12-01, the helper): Legends: Arceus's own ground and models drawn live, and walked.
# The scenes are assets/la_3d/L_<PLACE>.npz and the walk grids dev/builders/town_maps/hisui_geo.json, both written by
# kanto_handoff/hisui_rom_tools/hisui_import.py from Jordan's own file (2 m a tile). Hisui's maps are not in
# town_maps.json yet (the pilot builds them): this check lays the two step-0 maps - Prelude Beach and Jubilife Village,
# joined edge to edge on the village's south gate - over the walker's maps in memory, the way alola.py's town / _link
# would, and walks them. Screenshots: dev/checks/out/hisui_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh hisui_live3d
import json
import os as _os
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import walk_town as _wt
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_geo = json.load(open("dev/builders/town_maps/hisui_geo.json", encoding="utf-8"))


def _map(key):
    e = _geo[key]
    return {"art": list(e["rows"]), "exits": {}, "buildings": {}, "signs": [], "people": [], "edge_to": {},
            "roofs": {"_picture": {"f": "la_ground/%s.png" % e["scene"], "at": list(e["scene_at"]), "px": 32},
                      "_buildings_in_picture": True, "_signs_in_picture": True, "_shadows": True}}


def _link(a_key, a, b_key, b):   # (alola.py's _link: the crops meet on one line, every tile open on both sides joins)
    ga, gb = _geo[a_key], _geo[b_key]
    ra, rb = [list(r) for r in a["art"]], [list(r) for r in b["art"]]
    (ax, az), (bx, bz) = ga["origin"], gb["origin"]
    assert az + ga["h"] == bz
    n = 0
    for x in range(ga["w"]):
        x2 = x + ax - bx
        if 0 <= x2 < gb["w"] and ra[ga["h"] - 1][x] in '.",s' and rb[0][x2] in '.",s':
            ra[ga["h"] - 1][x], rb[0][x2] = "v", "^"
            a["edge_to"]["%d,%d" % (x, ga["h"] - 1)] = [x2, 0]
            b["edge_to"]["%d,%d" % (x2, 0)] = [x, ga["h"] - 1]
            n += 1
    a["exits"]["v"], b["exits"]["^"] = b_key, a_key
    a["art"], b["art"] = ["".join(r) for r in ra], ["".join(r) for r in rb]
    return n


print("1) the scenes and walk grids from the file")
_maps = {k: _map(k) for k in ("JUBILIFE_VILLAGE", "PRELUDE_BEACH")}
for key in _maps:
    e = _geo[key]
    _open = sum(r.count(".") + r.count("s") for r in e["rows"])
    check(_os.path.exists("assets/la_3d/%s.npz" % e["scene"]) and len(e["rows"]) == e["h"] and _open > 800,
          f"{key}: {e['area']} at {e['origin']}, {e['w']} x {e['h']} tiles (2 m), {_open} open, scene {e['scene']}")
_n = _link("JUBILIFE_VILLAGE", _maps["JUBILIFE_VILLAGE"], "PRELUDE_BEACH", _maps["PRELUDE_BEACH"])
check(_n >= 2, f"the village's south gate meets Prelude Beach edge to edge ({_n} tiles across)")
_wt.custom(g).update(_maps)
# (stand-in area entries, in memory only: Hisui's own area data is the pilot's - the two places, each a way to the other)
_sp = g.loader.area_data.setdefault("STORY_PROGRESSION", {})
_saved = {k: _sp.get(k) for k in _maps}
for _k, _o in (("PRELUDE_BEACH", "JUBILIFE_VILLAGE"), ("JUBILIFE_VILLAGE", "PRELUDE_BEACH")):
    _sp[_k] = dict(_sp.get(_k) or {"name": _k.replace("_", " ").title(), "region": "HISUI"},
                   travel_options=[{"text": _o.replace("_", " ").title(), "target_area": _o}])
from src.dungeon import live3d as _l3
_sc = _l3.scene_of(g, "la_ground/L_JUBILIFE_VILLAGE.png", at=(0, 0))
check(_sc is not None and _sc.bdhc is not None and _sc.bdhc.shape[:2] == (80, 105),
      "live3d.scene_of reads Legends: Arceus's scenes (la_ground/ -> assets/la_3d), the floor a height a tile")
_names = [p["name"] for p in _geo["PRELUDE_BEACH"]["places"]]
check("Prelude Beach" in _names, f"Prelude Beach's crop holds the game's own place names ({_names})")


def _open_near(key, x, y):
    rows = _maps[key]["art"]
    best = None
    for yy, r in enumerate(rows):
        for xx, c in enumerate(r):
            if c in ".s" and (best is None or abs(xx - x) + abs(yy - y) < best[0]):
                best = (abs(xx - x) + abs(yy - y), xx, yy)
    return best[1], best[2]


print("2) walking Prelude Beach, then north through the gate into Jubilife")
_b = _geo["PRELUDE_BEACH"]
_beach = next(p for p in _b["places"] if p["name"] == "Prelude Beach")
at = _open_near("PRELUDE_BEACH", _beach["x"], _beach["y"])
t = town("PRELUDE_BEACH", at, face=(0, -1))
check(isinstance(t, _WTS) and t.area_key == "PRELUDE_BEACH", f"on Prelude Beach's own map at {at} ({type(t).__name__})")
if isinstance(t, _WTS):
    check(t._live() is not None, "the walker draws Prelude Beach live from PLA's own ground and models")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_01_prelude_beach.png")
    start = tuple(t.player)
    for _ in range(4):
        t.step(1, 0); settle(16)
    check(tuple(t.player) != start, f"you walk along the beach ({start} -> {tuple(t.player)})")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_02_beach_walked.png")
# the gate: the open edge tile nearest the village road, one step south of it
_gate = sorted((abs(int(k.split(",")[0]) - 45), k) for k in _maps["PRELUDE_BEACH"]["edge_to"])[0][1]
gx, gy = (int(v) for v in _gate.split(","))
t = town("PRELUDE_BEACH", (gx, gy + 1), face=(0, -1))
t.step(0, -1); settle(30); t.step(0, -1); settle(60)
t = g.current_state
check(getattr(t, "area_key", None) == "JUBILIFE_VILLAGE",
      f"north from the beach's edge you walk on into Jubilife Village ({getattr(t, 'area_key', None)}, {getattr(t, 'player', None)})")
if getattr(t, "area_key", None) == "JUBILIFE_VILLAGE":
    check(t._live() is not None, "Jubilife draws live")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_03_jubilife_gate.png")

print("3) Jubilife's streets: Floaro Main Street and over the canal")
_v = _geo["JUBILIFE_VILLAGE"]
_main = next(p for p in _v["places"] if p["name"] == "Floaro Main Street")
at = _open_near("JUBILIFE_VILLAGE", _main["x"], _main["y"])
t = town("JUBILIFE_VILLAGE", at, face=(0, -1))
if isinstance(t, _WTS):
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_04_floaro_main_street.png")
    start = tuple(t.player)
    for _ in range(3):
        t.step(-1, 0); settle(16)
    check(tuple(t.player) != start, f"you walk Floaro Main Street ({start} -> {tuple(t.player)})")
# over the covered bridge on the main road (the canal, tile row 237-240 of the area = rows 37-40 of the crop)
rows = _maps["JUBILIFE_VILLAGE"]["art"]
_bx = next(x for x in range(40, 60) if all(rows[y][x] in ".s" for y in range(35, 43)))
t = town("JUBILIFE_VILLAGE", (_bx, 43), face=(0, -1))
for _ in range(8):
    t.step(0, -1); settle(16)
check(getattr(t, "player", (0, 99))[1] <= 36, f"you cross the canal on its covered bridge (column {_bx}, now at {getattr(t, 'player', None)})")
t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_05_canal_bridge.png")

print("4) the pilot's Obsidian Fieldlands: Aspiration Hill (Fieldlands Camp inside) and Horseshoe Plains, edge to edge")
_f = {k: _map(k) for k in ("ASPIRATION_HILL", "HORSESHOE_PLAINS")}
_ga, _gh = _geo["ASPIRATION_HILL"], _geo["HORSESHOE_PLAINS"]
_grass = sum(r.count('"') for r in _gh["rows"])
check(_ga["area"] == _gh["area"] == "ha_area01" and _ga["origin"][0] + _ga["w"] == _gh["origin"][0] and _grass > 500,
      f"both from ha_area01, joined on tile column {_gh['origin'][0]}; Horseshoe Plains' tall grass from the game's detail maps ({_grass} tiles)")
_camp = [p["name"] for p in _ga["places"]]
check("Fieldlands Camp" in _camp and "Aspiration Hill" in _camp, f"Aspiration Hill's map holds the camp ({_camp})")
_wt.custom(g).update(_f)
for _k, _o in (("ASPIRATION_HILL", "HORSESHOE_PLAINS"), ("HORSESHOE_PLAINS", "ASPIRATION_HILL")):
    _saved.setdefault(_k, _sp.get(_k))
    _sp[_k] = {"name": _k.replace("_", " ").title(), "region": "HISUI", "travel_options": [{"text": _o, "target_area": _o}]}
_maps.update(_f)
_p = next(p for p in _gh["places"] if p["name"] == "Horseshoe Plains")
at = _open_near("HORSESHOE_PLAINS", _p["x"], _p["y"])
t = town("HORSESHOE_PLAINS", at, face=(0, -1))
if isinstance(t, _WTS):
    check(t._live() is not None, "Horseshoe Plains draws live (ground, rocks, trees, tall grass clumps)")
    start = tuple(t.player)
    for _ in range(3):
        t.step(0, -1); settle(16)
    check(tuple(t.player) != start, f"you walk Horseshoe Plains ({start} -> {tuple(t.player)})")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/hisui_06_horseshoe_plains.png")

print("5) the pilot's rooms at 1 m a tile: the Galaxy Hall's floors, your quarters, the Craftworks")
for _k in ("GALAXY_HALL_B1", "GALAXY_HALL_1F", "GALAXY_HALL_2F", "GALAXY_HALL_3F", "YOUR_QUARTERS", "CRAFTWORKS"):
    _e = _geo[_k]
    _sc = _l3.scene_of(g, "la_ground/%s.png" % _e["scene"], at=(0, 0))
    _open = sum(r.count(".") for r in _e["rows"])
    _out = [d for d in _e["doors"] if d.get("to") == "JUBILIFE_VILLAGE" or d.get("kind") == "stairs"]   # (3F: stairs only)
    check(_sc is not None and _sc.indoor and _open > 40 and _out,
          f"{_k}: {_e['w']} x {_e['h']} m, {_open} open, drawn indoors; ways out {[d.get('to') for d in _out][:4]}")
_jd = {d.get("to") for d in _geo["JUBILIFE_VILLAGE"]["doors"]}
check({"GALAXY_HALL_1F", "YOUR_QUARTERS", "CRAFTWORKS"} <= _jd,
      "Jubilife's doors (the game's own scene links) lead into the Galaxy Hall, your quarters, the Craftworks")


print("6) batch 1: the whole Obsidian Fieldlands, 16 maps on Jordan's 4 x 4 grid, joined edge to edge")
_fl = {k: e for k, e in _geo.items() if e["area"] == "ha_area01" and e.get("outdoor")}   # (the field maps; the tunnel is a cave)
check(len(_fl) == 16 and sum(e["w"] * e["h"] for e in _fl.values()) == 512 * 502,
      f"16 maps cover ha_area01 from tile row 10 down, no gap or overlap ({len(_fl)} maps)")
_bad = [k for k, e in _fl.items() if _l3.scene_of(g, "la_ground/%s.png" % e["scene"], at=(0, 0)) is None
        or sum(r.count(".") + r.count('"') for r in e["rows"]) < 1000]
check(not _bad, f"each draws live from its own scene and has 1,000+ open tiles ({_bad or 'all'})")


def _joins(a, b):
    """Tiles open on both sides of the line two maps share."""
    ea, eb = _fl[a], _fl[b]
    (ax, az), (bx, bz) = ea["origin"], eb["origin"]
    n = 0
    if az + ea["h"] == bz:
        for x in range(max(ax, bx), min(ax + ea["w"], bx + eb["w"])):
            n += ea["rows"][-1][x - ax] in '.s"' and eb["rows"][0][x - bx] in '.s"'
    elif ax + ea["w"] == bx:
        for z in range(max(az, bz), min(az + ea["h"], bz + eb["h"])):
            n += ea["rows"][z - az][-1] in '.s"' and eb["rows"][z - bz][0] in '.s"'
    return n


_pairs = [(a, b) for a in _fl for b in _fl if a != b and _joins(a, b) > 0]
check(len(_pairs) >= 18, f"neighbouring maps meet with open ground on {len(_pairs)} shared edges (walk across each)")
_lv = _fl["LAKE_VERITY"]
check(sum(r.count("o") for r in _lv["rows"]) > 3000 and _fl["GRANDTREE_ARENA"]["places"],
      "Lake Verity's water and Grandtree Arena's place both come from the file")


print("7) batch 1's caves: Oreburrow Tunnel (cut from the cave models under the hill) and Verity Cavern (ha_area01_s01)")
for _k, _ends in (("OREBURROW_TUNNEL", {"OBSIDIAN_FALLS", "THE_HEARTWOOD_NORTH"}), ("VERITY_CAVERN", {"LAKE_VERITY"})):
    _e = _geo[_k]
    _sc = _l3.scene_of(g, "la_ground/%s.png" % _e["scene"], at=(0, 0))
    _to = {d.get("to") for d in _e["doors"]}
    _R = _e["rows"]
    _d = _e["doors"]
    _a, _b = (_d[0]["x"], _d[0]["y"]), (_d[-1]["x"], _d[-1]["y"])
    _seen, _st = {_a}, [_a]
    while _st:
        _x, _y = _st.pop()
        for _dx, _dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            _n = (_x + _dx, _y + _dy)
            if 0 <= _n[1] < len(_R) and 0 <= _n[0] < len(_R[0]) and _R[_n[1]][_n[0]] == "." and _n not in _seen:
                _seen.add(_n)
                _st.append(_n)
    check(_sc is not None and _sc.indoor and _ends <= _to and _b in _seen,
          f"{_k}: drawn as a cave, its ways out {sorted(_to)} joined by its own floor ({len(_seen)} tiles)")
_back = {d.get("to") for k in ("OBSIDIAN_FALLS", "THE_HEARTWOOD_NORTH", "LAKE_VERITY") for d in _geo[k]["doors"]}
check({"OREBURROW_TUNNEL", "VERITY_CAVERN"} <= _back, "the field maps' own doors lead back in (the tunnel's two mouths, the cavern's door)")
_gt = [x for x in _geo["GRANDTREE_ARENA"].get("gates", []) if x["cond"] == "FSYS_NS_BTL_WALL_ENABLE"]
check(_gt and len(_gt[0]["tiles"]) >= 5, f"Grandtree Arena's Noble wall listed as a story gate ({[(x['name'], len(x['tiles'])) for x in _gt]})")


print("8) batch 2: the Crimson Mirelands, 12 maps on Jordan's 3 x 4 grid")
_fl = {k: e for k, e in _geo.items() if e["area"] == "ha_area02" and e.get("outdoor")}
check(len(_fl) == 12 and sum(e["w"] * e["h"] for e in _fl.values()) == 430 * 485,
      f"12 maps cover ha_area02's x 60-490, z 15-500 with no gap or overlap ({len(_fl)} maps)")
_bad = [k for k, e in _fl.items() if _l3.scene_of(g, "la_ground/%s.png" % e["scene"], at=(0, 0)) is None
        or sum(r.count(".") + r.count('"') for r in e["rows"]) < 1000]
check(not _bad, f"each draws live and has 1,000+ open tiles ({_bad or 'all'})")
_pairs = [(a, b) for a in _fl for b in _fl if a != b and _joins(a, b) > 0]
check(len(_pairs) >= 12, f"neighbours meet with open ground on {len(_pairs)} of 17 shared edges")
_ds = [p["name"] for p in _fl["DIAMOND_SETTLEMENT"]["places"]]
check("Diamond Settlement" in _ds and sum(r.count("o") for r in _fl["LAKE_VALOR"]["rows"]) > 2000,
      f"Diamond Settlement's map holds its place ({sorted(set(_ds))}); Lake Valor and the rivers are water")


print("9) batch 2's rooms: the Diamond clan's tents, Valor Cavern, the Solaceon Ruins under the ground")
for _k, _out in (("DIAMOND_TENT", "DIAMOND_SETTLEMENT"), ("DIAMOND_TENT_A", "SOLACEON_RUINS"), ("DIAMOND_TENT_B", "DIAMOND_SETTLEMENT"),
                 ("DIAMOND_TENT_C", "DIAMOND_SETTLEMENT"), ("DIAMOND_TENT_D", "SOLACEON_RUINS"), ("VALOR_CAVERN", "LAKE_VALOR"),
                 ("SOLACEON_RUINS_INSIDE", "SOLACEON_RUINS")):
    _e = _geo[_k]
    _sc = _l3.scene_of(g, "la_ground/%s.png" % _e["scene"], at=(0, 0))
    _open = sum(r.count(".") for r in _e["rows"])
    _to = {d.get("to") for d in _e["doors"]}
    _back = {d.get("to") for d in _geo[_out]["doors"]}
    check(_sc is not None and _sc.indoor and _open >= 20 and _out in _to and _k in _back,
          f"{_k}: drawn indoors, {_open} open, its door pairs with {_out}'s")
_shut = [(k, d["id"]) for k, e in _geo.items() for d in e["doors"] if e["rows"][d["y"]][d["x"]] not in '.s"']
_drop = sorted(d["id"] for e in _geo.values() for d in e.get("dropped_doors", []))
check(not _shut and _drop == ["DOOR_AREA00_S01_2_TO_AREA00", "DOOR_AREA00_TO_AREA00_S01_2"],
      f"every door stands on an open tile; the Galaxy Hall's rooftop door is dropped, with its reason ({_shut or 'none shut'}, {_drop})")


print("10) batch 3: the Cobalt Coastlands, 16 maps (Jordan's cut), the sea as water")
_fl = {k: e for k, e in _geo.items() if e["area"] == "ha_area03" and e.get("outdoor")}
_cells = set()
_over = 0
for _e in _fl.values():
    _x0, _z0 = _e["origin"]
    for _z in range(_z0, _z0 + _e["h"]):
        for _x in range(_x0, _x0 + _e["w"]):
            _over += (_x, _z) in _cells
            _cells.add((_x, _z))
check(len(_fl) == 16 and _over == 0, f"16 maps, no two overlapping ({len(_fl)} maps, {len(_cells)} tiles)")
_bad = [k for k, e in _fl.items() if _l3.scene_of(g, "la_ground/%s.png" % e["scene"], at=(0, 0)) is None
        or sum(r.count(".") + r.count('"') + r.count("s") + r.count("o") for r in e["rows"]) < 1000]
check(not _bad, f"each draws live, 1,000+ tiles of ground or sea ({_bad or 'all'})")
_sea = sum(r.count("o") for r in _fl["TRANQUILITY_COVE_WEST"]["rows"])
check(_sea > 10000 and sum(r.count("o") for r in _fl["DEADWOOD_HAUNT"]["rows"]) > 3000,
      f"the sea is water (its surface 25 m over a floor at 0): Tranquility Cove West {_sea} tiles, Deadwood Haunt's south")
_pairs = [(a, b) for a in _fl for b in _fl if a != b and _joins(a, b) > 0]
check(len(_pairs) >= 12, f"neighbours meet with open ground on {len(_pairs)} shared edges (the rest meet over sea)")
check("Firespit Island" in [p["name"] for p in _fl["FIRESPIT_ISLAND"]["places"]], "Firespit Island is its own map")


print("11) batch 3's rooms: Iscan's home, Turnback Cave's way in, the Lava Dome Sanctum, the Seaside Hollow")
for _k, _out in (("ISCANS_HOME", "AIPOM_HILL"), ("TURNBACK_CAVE", "SPRING_PATH"), ("LAVA_DOME_SANCTUM", "FIRESPIT_ISLAND"),
                 ("SEASIDE_HOLLOW", "CASTAWAY_SHORE")):
    _e = _geo[_k]
    _sc = _l3.scene_of(g, "la_ground/%s.png" % _e["scene"], at=(0, 0))
    _open = sum(r.count(".") for r in _e["rows"])
    _to = {d.get("to") for d in _e["doors"]}
    _back = {d.get("to") for d in _geo[_out]["doors"]}
    check(_sc is not None and _sc.indoor and _open >= 20 and _out in _to and _k in _back,
          f"{_k}: drawn indoors, {_open} open, its door pairs with {_out}'s")
_opened = sorted((k, d["id"]) for k, e in _geo.items() for d in e["doors"] if d.get("opened"))
check(_opened == [("FIRESPIT_ISLAND", "DOOR_AREA03_TO_AREA03_S03"), ("SPRING_PATH", "DOOR_AREA03_TO_AREA03_S02")],
      f"doors with no ground by them (reached riding in the game) open their own tile and say so: {_opened}")


print("12) batch 4: the Coronet Highlands - 9 maps on Jordan's 3 x 3 grid, the Temple of Sinnoh apart, Wayward Cave and the Stone Portal")
_fl = {k: e for k, e in _geo.items() if e["area"] == "ha_area04" and e.get("outdoor")}
check(len(_fl) == 10 and "TEMPLE_OF_SINNOH" in _fl, f"10 maps from ha_area04 ({sorted(_fl)})")
_bad = [k for k, e in _fl.items() if _l3.scene_of(g, "la_ground/%s.png" % e["scene"], at=(0, 0)) is None
        or sum(r.count(".") + r.count('"') for r in e["rows"]) < (300 if k == "TEMPLE_OF_SINNOH" else 1000)]
check(not _bad, f"each draws live with open ground ({_bad or 'all'})")
_g9 = {k: e for k, e in _fl.items() if k != "TEMPLE_OF_SINNOH"}
_fl = _g9
_pairs = [(a, b) for a in _fl for b in _fl if a != b and _joins(a, b) > 0]
check(len(_pairs) >= 9, f"neighbours meet with open ground on {len(_pairs)} of 12 shared edges")
for _k, _outs in (("WAYWARD_CAVE", {"WAYWARD_WOOD", "SONOROUS_PATH"}), ("STONE_PORTAL", {"CELESTICA_RUINS"})):
    _e = _geo[_k]
    _sc = _l3.scene_of(g, "la_ground/%s.png" % _e["scene"], at=(0, 0))
    _to = {d.get("to") for d in _e["doors"]}
    check(_sc is not None and _sc.indoor and _outs <= _to, f"{_k}: drawn as a cave, its ways out {sorted(t for t in _to if t)}")


for _k, _v in _saved.items():   # (the stand-ins out again)
    if _v is None:
        _sp.pop(_k, None)
    else:
        _sp[_k] = _v

print(f"\n##### {len(fails)} failures")
