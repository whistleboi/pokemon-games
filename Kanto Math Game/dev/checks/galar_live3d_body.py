# Galar's live 3D maps (12-06, galar-2): Pokemon Shield's own ground, models and rooms, drawn live.
# The scenes are assets/sw_3d/G_<PLACE>.npz and the walk grids dev/builders/town_maps/galar_geo.json, both written by
# kanto_handoff/galar_rom_tools/galar_import.py from Jordan's own file (2 m a tile outdoors, 1 m in rooms). The map
# tables come from the shared dev/checks/maps3d_lib.py (one line a batch: _field_batch, _rooms); this file adds only the
# scene format and the cameras (12-06): behind you on routes and in the Weald (THIRD, all four ways), fixed looking north in
# towns (third_cam.fixed, main 88de14f92). Screenshots: dev/checks/out/galar_<place>_<n|e|s|w>.png (towns: _n only). Glue after harness_head.py:
#   bash dev/checks/run.sh galar_live3d
import json
import numpy as _np
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.dungeon import live3d as _l3
from src.world import third_cam as _t3

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_geo = json.load(open("dev/builders/town_maps/galar_geo.json", encoding="utf-8"))
M3D_SCENES = "sw_ground"
exec(open("dev/checks/maps3d_lib.py", encoding="utf-8").read())

