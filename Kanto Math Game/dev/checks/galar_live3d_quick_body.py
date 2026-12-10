# Galar's live 3D view, quick (Checks 12-09, Jordan picked the Unova route: galar_live3d is tagged long and runs only
# when named; region:galar runs this). The full suite's checks on one map per camera kind: an outdoor 13 m route
# (Route 1), a Wild Area map (south), a sea map by the water bike (ISLE_SEA_WEST), an item-ball map (the Isle's north),
# a room (7 tiles: the player's house); the Isle's joins, reach and item balls as data, one sea map's holes; the
# camera angles. Run galar_live3d by name after a change to the export, live3d or the Isle's maps.
#   bash dev/checks/run.sh galar_live3d_quick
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

print("1) the scene format; the camera behind you, four ways: Route 1, the Wild Area, a sea map, the Isle's north")
_pw = _geo["POSTWICK"]
_d = _np.load("assets/3d/galar/G_POSTWICK.npz")
check(_d["bdhc"].shape[:2] == (_pw["h"], _pw["w"]), f"G_POSTWICK: its floor is the map's size ({_pw['w']} x {_pw['h']})")
os.makedirs("dev/checks/out", exist_ok=True)
_WAYS = {"n": (0, -1), "e": (1, 0), "s": (0, 1), "w": (-1, 0)}
_SKY_MAX = {"ROUTE_5": 0.25, "ROUTE_6": 0.3, "ROUTE_10": 0.6}   # (batch 8: Route 10's middle stands on a snow ledge; west and south look down past its edge, where Shield holds nothing)
# (batch 6: Route 6 starts on the bridge off Hammerlocke's west gate - 0.28 east)   # (batch 4: Route 5 is a viaduct high over the land, and Shield's file holds no ground or sea
                               #  south of it - only the game's sky; 0.21 looking east along it)
_TOWNS = ("POSTWICK", "WEDGEHURST", "MOTOSTOKE", "TURFFIELD", "HULBURY", "HAMMERLOCKE", "STOW_ON_SIDE", "BALLONLEA", "CIRCHESTER", "SPIKEMUTH", "WYNDON")   # (area_type town: third_cam.fixed - the camera never turns there)
for _key, _nm in (("ROUTE_1", "route1"), ("WILD_AREA_SOUTH", "wild_south"), ("ISLE_SEA_WEST", "isle_sea_west"),
                  ("ISLE_OF_ARMOR_NORTH", "isle_north")):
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

print("2) a room (7 tiles), its door paired with the map outside")
_rooms([("PLAYER_HOUSE", "POSTWICK")])

print("3) the Isle of Armor and its seas as data: joins, ways out, reach from Armor Station, the item balls")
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
    if _k == "ISLE_SEA_WEST":
        _s3 = _scene(_geo[_k])
        _wt = [(x, y) for y, r in enumerate(_tmj[_k]["art"]) for x, c in enumerate(r) if c not in "cD" and not c.isupper()]
        _wh[_k] = len(_s3.holes([(x, int(round(_s3.wz(x, y)))) for x, y in _wt]))
check(len(_wh) == 1 and not any(_wh.values()), f"(one sea map) every walkable sea tile has its scene under it - the sea maps draw in 3D ({_wh})")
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

print("4) Shield's own camera angles (12-06, Jordan: their angles; 13 m back outdoors, the Wild Area ours, rooms as now)")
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

print(f"\n##### {len(fails)} failures")
