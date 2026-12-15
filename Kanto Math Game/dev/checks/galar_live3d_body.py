# Galar's live 3D maps (12-06, galar-2): Pokemon Shield's own ground, models and rooms, drawn live.
# The scenes are assets/3d/galar/G_<PLACE>.npz and the walk grids dev/builders/town_maps/galar_geo.json, both written by
# kanto_handoff/galar_rom_tools/galar_import.py from Jordan's own file (2 m a tile outdoors, 1 m in rooms). The map
# tables come from the shared dev/checks/maps3d_lib.py (one line a batch: _field_batch, _rooms); this file adds only the
# scene format and the cameras (12-06): behind you on routes and in the Weald (THIRD, all four ways), fixed looking north in
# towns (third_cam.fixed, main 88de14f92). Screenshots: dev/checks/out/galar_<place>_<n|e|s|w>.png (towns: _n only). Glue after harness_head.py:
#   bash dev/checks/run.sh galar_live3d
import json
import os
import math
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
_cams = json.load(open("dev/builders/town_maps/galar_cams.json", encoding="utf-8"))   # (Shield's own camera angles, 12-06: swcams.py)
M3D_SCENES = "sw_ground"
exec(open("dev/checks/maps3d_lib.py", encoding="utf-8").read())

print("1) the scene format; the camera behind you on routes (THIRD, four ways), looking north in towns (12-06)")
_pw = _geo["POSTWICK"]
_d = _np.load("assets/3d/galar/G_POSTWICK.npz")
check(_d["bdhc"].shape[:2] == (_pw["h"], _pw["w"]), f"G_POSTWICK: its floor is the map's size ({_pw['w']} x {_pw['h']})")
os.makedirs("dev/checks/out", exist_ok=True)
_WAYS = {"n": (0, -1), "e": (1, 0), "s": (0, 1), "w": (-1, 0)}
_SKY_MAX = {"ROUTE_5": 0.25, "ROUTE_6": 0.3, "ROUTE_10": 0.6}   # (batch 8: Route 10's middle stands on a snow ledge; west and south look down past its edge, where Shield holds nothing)
# (batch 6: Route 6 starts on the bridge off Hammerlocke's west gate - 0.28 east)   # (batch 4: Route 5 is a viaduct high over the land, and Shield's file holds no ground or sea
                               #  south of it - only the game's sky; 0.21 looking east along it)