print("1) the scene format; the camera behind you on routes (THIRD, four ways), looking north in towns (12-06)")
_pw = _geo["POSTWICK"]
_d = _np.load("assets/sw_3d/G_POSTWICK.npz")
check(_d["bdhc"].shape[:2] == (_pw["h"], _pw["w"]), f"G_POSTWICK: its floor is the map's size ({_pw['w']} x {_pw['h']})")
os.makedirs("dev/checks/out", exist_ok=True)
_WAYS = {"n": (0, -1), "e": (1, 0), "s": (0, 1), "w": (-1, 0)}
_TOWNS = ("POSTWICK", "WEDGEHURST", "MOTOSTOKE", "TURFFIELD")   # (area_type town: third_cam.fixed - the camera never turns there)
for _key, _nm in (("POSTWICK", "postwick"), ("ROUTE_1", "route1"), ("WEDGEHURST", "wedgehurst"), ("ROUTE_2", "route2"),
                  ("ROUTE_2_LAKESIDE", "route2_lakeside"), ("SLUMBERING_WEALD", "weald"), ("WILD_AREA_SOUTH", "wild_south"),
                  ("MOTOSTOKE", "motostoke"), ("ROUTE_3", "route3"), ("GALAR_MINE", "mine"), ("TURFFIELD", "turffield"),
                  ("ROUTE_4", "route4")):
    _gm = _geo[_key]
    _sc = _scene(_gm)
    _open_t = [(x, y) for y, r in enumerate(_gm["rows"]) for x, c in enumerate(r) if c == "."]
    _x, _y = min(_open_t, key=lambda p: (p[0] - _gm["w"] / 2) ** 2 + (p[1] - _gm["h"] / 2) ** 2)
    _bad = []
    for _wn, _f in (_WAYS.items() if _key not in _TOWNS else [("n", (0, -1))]):
        _cam = _l3.play_cam(_x + 0.5, float(_sc.bdhc[_y, _x, 0]), _y + 0.5, _sc, _t3.goal(_f))
        _pic = _sc.render((640, 360), _cam)
        pygame.image.save(_pic, f"dev/checks/out/galar_{_nm}_{_wn}.png")
        _a = pygame.surfarray.array3d(_pic)[:, 360 * 45 // 100:].reshape(-1, 3)   # (the ground round you; sky past the horizon is meant)
        _sky = float(((_np.abs(_a - _np.array([150, 190, 235])).sum(1) < 30) | (_np.abs(_a - _np.array(_l3.GAP)).sum(1) < 12)).mean())
        if _sky > 0.1:
            _bad.append((_wn, round(_sky, 2)))
    check(not _bad, f"{_key}: from its middle {(_x, _y)}, the lower view is ground {'looking north (a town)' if _key in _TOWNS else 'facing all four ways'} - a tenth of sky at most ({_bad})")

print("2) a_0101: the pilot (Postwick, Route 1, Wedgehurst) + batch 1 (Route 2 and its lakeside), and their rooms")
_field_batch("a_0101", 5, 2, least=80)   # (2 m maps cut small: Route 2's lakeside strip 83, Postwick 190 - raise it if the cuts grow)
_rooms([("PLAYER_HOUSE", "POSTWICK"), ("HOP_HOUSE", "POSTWICK"), ("HOP_HOUSE_2F", "HOP_HOUSE"),
        ("WEDGEHURST_LAB", "WEDGEHURST"), ("WEDGEHURST_CENTER", "WEDGEHURST"), ("WEDGEHURST_STATION", "WEDGEHURST"),
        ("WEDGEHURST_BOUTIQUE", "WEDGEHURST"), ("WEDGEHURST_HOUSE_1", "WEDGEHURST"), ("WEDGEHURST_HOUSE_2", "WEDGEHURST"),
        ("MAGNOLIA_HOUSE", "ROUTE_2"), ("MAGNOLIA_HOUSE_2", "MAGNOLIA_HOUSE")])

print("3) batch 1: the Slumbering Weald (a_d0101, an area of its own)")
_field_batch("a_d0101", 1, 0, least=700)

print("4) batch 2: the Wild Area's south half (one map, its zones' own pools), Motostoke and its rooms")
_field_batch("a_wr0101", 1, 0, least=20000)
_wa = _geo["WILD_AREA_SOUTH"]
_zr = {c for r in _wa["zone_rows"] for c in r} - {"-"}
check(len(_wa["zone_rows"]) == _wa["h"] and len(_zr) == len(_wa["zones"]) and set(_wa["wild"]) == set(_wa["zones"])
      and sum(len(v["walking"]) for v in _wa["wild"].values()) >= 20,
      f"WILD_AREA_SOUTH: every tile knows its zone ({len(_zr)} of {len(_wa['zones'])} zones on the floor), each zone its own pools")
_field_batch("a_0201", 2, 1, least=800)   # (Motostoke 2,194 + batch 3's Route 3 833, meeting at the town's west road)
_rooms([("MOTOSTOKE_INN", "MOTOSTOKE"), ("MOTOSTOKE_STADIUM", "MOTOSTOKE"), ("MOTOSTOKE_CENTER", "MOTOSTOKE"),
        ("MOTOSTOKE_CENTER_2", "MOTOSTOKE"), ("MOTOSTOKE_STATION", "MOTOSTOKE"), ("MOTOSTOKE_BOUTIQUE", "MOTOSTOKE"),
        ("MOTOSTOKE_SALON", "MOTOSTOKE"), ("MOTOSTOKE_RESTAURANT", "MOTOSTOKE"), ("WILD_AREA_STATION", "WILD_AREA_SOUTH"),
        ("MOTOSTOKE_INN_ROOM_1", "MOTOSTOKE_INN_HALL"), ("MOTOSTOKE_INN_ROOM_2", "MOTOSTOKE_INN_HALL"),
        ("MOTOSTOKE_INN_ROOM_3", "MOTOSTOKE_INN_HALL"), ("MOTOSTOKE_INN_ROOM_4", "MOTOSTOKE_INN_HALL")])

print("5) batch 3: Route 3 (with Motostoke above), the Galar Mine, Turffield and Route 4, Turffield's rooms")
_field_batch("a_d0201", 1, 0, least=200)   # (the mine at 2 m: 249)
_field_batch("a_0301", 2, 1, least=350)    # (Turffield 401, Route 4 940; Route 5 joins in batch 4)
_rooms([("TURFFIELD_STADIUM", "TURFFIELD"), ("TURFFIELD_CENTER", "TURFFIELD")])
_mine = {d.get("to"): d.get("arrive") for d in _geo["GALAR_MINE"]["doors"]}
check(len({tuple(d["arrive"]) for d in _geo["ROUTE_3"]["doors"] if d.get("to") == "GALAR_MINE"}) == 2 and "ROUTE_4" in _mine,
      f"the Galar Mine: Route 3's two doors each arrive by their own door; its far end opens on Route 4 ({_mine})")

print(f"\n##### {len(fails)} failures")
