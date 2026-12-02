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

for _k, _v in _saved.items():   # (the stand-ins out again)
    if _v is None:
        _sp.pop(_k, None)
    else:
        _sp[_k] = _v

print(f"\n##### {len(fails)} failures")