_TOWNS = ("POSTWICK", "WEDGEHURST", "MOTOSTOKE", "TURFFIELD", "HULBURY", "HAMMERLOCKE", "STOW_ON_SIDE", "BALLONLEA", "CIRCHESTER", "SPIKEMUTH", "WYNDON")   # (area_type town: third_cam.fixed - the camera never turns there)
for _key, _nm in (("POSTWICK", "postwick"), ("ROUTE_1", "route1"), ("WEDGEHURST", "wedgehurst"), ("ROUTE_2", "route2"),
                  ("ROUTE_2_LAKESIDE", "route2_lakeside"), ("SLUMBERING_WEALD", "weald"), ("WILD_AREA_SOUTH", "wild_south"),
                  ("MOTOSTOKE", "motostoke"), ("ROUTE_3", "route3"), ("GALAR_MINE", "mine"), ("TURFFIELD", "turffield"),
                  ("ROUTE_4", "route4"), ("ROUTE_5", "route5"), ("HULBURY", "hulbury"), ("GALAR_MINE_2", "mine2"),
                  ("MOTOSTOKE_OUTSKIRTS", "outskirts"), ("WILD_AREA_NORTH", "wild_north"), ("HAMMERLOCKE", "hammerlocke"),
                  ("ROUTE_6", "route6"), ("STOW_ON_SIDE", "stow"), ("GLIMWOOD_TANGLE", "tangle"), ("BALLONLEA", "ballonlea"),
                  ("ROUTE_7", "route7"), ("ROUTE_8", "route8"), ("ROUTE_9_TUNNEL", "route9_tunnel"), ("CIRCHESTER", "circhester"),
                  ("STEAMDRIFT_WAY", "steamdrift"), ("CIRCHESTER_BAY", "circhester_bay"), ("OUTER_SPIKEMUTH", "outer_spikemuth"), ("SPIKEMUTH", "spikemuth"),
                  ("ROUTE_10", "route10"), ("WYNDON", "wyndon"), ("ROSE_TOWER_PLAZA", "rose_plaza"), ("ENERGY_PLANT", "energy_plant"), ("TOWER_SUMMIT", "tower_summit"),
                  ("WEALD_SHRINE", "weald_shrine"), ("ISLE_OF_ARMOR_NORTH", "isle_north"), ("ISLE_OF_ARMOR_SOUTH", "isle_south"),
                  ("CROWN_TUNDRA_NORTH", "ct_north"), ("CROWN_TUNDRA_SOUTH", "ct_south"), ("CROWN_TUNDRA_EAST", "ct_east")):
    _gm = _geo[_key]
    _sc = _scene(_gm)
    _open_t = [(x, y) for y, r in enumerate(_gm["rows"]) for x, c in enumerate(r) if c == "."]
    _x, _y = min(_open_t, key=lambda p: (p[0] - _gm["w"] / 2) ** 2 + (p[1] - _gm["h"] / 2) ** 2)
    _bad = []
    for _wn, _f in (_WAYS.items() if _key not in _TOWNS else [("n", (0, -1))]):
        _cam = _l3.play_cam(_x + 0.5, float(_sc.bdhc[_y, _x, 0]), _y + 0.5, _sc, _t3.goal(_f), zone=_l3.zone_cam(_cams.get(_key), _x + 0.5, _y + 0.5))
        _pic = _sc.render((640, 360), _cam, backdrop=False)   # (12-07: the flat sky colour, so the count below still sees
        pygame.image.save(_pic, f"dev/checks/out/galar_{_nm}_{_wn}.png")   #  sky through a gap - the sky picture would hide it)
        _a = pygame.surfarray.array3d(_pic)[:, 360 * 45 // 100:].reshape(-1, 3)   # (the ground round you; sky past the horizon is meant)
        _sky = float(((_np.abs(_a - _np.array([150, 190, 235])).sum(1) < 30) | (_np.abs(_a - _np.array(_l3.GAP)).sum(1) < 12)).mean())
        if _sky > _SKY_MAX.get(_key, 0.1):
            _bad.append((_wn, round(_sky, 2)))
    check(not _bad, f"{_key}: from its middle {(_x, _y)}, the lower view is ground {'looking north (a town)' if _key in _TOWNS else 'facing all four ways'} - a tenth of sky at most, Route 5's viaduct / Route 6's bridge up to 0.3 ({_bad})")

print("2) a_0101: the pilot (Postwick, Route 1, Wedgehurst) + batch 1 (Route 2 and its lakeside), and their rooms")
_field_batch("a_0101", 5, 2, least=80)   # (2 m maps cut small: Route 2's lakeside strip 83, Postwick 190 - raise it if the cuts grow)
_rooms([("PLAYER_HOUSE", "POSTWICK"), ("HOP_HOUSE", "POSTWICK"), ("HOP_HOUSE_2F", "HOP_HOUSE"),
        ("WEDGEHURST_LAB", "WEDGEHURST"), ("WEDGEHURST_CENTER", "WEDGEHURST"), ("WEDGEHURST_STATION", "WEDGEHURST"),
        ("WEDGEHURST_BOUTIQUE", "WEDGEHURST"), ("WEDGEHURST_HOUSE_1", "WEDGEHURST"), ("WEDGEHURST_HOUSE_2", "WEDGEHURST"),
        ("MAGNOLIA_HOUSE", "ROUTE_2"), ("MAGNOLIA_HOUSE_2", "MAGNOLIA_HOUSE")])

print("3) batch 1: the Slumbering Weald (a_d0101, an area of its own)")
_field_batch("a_d0101", 1, 0, least=700)

print("4) batch 2: the Wild Area's south half (one map, its zones' own pools), Motostoke and its rooms")
_field_batch("a_wr0101", 2, 1, least=20000)   # (+ batch 5's north half, meeting the south at z 338)
_wa = _geo["WILD_AREA_SOUTH"]
_zr = {c for r in _wa["zone_rows"] for c in r} - {"-"}
check(len(_wa["zone_rows"]) == _wa["h"] and len(_zr) == len(_wa["zones"]) and set(_wa["wild"]) == set(_wa["zones"])
      and sum(len(v["walking"]) for v in _wa["wild"].values()) >= 20,
      f"WILD_AREA_SOUTH: every tile knows its zone ({len(_zr)} of {len(_wa['zones'])} zones on the floor), each zone its own pools")
_field_batch("a_0201", 3, 2, least=350)   # (Motostoke 2,194 + batch 3's Route 3 833 (the west road) + batch 5's Outskirts 382 (the east road))
_rooms([("MOTOSTOKE_INN", "MOTOSTOKE"), ("MOTOSTOKE_STADIUM", "MOTOSTOKE"), ("MOTOSTOKE_CENTER", "MOTOSTOKE"),
        ("MOTOSTOKE_CENTER_2", "MOTOSTOKE"), ("MOTOSTOKE_STATION", "MOTOSTOKE"), ("MOTOSTOKE_BOUTIQUE", "MOTOSTOKE"),
        ("MOTOSTOKE_SALON", "MOTOSTOKE"), ("MOTOSTOKE_RESTAURANT", "MOTOSTOKE"), ("WILD_AREA_STATION", "WILD_AREA_SOUTH"),
        ("MOTOSTOKE_INN_ROOM_1", "MOTOSTOKE_INN_HALL"), ("MOTOSTOKE_INN_ROOM_2", "MOTOSTOKE_INN_HALL"),
        ("MOTOSTOKE_INN_ROOM_3", "MOTOSTOKE_INN_HALL"), ("MOTOSTOKE_INN_ROOM_4", "MOTOSTOKE_INN_HALL")])

print("5) batch 3: Route 3 (with Motostoke above), the Galar Mine, Turffield and Route 4, Turffield's rooms")
_field_batch("a_d0201", 1, 0, least=200)   # (the mine at 2 m: 249)
_field_batch("a_0301", 3, 2, least=350)    # (Turffield 401, Route 4 940, batch 4's Route 5 1,018: both meet Turffield)
_rooms([("TURFFIELD_STADIUM", "TURFFIELD"), ("TURFFIELD_CENTER", "TURFFIELD")])
_mine = {d.get("to"): d.get("arrive") for d in _geo["GALAR_MINE"]["doors"]}
check(len({tuple(d["arrive"]) for d in _geo["ROUTE_3"]["doors"] if d.get("to") == "GALAR_MINE"}) == 2 and "ROUTE_4" in _mine,
      f"the Galar Mine: Route 3's two doors each arrive by their own door; its far end opens on Route 4 ({_mine})")

print("6) batch 4: Route 5, Hulbury and its rooms, Galar Mine No. 2")
_field_batch("a_0401", 1, 0, least=600)    # (Hulbury 748; Route 5 reaches it by the bridge's warp, not an edge)
_field_batch("a_d0302", 1, 0, least=250)   # (Mine No. 2 at 2 m: 304 + 77 water)
_rooms([("ROUTE_5_NURSERY", "ROUTE_5"), ("HULBURY_STADIUM", "HULBURY"), ("HULBURY_CENTER", "HULBURY"),
        ("HULBURY_STATION", "HULBURY"), ("HULBURY_RESTAURANT", "HULBURY"), ("HULBURY_HOUSE_1", "HULBURY")])
_hul = {d.get("to") for d in _geo["HULBURY"]["doors"]}
check({"ROUTE_5", "GALAR_MINE_2"} <= _hul and "HULBURY" in {d.get("to") for d in _geo["ROUTE_5"]["doors"]}
      and "HULBURY" in {d.get("to") for d in _geo["GALAR_MINE_2"]["doors"]},
      f"Hulbury: the bridge from Route 5 and Mine No. 2's door pair both ways ({sorted(map(str, _hul))})")

print("7) batch 5: the Wild Area's north half (above), Hammerlocke, the Motostoke Outskirts (above), Kabu's and Hammerlocke's rooms")
_field_batch("a_0501", 1, 0, least=800)    # (Hammerlocke 1,001; Routes 6 / 7 off its west and east gates: batches 6-7)
_rooms([("MOTOSTOKE_GYM", "MOTOSTOKE"), ("HAMMERLOCKE_STADIUM", "HAMMERLOCKE"), ("HAMMERLOCKE_VAULT_HALL", "HAMMERLOCKE"),
        ("HAMMERLOCKE_VAULT", "HAMMERLOCKE"), ("HAMMERLOCKE_CENTER", "HAMMERLOCKE"), ("HAMMERLOCKE_STATION", "HAMMERLOCKE"),
        ("HAMMERLOCKE_STORE", "HAMMERLOCKE"), ("HAMMERLOCKE_HOUSE_1", "HAMMERLOCKE")])
_hall = sorted(tuple(d["arrive"]) for d in _geo["HAMMERLOCKE_VAULT_HALL"]["doors"])
check("WILD_AREA_NORTH" in {d.get("to") for d in _geo["HAMMERLOCKE"]["doors"]} and len(set(_hall)) == 2
      and "MOTOSTOKE_OUTSKIRTS" in {d.get("to") for d in _geo["GALAR_MINE_2"]["doors"]},
      f"Hammerlocke's bridge from the Wild Area, the Vault hall's two doors each to its own spot ({_hall}), Mine No. 2 to the Outskirts")

print("8) batch 6: Route 6 and Stow-on-Side (with Route 6's west corner), Glimwood Tangle, Ballonlea, both Stow Gyms, Opal's rooms")
_field_batch("a_0601", 2, 1, least=180)    # (Route 6's desert stretch 201, Stow 941: they meet at x 134)
_field_batch("a_d0401", 1, 0, least=300)   # (the Tangle at 2 m: 347)
_field_batch("a_0701", 1, 0, least=120)    # (Ballonlea: 148)
_rooms([("STOW_GYM_BEA", "STOW_ON_SIDE"), ("STOW_GYM_ALLISTER", "STOW_ON_SIDE"), ("STOW_CENTER", "STOW_ON_SIDE"),
        ("STOW_HOUSE_1", "STOW_ON_SIDE"), ("BALLONLEA_STADIUM", "BALLONLEA"), ("BALLONLEA_CENTER", "BALLONLEA"),
        ("BALLONLEA_HOUSE_1", "BALLONLEA"), ("BALLONLEA_GYM_2", "BALLONLEA_GYM_1")])
_tg = {d.get("to") for d in _geo["GLIMWOOD_TANGLE"]["doors"]}
check({"STOW_ON_SIDE", "BALLONLEA"} <= _tg and "ROUTE_6" in {d.get("to") for d in _geo["HAMMERLOCKE"]["doors"]},
      f"Hammerlocke's west gate opens on Route 6; the Tangle joins Stow-on-Side and Ballonlea ({sorted(map(str, _tg))})")

print("9) batch 7: Routes 7-8, Route 9 Tunnel, Circhester, Steamdrift Way + Route 9, Circhester Bay, Outer Spikemuth, Spikemuth")
_field_batch("a_0801", 1, 0, least=500)    # (Route 7: 595)
_field_batch("a_0802", 1, 0, least=300)    # (Route 8: 347)
_field_batch("a_d0501", 1, 0, least=60)    # (the tunnel at 2 m: 87)
_field_batch("a_0901", 4, 2, least=300)    # (Circhester 942, Steamdrift Way + Route 9, the Bay (+ 2,148 water), Outer Spikemuth;
                                           #  Route 9 meets the Bay over water - the bike - so 2 land edges)
_field_batch("a_1001", 1, 0, least=300)   # (Spikemuth's street, walled by galar_import.WALL_FILL: 359)
_rooms([("CIRCHESTER_GYM_GORDIE", "CIRCHESTER"), ("CIRCHESTER_GYM_MELONY", "CIRCHESTER"), ("CIRCHESTER_CENTER", "CIRCHESTER"),
        ("CIRCHESTER_HOUSE_2", "CIRCHESTER"), ("CIRCHESTER_HOTEL", "CIRCHESTER"), ("CIRCHESTER_HOTEL_ROOM_1", "CIRCHESTER_HOTEL_HALL"),
        ("SPIKEMUTH_CENTER", "SPIKEMUTH")])
_mel = _scene(_geo["CIRCHESTER_PITCH_MELONY"])
check(_mel is not None and sum(r.count(".") for r in _geo["CIRCHESTER_PITCH_MELONY"]["rows"]) > 10000,
      "Melony's pitch: its model shifted onto its own floor (built 100 m off it in the file), the whole pitch open")
_sp = [d.get("to") for d in _geo["OUTER_SPIKEMUTH"]["doors"]]
check("ROUTE_9_TUNNEL" in {d.get("to") for d in _geo["ROUTE_7"]["doors"]} and _sp.count("SPIKEMUTH") == 2
      and "STEAMDRIFT_WAY" in {d.get("to") for d in _geo["ROUTE_8"]["doors"]},
      f"Route 7 -> the tunnel -> Outer Spikemuth (two doors into Spikemuth: {_sp}); Route 8 -> Steamdrift Way")

print("10) batch 8: Route 10, Wyndon, Rose Tower's plaza, the Energy Plant, Tower Summit")
_field_batch("a_1201", 1, 0, least=300)
_field_batch("a_1101", 1, 0, least=2000)
_field_batch("a_1106", 1, 0, least=300)
_field_batch("a_d0601", 1, 0, least=60)
_field_batch("a_d0602", 1, 0, least=60)
_rooms([("WHITE_HILL_STATION", "ROUTE_10"), ("WYNDON_STATION", "WYNDON"), ("WYNDON_CENTER", "WYNDON"), ("WYNDON_HOTEL", "WYNDON"),
        ("WYNDON_HOUSE_2", "WYNDON"), ("WYNDON_STADIUM", "WYNDON")])
check("WYNDON" in {d.get("to") for d in _geo["ROUTE_10"]["doors"]} and "ROUTE_10" in {d.get("to") for d in _geo["WYNDON"]["doors"]},
      "Route 10's north gate opens on Wyndon and back")

print("11) batch 9: the Weald's shrine, the Battle Tower, its battle room, a train car")
_field_batch("a_d0102", 1, 0, least=60)
_rooms([("BATTLE_TOWER", "ROSE_TOWER_PLAZA")])
check(sum(r.count(".") for r in _geo["BATTLE_TOWER_ROOM"]["rows"]) > 10000 and sum(r.count(".") for r in _geo["TRAIN_CAR"]["rows"]) >= 30,
      "the Battle Tower's battle room and the train car are open floor (no doors in the file: the game moves you there)")
check("WEALD_SHRINE" in {d.get("to") for d in _geo["SLUMBERING_WEALD"]["doors"]} and "BATTLE_TOWER" in {d.get("to") for d in _geo["ROSE_TOWER_PLAZA"]["doors"]},
      "the Weald leads on to its shrine; Rose Tower's plaza door also leads to the Battle Tower")

print("12) batch 10: the Isle of Armor (the v1.3.2 update) - two maps along z 370, the station, the Master Dojo, both towers")
_field_batch("a_wr0201", 7, 1, ground='."o', least=3000)   # (the two Isle maps + 5 sea maps round them, Jordan 12-06: every placed thing out at sea reachable; ground or water)
_rooms([("ARMOR_STATION", "ISLE_OF_ARMOR_SOUTH"), ("MASTER_DOJO", "ISLE_OF_ARMOR_SOUTH"), ("TOWER_OF_WATERS_1", "ISLE_OF_ARMOR_NORTH"),
        ("TOWER_OF_DARKNESS_1", "ISLE_OF_ARMOR_NORTH")])
_tw = [_geo["TOWER_OF_WATERS_%d" % i] for i in range(1, 6)] + [_geo["TOWER_OF_DARKNESS_%d" % i] for i in range(1, 6)]
check(all(any(d.get("to") == ("TOWER_OF_%s_%d" % (t, i + 1)) for d in _geo["TOWER_OF_%s_%d" % (t, i)]["doors"])
          for t in ("WATERS", "DARKNESS") for i in range(1, 5)) and "MASTER_DOJO_2" in {d.get("to") for d in _geo["MASTER_DOJO"]["doors"]},
      "both towers climb floor by floor (1 -> 5); the Master Dojo opens on its yard")
_isle = {k: e for k, e in _geo.items() if e["area"] == "a_wr0201" and e.get("outdoor")}


def _wet_join(a, b):   # (water or ground on both sides of the shared line)
    ea, eb = _isle[a], _isle[b]
    (ax, az), (bx, bz) = ea["origin"], eb["origin"]
    if az + ea["h"] == bz:
        return any(ea["rows"][-1][x - ax] in '.o"' and eb["rows"][0][x - bx] in '.o"' for x in range(max(ax, bx), min(ax + ea["w"], bx + eb["w"])))
    if ax + ea["w"] == bx:
        return any(ea["rows"][z - az][-1] in '.o"' and eb["rows"][z - bz][0] in '.o"' for z in range(max(az, bz), min(az + ea["h"], bz + eb["h"])))
    return False


_seen, _todo = {"ISLE_OF_ARMOR_SOUTH"}, ["ISLE_OF_ARMOR_SOUTH"]
while _todo:
    _k = _todo.pop()
    for _o in _isle:
        if _o not in _seen and (_wet_join(_k, _o) or _wet_join(_o, _k)):
            _seen.add(_o)
            _todo.append(_o)
check(_seen == set(_isle), f"the Isle's 7 maps join over water or ground, the sea all reachable from Armor Station's map ({sorted(set(_isle) - _seen) or 'all'})")
# 12-09 (Jordan: "Sea islands first"): the five sea maps built and walked - each joins its neighbours by the water bike,
# its scene covers every tile you can walk (no hole: it draws in 3D), and every person and hidden item out there is
# reachable from Armor Station on foot or over the water.
_tmj = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_SEAK = {"ISLE_OF_ARMOR": "ISLE_OF_ARMOR_SOUTH", "ISLE_OF_ARMOR_NORTH": "ISLE_OF_ARMOR_NORTH", "ISLE_SEA_WEST": "ISLE_SEA_WEST",
         "ISLE_SEA_NORTH": "ISLE_SEA_NORTH", "ISLE_SEA_SOUTHWEST": "ISLE_SEA_SOUTHWEST", "ISLE_SEA_SOUTH": "ISLE_SEA_SOUTH",
         "ISLE_SEA_SOUTHEAST": "ISLE_SEA_SOUTHEAST"}
check(all(k in _tmj for k in _SEAK), f"the five sea maps are built ({[k for k in _SEAK if k not in _tmj] or 'all'})")
_ways = {k: set(_tmj[k]["exits"].values()) for k in _SEAK if k in _tmj}
check(_ways.get("ISLE_SEA_WEST", set()) >= {"ISLE_SEA_NORTH", "ISLE_OF_ARMOR_NORTH", "ISLE_SEA_SOUTHWEST", "ISLE_OF_ARMOR"}
      and _ways.get("ISLE_OF_ARMOR", set()) >= {"ISLE_SEA_WEST", "ISLE_SEA_SOUTHWEST", "ISLE_SEA_SOUTH", "ISLE_SEA_SOUTHEAST"}
      and _ways.get("ISLE_SEA_SOUTHEAST", set()) >= {"ISLE_OF_ARMOR_NORTH", "ISLE_OF_ARMOR", "ISLE_SEA_SOUTH"},
      f"each sea map's ways out lead to its neighbours ({_ways.get('ISLE_SEA_WEST')})")
_sp = json.load(open("assets/data/galar_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_miss = [(k, v) for k in _SEAK if k in _tmj for v in set(_tmj[k]["exits"].values())
         if v in _SEAK and not any(o.get("action") == "EXIT" and o.get("target_area") == v for o in _sp[k]["route_menu"])]
check(not _miss, f"every crossing between them has its way out in the area data (the walker leaves by it) {_miss[:3]}")
_wh = {}
for _k in _SEAK:
    if _k.startswith("ISLE_SEA") and _k in _tmj:
        _s3 = _scene(_geo[_k])
        _wt = [(x, y) for y, r in enumerate(_tmj[_k]["art"]) for x, c in enumerate(r) if c not in "cD" and not c.isupper()]
        _wh[_k] = len(_s3.holes([(x, int(round(_s3.wz(x, y)))) for x, y in _wt]))
check(len(_wh) == 5 and not any(_wh.values()), f"every walkable sea tile has its scene under it - the sea maps draw in 3D ({_wh})")
_wo = set('.=s"f<>^vNw+-Xobuapedx%$/n,[]{}:|;1345689hjkqgilty')
_world = {}
for _k, _gk in _SEAK.items():
    _ox, _oz = _geo[_gk]["origin"]
    for _y, _r in enumerate(_tmj[_k]["art"]):
        for _x, _c in enumerate(_r):
            _world[(_x + _ox, _y + _oz)] = _c
_ox, _oz = _geo["ISLE_OF_ARMOR_SOUTH"]["origin"]
_sd = next((d["x"], d["y"]) for d in _geo["ISLE_OF_ARMOR_SOUTH"]["doors"] if "STATION" in str(d.get("to")))
_st = (_sd[0] + _ox, _sd[1] + 1 + _oz)
_rs, _rq = {_st}, [_st]
while _rq:
    _x, _y = _rq.pop()
    for _n in ((_x + 1, _y), (_x - 1, _y), (_x, _y + 1), (_x, _y - 1)):
        if _n not in _rs and _world.get(_n) in _wo and _world[_n] not in "NX":
            _rs.add(_n)
            _rq.append(_n)
_near = lambda p: any((p[0] + a, p[1] + b) in _rs for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))   # noqa: E731
_lost, _count = [], 0
for _k, _gk in _SEAK.items():
    _ox, _oz = _geo[_gk]["origin"]
    _things = [tuple(map(int, xy.split(","))) for xy in (_tmj[_k].get("hidden") or {})]
    _things += [(x, y) for y, r in enumerate(_tmj[_k]["art"]) for x, c in enumerate(r) if c == "N"]
    _count += len(_things)
    _lost += [(_k, t) for t in _things if not _near((t[0] + _ox, t[1] + _oz))]
check(_count > 400 and not _lost, f"all {_count} people and hidden items on the Isle and its seas reachable from Armor Station {_lost[:4]}")
# (12-09: Shield's 57 item balls there, contents from Bulbapedia's area pages; counted in the reach above)
_iballs = [p for _k in _SEAK for p in _tmj[_k]["people"] if isinstance(p, dict)
           and str(p.get("flag_condition", "")).startswith("not gl_ioa_ball_")]
_tmk = json.load(open("assets/data/tms.json", encoding="utf-8"))
_odd = [p["event"]["gift_item"] for p in _iballs if any(k.startswith("TM") and k not in _tmk for k in p["event"]["gift_item"])]
check(len(_iballs) == 57 and not _odd and len({p["event"]["flag"] for p in _iballs}) == 57,
      f"the Isle's 57 item balls, each its own flag, every TR a TM of ours ({len(_iballs)}, {_odd[:2]})")
# (12-09: the balls out over the water, by the bike's water mode - the Lake of Outrage's three, Bridge Field's and Dusty
#  Bowl's island TMs, Galar Mine No. 2's TM53 beyond its ponds)
_wf = {p["event"]["flag"] for _k in ("WILD_AREA_NORTH", "GALAR_MINE_NO_2") for p in _tmj[_k]["people"] if isinstance(p, dict)
       and p.get("text") == "Item ball"}
_wwant = {"gl_wn_tm65", "gl_wn_sash", "gl_wn_vest", "gl_wn_tm75", "gl_wn_tm73", "gl_m2_tm53"}
check(_wwant <= _wf, f"the water-locked balls are placed: the Lake of Outrage, the two islands, the mine's TM53 ({sorted(_wwant - _wf)})")
# (12-09: the Crown Tundra's 68 item balls at Shield's spots, contents and spots from Serebii's PokeEarth pages; TR44
#  Cosmic Power left out - no such TM here. Every ball next to a walkable tile, every item one the game knows, and the
#  two pots (new to the game) evolve Sinistea)
from src.pokemon import items as _itl
_tb, _tbad = [], []
for _k in ("CROWN_TUNDRA", "CROWN_TUNDRA_SOUTH", "CROWN_TUNDRA_EAST"):
    _art = _tmj[_k]["art"]
    _ns = sorted((y, x) for y, r in enumerate(_art) for x, c in enumerate(r) if c == "N")
    for (_y, _x), _p in zip(_ns, _tmj[_k]["people"]):
        if isinstance(_p, dict) and str(_p.get("flag_condition", "")).startswith("not gl_ct_ball_"):
            _tb.append(_p)
            if not any(0 <= _y + b < len(_art) and 0 <= _x + a < len(_art[0]) and _art[_y + b][_x + a] in _wo
                       and _art[_y + b][_x + a] != "N" for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                _tbad.append((_k, _x, _y))
_tunk = sorted({k for p in _tb for k in p["event"]["gift_item"] if (k not in _tmk if k.startswith("TM") else not _itl.describe(k))})
check(len(_tb) == 68 and len({p["event"]["flag"] for p in _tb}) == 68 and not _tbad and not _tunk,
      f"the Crown Tundra's 68 item balls, own flags, each by a walkable tile, every item known ({len(_tb)}, {_tbad[:3]}, {_tunk})")
_evi = g.loader.evolution_map.get("EVOLUTION_ITEMS", {})
check(all(_evi.get(k, {}).get("SINISTEA") == "POLTEAGEIST" for k in ("CRACKED_POT", "CHIPPED_POT")),
      "the Cracked Pot and the Chipped Pot evolve Sinistea into Polteageist")

print("13) batch 11: the Crown Tundra (the v1.3.2 update) - three maps, the station, Freezington, Max Lair, the shrine, the ruins")
_field_batch("a_wr0301", 3, 1, least=3000)
_rooms([("CROWN_TUNDRA_STATION", "CROWN_TUNDRA_NORTH"), ("FREEZINGTON_HOUSE_1", "CROWN_TUNDRA_NORTH"), ("MAX_LAIR", "CROWN_TUNDRA_NORTH"),
        ("CROWN_SHRINE", "CROWN_TUNDRA_NORTH"), ("ICEBERG_RUINS", "CROWN_TUNDRA_NORTH"), ("ROCK_PEAK_RUINS", "CROWN_TUNDRA_SOUTH"),
        ("IRON_RUINS", "CROWN_TUNDRA_SOUTH"), ("SPLIT_DECISION_RUINS", "CROWN_TUNDRA_EAST")])

print("14) Shield's own battle stages (swbattlebg): assets/graphics/battle_bg/GALAR")
_bix = json.load(open(os.path.join("assets", "graphics", "battle_bg", "GALAR", "index.json"), encoding="utf-8"))
_bfs = [v for e in list(_bix["areas"].values()) + [_bix["terrain"]] for v in ([e] if isinstance(e, str) else e.values()) for v in (v if isinstance(v, list) else [v])]
check(len(_bix["areas"]) >= 30 and all(os.path.isfile(os.path.join("assets", "graphics", "battle_bg", "GALAR", f)) for f in _bfs) and _bix.get("platforms") is True,
      f"{len(_bix['areas'])} areas pick a stage, every picture there, platforms drawn under both sides (Jordan 12-06)")
check(all(isinstance(_bix["areas"][t], dict) and _bix["areas"][t].get("gym") and _bix["areas"][t].get("leader") for t in
          ("TURFFIELD", "HULBURY", "MOTOSTOKE", "STOW_ON_SIDE", "BALLONLEA", "CIRCHESTER", "SPIKEMUTH", "HAMMERLOCKE")),
      "each Gym town: its trainers' arena and its Leader's stage")
_pt = _bix.get("parts") or {}
_tmb = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_tmb = _tmb.get("maps", _tmb)
check(set(_pt) >= {"ISLE_OF_ARMOR", "ISLE_OF_ARMOR_NORTH"} and all(
      [len(r) for r in p["rows"]] == [len(r) for r in _tmb[k]["art"]] and set(p["pics"].values()) <= set(os.listdir(os.path.join("assets", "graphics", "battle_bg", "GALAR")))
      for k, p in _pt.items()), f"Shield's stage per zone (12-07): {sorted(_pt)} - rows the map's size, every picture there")
from src.world import battle_bg as _bbg   # (where you stand on the Isle: the zone's stage, the tower's own in a tower)
_ipr = _pt["ISLE_OF_ARMOR_NORTH"]
_ich = {v: k for k, v in _ipr["pics"].items()}
_ispot = lambda s: next((x, y) for y, r in enumerate(_ipr["rows"]) for x, c in enumerate(r) if c == _ich[s])   # noqa: E731
_irun = type("R", (), {})()
_irun.recipe, _irun.index = {"art": {"room_floors": {"darkness_1": 3}, "outdoor_floors": 1}}, 0
_ist = type("S", (), {})()
_ist.run = _irun
_iwas, _iroom = g.current_state, getattr(g, "walk_town_room", None)
g.current_state, g.walk_town_room = _ist, None
_igot = []
for _s in ("a_btl57_wr02.jpg", "a_btl78_wr02.jpg", "a_btl53_wr02.jpg"):
    _irun.player = _ispot(_s)
    _igot.append(os.path.basename(_bbg.pick(g, "ISLE_OF_ARMOR_NORTH", water=False) or ""))
_irun.index = 3
_igot.append(os.path.basename(_bbg.pick(g, "ISLE_OF_ARMOR_NORTH", trainer=True, water=False) or ""))
_irun.index = 0
_igot.append(os.path.basename(_bbg.pick(g, "ISLE_OF_ARMOR_NORTH", water=True) or ""))
g.current_state, g.walk_town_room = _iwas, _iroom
check(_igot == ["a_btl57_wr02.jpg", "a_btl78_wr02.jpg", "a_btl53_wr02.jpg", "a_btl51_i0201.jpg", "a_btl77_wr02.jpg"],
      f"Isle North by where you stand: each zone's own stage; a Tower of Darkness floor its own; on the water the sea ({_igot})")

print("15) Shield's own camera angles (12-06, Jordan: their angles; 13 m back outdoors, the Wild Area ours, rooms as now)")
_tmj = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_tmj = _tmj.get("maps", _tmj)
_withcam = [k for k, v in _geo.items() if (_cams.get(k) or {}).get("zones")]
check(len(_withcam) >= 190, f"{len(_withcam)} of {len(_geo)} Galar maps carry Shield's camera zones")
_room1 = next(k for k in _cams if not _geo[k]["outdoor"])
check(_cams["POSTWICK"]["dist"] == 6.5 and _cams["ROUTE_1"]["dist"] == 6.5 and _cams["WILD_AREA_SOUTH"]["dist"] == 8.5
      and "dist" not in _cams[_room1], f"distance: 6.5 tiles (13 m) in towns and on routes, 8.5 (ours) in the Wild Area, rooms as now ({_room1})")
check(_l3.zone_cam(_cams["CROWN_TUNDRA_NORTH"], 10, 10) == (15.0, 8.5), "the Isle / Tundra (the update's resident not read): the Wild Area's camera")
_hz = _cams["HULBURY"]
_one = next(z for z in _hz["zones"] if len(z["pitch"]) == 1 and z["pri"] == 0)
_t = _one["tris"][0]
_got = _l3.zone_cam(_hz, sum(p[0] for p in _t) / 3, sum(p[1] for p in _t) / 3)
check(_got[1] == 6.5 and _got[0] is not None, f"Hulbury: inside a zone, a zone's own angle ({_got}, {_one['pitch']})")
_bl = next(z for zs in _cams.values() for z in zs["zones"] if len(z["pitch"]) == 2 and abs(z["pitch"][0] - z["pitch"][1]) > 2
           and {p[2] for t in z["tris"] for p in t} == {0.0, 1.0})
_pts = [p for t in _bl["tris"] for p in t]
_a = next(p for p in _pts if p[2] == 0); _b = next(p for p in _pts if p[2] == 1)
_pa, _pb = _l3.zone_cam({"zones": [_bl]}, _a[0], _a[1])[0], _l3.zone_cam({"zones": [_bl]}, _b[0], _b[1])[0]
check(abs(_pa - _bl["pitch"][0]) < 0.01 and abs(_pb - _bl["pitch"][1]) < 0.01, f"a blend zone: its first angle at one side, its second at the other ({_pa}, {_pb}, {_bl['pitch']})")
check(bool(_tmj["POSTWICK"].get("cam", {}).get("zones")) and any((r or {}).get("cam") for r in (_tmj["HULBURY"].get("rooms") or {}).values()),
      "the walked maps carry them (town_maps.json: Postwick, Hulbury's rooms)")
_c1 = _l3.play_cam(10.5, 0.0, 10.5, None, 0.0, zone=(12.0, 6.5)); _c0 = _l3.play_cam(10.5, 0.0, 10.5, None, 0.0)
check(math.dist(_c1["eye"], (10.5, 1.3, 8.5)) < math.dist(_c0["eye"], (10.5, 1.3, 8.5)) and _c1["eye"][1] < _c0["eye"][1],
      f"play_cam with a zone: closer and lower than THIRD ({[round(v, 2) for v in _c1['eye']]} vs {[round(v, 2) for v in _c0['eye']]})")
for _key, _nm in (("POSTWICK", "postwick"), ("HULBURY", "hulbury"), ("ROUTE_1", "route1"), ("WILD_AREA_SOUTH", "wild_south")):
    _gm = _geo[_key]; _sc = _scene(_gm)
    _open_t = [(x, y) for y, r in enumerate(_gm["rows"]) for x, c in enumerate(r) if c == "."]
    _x, _y = min(_open_t, key=lambda p: (p[0] - _gm["w"] / 2) ** 2 + (p[1] - _gm["h"] / 2) ** 2)
    _z = _l3.zone_cam(_cams[_key], _x + 0.5, _y + 0.5)
    _py = float(_sc.bdhc[_y, _x, 0])
    pygame.image.save(_sc.render((640, 360), _l3.play_cam(_x + 0.5, _py, _y + 0.5, _sc, 0.0, zone=_z)), f"dev/checks/out/galar_cam_{_nm}.png")
    pygame.image.save(_sc.render((640, 360), _l3.play_cam(_x + 0.5, _py, _y + 0.5, _sc, 0.0)), f"dev/checks/out/galar_cam_{_nm}_old.png")
    print(f"   ({_key} at {(_x, _y)}: {_z})")

# (12-07, World Brain's sky batch: Shield's own field sky behind the 3D view - its sky dome's cloud ring (skybox.gfpak) on the
#  day colours most field areas share (lightpreset.gfpak), baked to assets/3d/galar/_sky.png by galar_rom_tools/swsky.py)
_skyp = os.path.join("assets", "3d", "galar", "_sky.png")
_skyi = pygame.image.load(_skyp) if os.path.exists(_skyp) else None
_top = [tuple(_skyi.get_at((x, 8)))[:3] for x in range(0, 2048, 64)] if _skyi else []
_hz = [tuple(_skyi.get_at((x, 470)))[:3] for x in range(0, 2048, 64)] if _skyi else []
check(_skyi is not None and _skyi.get_size() == (2048, 512) and all(p[2] > 200 and p[2] > p[0] + 150 for p in _top)
      and all(min(p) > 150 for p in _hz),
      f"Galar's sky picture: Shield's blue crown over a pale haze below the horizon ({_top[:1]}, {_hz[:1]})")
_ring = [tuple(_skyi.get_at((x, y)))[:3] for x in range(0, 2048, 8) for y in range(280, 420, 6)] if _skyi else []
_cl = [p for p in _ring if max(p) - min(p) < 40 and min(p) > 120]
check(len(_cl) > len(_ring) // 10, f"its cloud ring round the horizon (the game's cloud01, 7 times round): {len(_cl)} / {len(_ring)} cloud")
for _key, _nm in (("WILD_AREA_SOUTH", "wild_south"), ("POSTWICK", "postwick")):
    _gm = _geo[_key]; _sc = _scene(_gm)
    _open_t = [(x, y) for y, r in enumerate(_gm["rows"]) for x, c in enumerate(r) if c == "."]
    _x, _y = min(_open_t, key=lambda p: (p[0] - _gm["w"] / 2) ** 2 + (p[1] - _gm["h"] / 2) ** 2)
    _cam = _l3.play_cam(_x + 0.5, float(_sc.bdhc[_y, _x, 0]), _y + 0.5, _sc, 0.0, zone=_l3.zone_cam(_cams.get(_key), _x + 0.5, _y + 0.5))
    _pic = _sc.render((640, 360), _cam)
    pygame.image.save(_pic, f"dev/checks/out/galar_sky_{_nm}.png")
    _px = [tuple(_pic.get_at((x, y)))[:3] for x in range(0, 640, 8) for y in range(0, 60, 4)]
    _flatpx = [tuple(_sc.render((96, 64), _cam, backdrop=False).get_at((x, y)))[:3] for x in range(0, 96, 4) for y in range(0, 10, 2)]
    check(bool(_sc.sky_pic) and (150, 190, 235) not in _px and (150, 190, 235) in _flatpx,
          f"{_key}: the sky picture behind the scene, the flat colour only with backdrop=False (edge tests)")

print(f"\n##### {len(fails)} failures")
