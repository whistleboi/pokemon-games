# The live 3D camera (Jordan 11-20, Castelia: "the camera does not tilt" -> "Live 3D camera"; "follow the curve"):
# Black 2's models drawn every frame from its own camera for each place, following you; on the avenue the camera
# circles the city's middle and your keys follow the road's bend. Needs moderngl and an OpenGL 3.3 card: without them
# this suite says so and stops (the game then keeps its baked pictures).
#   bash dev/checks/run.sh unova_live3d
import json
from src.states.overworld import CityState
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import live3d

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
story.story_flags["unova_version"] = "BLACK_2"
story.starting_region = "UNOVA"
for _a in ("CASTELIA_CITY",):
    story.story_flags["visited_" + _a] = True


def settle(n=60):
    for _ in range(n):
        st = g.current_state
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False):
            st.dialogue_box.advance()
        st.update(); st.draw()


def town(room=None, at=None):
    g.story_manager.current_area_key = "CASTELIA_CITY"
    g.walk_town_pos = ("CASTELIA_CITY", at, (0, 1)) if at else None
    g.walk_town_room = ("CASTELIA_CITY", room) if room else None
    g.change_state(CityState(g)); settle()
    t = g.current_state
    if room and getattr(t, "room", None) != room:
        t._go(room, None); settle()
    if at:
        t.player = t.anim_from = t.partner = t.partner_from = at; t._remember(); t._live_yaw = None; settle(5)
    return g.current_state


def walk(dx, dy, n):
    """n steps that way on the map (12-06: not by the arrows, which go by where you face now)."""
    out = []
    for _ in range(n):
        settle(1); g.current_state.step(dx, dy); settle(16)
        out.append(tuple(g.current_state.player))
    return out


print("1) the scenes: Black 2's models and cameras, exported")
if not live3d.available(g):
    print("   (no moderngl / OpenGL 3.3 card here: the live camera is off, the baked pictures stay)")
    print(f"##### {len(fails)} failures")
    raise SystemExit
for z in (28, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40):
    check(live3d.has_scene(g, z), f"zone {z}: its 3D scene is in assets/b2_3d")
sc = live3d.scene(g, 31)
check(sc is not None and len(sc.parts) > 20 and sc.cam is not None and abs(float(sc.cam[0]) - 38.0) < 0.5,
      f"Gym Street: its models and Black 2's camera 8 (38 degrees) ({None if sc is None else [round(float(v), 1) for v in sc.cam]})")

import numpy as np
sc = live3d.scene(g, 30)   # (the plaza: what the export left out, put back, 11-21)
kinds = [k for k, _t, _v in sc.parts]
check(kinds.count(3) >= 5, f"the plaza's lamp glows are light sheets, drawn faint ({kinds.count(3)})")
_c = [float(v) for v in sc.cam]
_img = sc.render((480, 360), live3d.follow(21.5, -0.3, 30.5, _c[0], _c[1], 0, _c[2]))
_px = pygame.surfarray.array3d(_img).reshape(-1, 3)
check(not np.all(_px == live3d.KEY, axis=1).any(), "no atlas key colour (magenta) on screen")
_cream = (_px[:, 0] > 245) & (_px[:, 1] > 236) & (_px[:, 2] > 185) & (_px[:, 2] < 210)
check(_cream.mean() < 0.01, f"no solid cream wedges where the lamps' glows are ({_cream.mean():.3f} of the picture)")

print("2) a street: drawn live, the camera following you")
t = town("gym_street", (21, 50))
check(isinstance(t, _WTS) and t._live() is not None, "Gym Street is drawn live")
walk(0, 1, 4)
for _ in range(60):   # (the camera swings round behind you a little at a time)
    g.current_state.update(); g.current_state.draw()
t = g.current_state
c2 = t._live_cam()
_f = tuple(t.facing)
_px, _pz = t.player[0] + 0.5, t.player[1] + 0.5
check(_f == (0, 1) and c2["eye"][2] - _pz > 1 and abs(c2["eye"][0] - _px) < 0.5,
      f"walking south in a town, the camera stays south of you looking north (12-06, Jordan: towns and indoors north-south) ({c2['eye']}, you at {t.player})")
pygame.image.save(pygame.display.get_surface(), f"{S}/live3d_01_street.png")
v = t._view()
tile = t._tile_at((v.centerx, v.bottom - 20))
check(tile is not None and tile[1] >= t.player[1],
      f"a tap low on the screen picks a tile south of you, the camera's side ({tile}, you at {t.player} facing {_f})")
pygame.image.save(pygame.display.get_surface(), f"{S}/live3d_02_avenue_pre.png")

print("3) the avenue, a town: the camera south of you looking north whichever way you face (12-06); the arrows by the screen")
t = town(None, (64, 67))
settle(40)
t.facing = (0, -1); t._tp_yaw = None; settle(30)
_c = g.current_state._live_cam()
check(_c["eye"][2] > _c["target"][2] and abs(_c["eye"][0] - _c["target"][0]) < 0.5 and t._live_yaw is not None,
      f"facing north: the camera south of you, looking north (eye {tuple(round(v, 1) for v in _c['eye'])})")
_t0 = tuple(t.player)
t.step(-1, 0, by_key=True); settle(20)
check(tuple(t.facing) == (-1, 0), f"left: you turn left - west, facing north ({tuple(t.facing)})")
t.step(0, -1, by_key=True); settle(20)
check(tuple(t.facing) == (0, -1), f"up: you walk north, up the screen ({tuple(t.facing)}, {_t0} -> {tuple(t.player)})")
_c = g.current_state._live_cam()
check(_c["eye"][2] > _c["target"][2] and abs(_c["eye"][0] - _c["target"][0]) < 0.5, f"...the camera still looking north (eye {tuple(round(v, 1) for v in _c['eye'])})")
path = [tuple(t.player)]
pygame.image.save(pygame.display.get_surface(), f"{S}/live3d_02_avenue.png")
print("3b) in a town you're drawn facing the way you face, the camera looking north (12-06)")
t = town(None, (34, 74)); settle(60)
for key in ((-1, 0), (0, -1), (1, 0), (0, 1)):
    t.facing = key; t._tp_yaw = None; settle(10); t = g.current_state
    check(t._live_me_face() == key, f"facing {key}: drawn that way ({t._live_me_face()})")
t = town(None, (34, 74)); settle(60)   # (on the bend, clear of doors: "up" by a doorway now walks in, 11-21)
start = tuple(t.player)
_open = [(start[0] + dx, start[1] + dy) for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)) if t._open((start[0] + dx, start[1] + dy))]
goal = _open[0]
t.walk_goal = goal; settle(30)
check(tuple(g.current_state.player) == goal, f"a tapped tile next to you, on the bend: you step straight onto it ({start} -> {goal}: at {tuple(g.current_state.player)})")
t = town(None, (34, 74)); settle(60)   # (on the bend, clear of doors: "up" by a doorway now walks in, 11-21)
far = (30, 65)
t.walk_goal = far; settle(400)
check(tuple(g.current_state.player) == far, f"a tapped tile up the west side: you walk there ({far}: at {tuple(g.current_state.player)})")

live3d.ALLOW_HOLES = False

print("3c) out of the Center, the Battle Company, Passerby Analytics: back at their door (Jordan 11-21: sent to the entry stairs)")
for door, room in (((64, 66), "center"), ((39, 69), "battle_co"), ((26, 45), "passerby")):
    t = town(None, (door[0], door[1] + 1))
    t._go(room, "OUT:%d,%d" % door); settle(5); t = g.current_state
    way = next(xy for xy, v in t.exits.items() if v == "ROOM:MAIN")
    t._leave("ROOM:MAIN"); settle(5); t = g.current_state
    check(t.room is None and abs(t.player[0] - door[0]) + abs(t.player[1] - door[1]) <= 2,
          f"out of {room}: by its door {door} ({tuple(t.player)})")

print("4) a scene's zoom, shadows, the Options switch, no numpy (11-21)")
t = town("gym_street", (21, 50))
d0 = abs(t._live_cam()["eye"][1] - t._live_cam()["target"][1])
t.npc_zoom(1.25); settle(120)
d1 = abs(t._live_cam()["eye"][1] - t._live_cam()["target"][1])
check(abs(d1 - d0) < 0.01, f"a scene's zoom leaves the camera where it is: Hisui's one camera, 12-01 ({d0:.1f} -> {d1:.1f} tiles up)")
t.npc_zoom(None); settle(120)
check(getattr(t, "shadows", False), "an oval under everyone's feet, in the scene too")
from src.core import settings
check("live3d" not in settings.DEFAULTS and t._live(), "3D only (Jordan 11-24): no 3D camera setting, and the scene stays live")
from src.states.systems.options import OptionsState
o = OptionsState(g, t, lambda: None)
o.tab = o.tabs.index("SCREEN & SOUND")
check(not any(r[0] == "3D camera" for r in o.rows()), "Options, SCREEN & SOUND: no 3D camera (Flat) row")
_np, live3d.np = live3d.np, None   # (a Python without numpy: flat, never a crash)
t = town("plaza", (21, 30))
check(t.room == "plaza" and t._live() is None, "no numpy: the plaza loads and draws flat")
live3d.np = _np
t = town("prime_pier", (16, 20)); settle(5)
pygame.image.save(pygame.display.get_surface(), f"{S}/live3d_03_pier.png")
t = town("plaza", (21, 30)); settle(5)
pygame.image.save(pygame.display.get_surface(), f"{S}/live3d_04_plaza.png")

print("5) the checks-only switch off: the plain tile drawing, no crash")
g.live3d = False
t = town("gym_street", (21, 50))
check(t._live() is None, "with the live camera switched off (checks only), the map still loads and draws")
g.live3d = True
print("5) the avenue's street mouths (Jordan 11-21: fell under the road there, couldn't get into the streets)")
live3d.ALLOW_HOLES = False
t = town(None, (64, 67))
_m = t.town_map
_ex = {}
for _y, _r in enumerate(_m["art"]):
    for _x, _c in enumerate(_r):
        if _c in _m["exits"]:
            _ex.setdefault(_m["exits"][_c], []).append((_x, _y))
_sc = t._live()[0]
_lift, _lk = t._live()[1].get("lift") or [], float(t._live()[1].get("lift_k") or 1.0) or 1.0
_near = lambda x, y: float(_lift[y][x]) / _lk + float(t._live()[1].get("base") or 0.0) if 0 <= y < len(_lift) and 0 <= x < len(_lift[y]) else None
# (the street surface nearest the place's own heights, not an awning or ledge over it: 11-21)
_low = [(x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r)
        if c == "." and _sc.surfaces(x, y) and min(abs(t._live_height(x, y) - v) for v in _sc.surfaces(x, y)) > 0.05]
_land = lambda ys: min([v for v in ys if v > -1.0] or [99.0])   # (the lowest surface that isn't the sea)
_awning = [(x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r)
           if c == "." and _sc._top(x, y, "_kind0", _land) is not None and abs(_near(x, y) or 0) < 1.0
           and t._live_height(x, y) - _sc._top(x, y, "_kind0", _land) > 1.5]   # (on top of something, the street right under it)
check(not _awning, f"nobody stands on an awning or ledge over the avenue: {_awning[:6]}")
check(not _low, f"you stand on the 3D road on every avenue tile (the steps down to the docks too: {_low[:6]})")
for _room in ("ROOM:mode_street", "ROOM:castelia_street", "ROOM:narrow_street", "ROOM:gym_street"):
    t = town(None, (64, 67))   # (back on the avenue each time)
    _tiles = sorted(_ex.get(_room, []))
    _in = None
    for _t in _tiles:
        for _dx, _dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            _s = (_t[0] - _dx, _t[1] - _dy)
            if _in or not t._open(_s) or _s in t.exits:
                continue
            for _key in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                t = town(None, _s)
                settle(1)
                try:
                    t.step(*_key, by_key=True)
                except TypeError:
                    t.step(*_key)
                settle(20)
                if getattr(g.current_state, "room", None) == _room[5:]:
                    _in = (_s, _key)
                    break
    check(_in is not None, f"into {_room[5:]} from the avenue with an arrow key ({_in})")

# 11-21: walking a side street keeps you on its road: no awning, planter or roof underfoot, no hop between tiles
for _room in ("mode_street", "castelia_street", "narrow_street", "gym_street", "route4_street"):
    t = town(_room)
    if not t._live():
        continue
    _H = {(x, y): t._live_height(x, y) for y in range(t.h) for x in range(t.w) if t.rows[y][x] != "#"}
    _hop = [(p, q) for p in _H for q in ((p[0] + 1, p[1]), (p[0], p[1] + 1)) if q in _H and abs(_H[p] - _H[q]) > 0.7]
    check(not _hop, f"{_room}: no sudden step between neighbouring tiles ({_hop[:4]})")
    for _p, _who in t.people.items():
        if "cone" in str(_who).lower():
            check(_H.get(_p, t._live_height(*_p)) < 1.0, f"the Casteliacone seller stands in the street, not on her awning ({round(t._live_height(*_p), 2)})")

# 11-21 (Jordan: "camera angles inside of buildings"): every Castelia room drawn from Black 2's own interior camera
import json as _json
_cm = _json.load(open("assets/town_maps.json", encoding="utf-8"))["CASTELIA_CITY"]["rooms"]
_flat = []
for _room, _r in _cm.items():
    if not str(((_r.get("roofs") or {}).get("_picture") or {}).get("f") or "").startswith("b2_ground/"):
        continue
    t = town(_room)
    if not t._live():
        _flat.append(_room)
check(not _flat, f"every Castelia room in the live 3D view (not the flat picture): {_flat}")
t = town("studio")
check(t._live() and t._live()[0].indoor and not live3d.scene(g, 28).indoor, "a room is drawn on black, the streets under the sky")
for _room, _lv in (("gym", 0.0), ("gym_10", 10.0), ("gym_20", 20.0)):
    t = town(_room)
    _op = [(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))]
    _off = [p for p in _op if abs(t._live_height(*p) - _lv) > 0.6]
    check(t._live() and not _off, f"the Gym's {_room}: you stand on its own floor ({_lv}) everywhere ({_off[:4]})")

# 11-21 (Jordan: "entering the castelia pokemon center, It entered me behind the counter of the pokemart and I am now stuck")
t = town(None, (64, 67))
_door = next(d for d, k in t.doors.items() if k == "center")
t._enter(_door); settle(5)
t = g.current_state
check(getattr(t, "room", None) == "center" and t._reaches_out(tuple(t.player)) and t.player[1] >= 17,
      f"in by the Center's door: just inside it, free to walk out ({getattr(t, 'room', None)}, {t.player})")
g.walk_town_pos, g.walk_town_room = ("CASTELIA_CITY", (12, 17), (0, 1)), ("CASTELIA_CITY", "center")
g.change_state(CityState(g)); settle()
t = g.current_state
check(t.room == "center" and t._reaches_out(tuple(t.player)), f"a spot saved shut in behind the Mart counter: back at the Center's door ({t.player})")

# 11-30: every walked Unova place - today's and two years ago's, any zone number (the check below skips zones under 427) - has
#  its zone's live 3D scene (export3d.py: b2_3d / w1_3d). Batches 12c and 13 had left 60 out, drawn flat.
import re as _re3
_all_unova = set(_json.load(open("assets/unova_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"])
_NOT_YET_3D = {}   # (11-30: Route 18 was here till its slopes were read: the map's "slopes")
_need = []
for _area, _m in _json.load(open("assets/town_maps.json", encoding="utf-8")).items():
    if not isinstance(_m, dict) or not (_area.startswith("PAST_") or _area in _all_unova):
        continue
    for _rn, _r in [(None, _m)] + list((_m.get("rooms") or {}).items()):
        _f = str(((_r.get("roofs") or {}).get("_picture") or {}).get("f") or "") if isinstance(_r, dict) else ""
        _mm = _re3.match(r"(b2|w1)_ground/(\d+)\.png$", _f)
        if _mm and _mm.group(1) + ":" + _mm.group(2) not in _NOT_YET_3D and not os.path.isfile(os.path.join("assets", _mm.group(1) + "_3d", _mm.group(2) + ".npz")):
            _need.append(_area + ("/" + _rn if _rn else "") + ":" + _mm.group(2))
check(not _need, f"every walked Unova place has its zone's live 3D scene, today's and the past's ({len(_need)}: {_need[:6]})")

# 11-21 (Jordan: "Do the three live 3D todos for the earlier Unova places"): every Unova place built before Castelia
import os as _os
import numpy as _np


def _inward(c, tiles):
    """The way from tile c toward the middle of tiles (the camera behind you looks into the place)."""
    mx = sum(p[0] for p in tiles) / len(tiles); my = sum(p[1] for p in tiles) / len(tiles)
    dx, dy = mx - c[0], my - c[1]
    return ((1 if dx > 0 else -1), 0) if abs(dx) >= abs(dy) else (0, (1 if dy > 0 else -1))


def place(area, room=None, at=None):
    story.current_area_key = area
    story.story_flags["visited_" + area] = True
    g.walk_town_pos = None
    g.walk_town_room = (area, room) if room else None
    g.change_state(CityState(g)); settle(4)
    t = g.current_state
    if room and getattr(t, "room", None) != room:
        t._go(room, None); settle(3)
        t = g.current_state
    if at:
        t.player = t.anim_from = t.partner = t.partner_from = at; t._remember(); t._live_yaw = None; settle(12)
    return g.current_state


_all = _json.load(open("assets/town_maps.json", encoding="utf-8"))
# (12-07: Black 2's sky picture now fills past the scene (b2sky.py); the corner tests look for the flat sky colour there,
#  so they draw without it - Scene.render(backdrop=False), as Scene._uncovered does)
_render0 = live3d.Scene.render
live3d.Scene.render = lambda self, *a, **k: _render0(self, *a, **dict(k, backdrop=False))
_flatp, _holed, _skyp = [], [], []
for _area, _m in _all.items():
    if not isinstance(_m, dict):
        continue
    for _rn, _r in [(None, _m)] + list((_m.get("rooms") or {}).items()):
        _f = str(((_r.get("roofs") or {}).get("_picture") or {}).get("f") or "") if isinstance(_r, dict) else ""
        if not _f.startswith("b2_ground/") or not _os.path.splitext(_os.path.basename(_f))[0].isdigit() or int(_os.path.splitext(_os.path.basename(_f))[0]) < 427:   # (a painted stand-in, 121_gym: no live 3D)
            continue
        t = place(_area, _rn)
        _name = _area + ("/" + _rn if _rn else "")
        if not t._live():
            _flatp.append(_name)
            continue
        _sc = t._live()[0]
        _op = [(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))]
        if not _sc.covers(_op):
            _holed.append(_name)
        if not _sc.indoor and _rn is None:   # (outdoors: from each corner, the land round it, not the sky)
            for _c in (min(_op, key=lambda p: p[0] + p[1]), max(_op, key=lambda p: p[0] + p[1]),
                       min(_op, key=lambda p: p[0] - p[1]), max(_op, key=lambda p: p[0] - p[1])):
                t.player = t.anim_from = t.partner = t.partner_from = _c; t._remember(); t._live_yaw = None
                t.facing = _inward(_c, _op); t._tp_yaw = None; settle(6)   # (12-06, the camera behind you: facing into the place)
                t.draw()
                _px = pygame.surfarray.array3d(pygame.display.get_surface().subsurface((298, 86, 826, 624))).astype(int)[:, 280:]   # (the ground round you)
                _sky = float((_np.abs(_px - _np.array([150, 190, 235])).sum(2) < 12).mean())
                if _sky > 0.2:
                    _skyp.append((_name, _c, round(_sky, 2)))
check(not _flatp, f"every Unova place built before Castelia opens in the live 3D view ({_flatp})")
check(not _holed, f"...with ground under every tile you walk on ({_holed})")
live3d.Scene.render = _render0
check(not _skyp, f"...and from an outdoor place's corners, the land round it, not the sky (its world-map neighbours) ({_skyp[:4]})")
for _area in ("ASPERTIA_CITY", "FLOCCESY_TOWN", "VIRBANK_CITY", "CASTELIA_CITY"):
    t = place(_area, "center")
    check(not any(t._open(p) for p in ((5, 8), (9, 8), (6, 10), (12, 17))),
          f"{_area}'s Center: no stepping off the upper floor behind the counter, nor into the pocket behind the Mart's")
t = place("UNOVA_ROUTE_20")
_op = [(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))]
_H = {p: t._live_height(*p) for p in _op}
_cl = [(p, q) for p in _H for q in ((p[0] + 1, p[1]), (p[0], p[1] + 1)) if q in _H and abs(_H[p] - _H[q]) > 1.5]
check(len(_cl) <= 15, f"Route 20: you walk its terraces, not halfway up their cliffs (a cliff's face isn't ground): {len(_cl)} big steps")
t = place("VIRBANK_CITY", "nursery")
_op = [(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))]
check(t._live() and all(t._live()[0].surfaces(*p) for p in _op), "Virbank's nursery: its model lined up with its walk grid (it sat 10 tiles off)")

# 11-21 (Jordan: "Run the remaining castelia checks for the 45 earlier places, and remember those going forward")
_high, _slow = [], []
import time as _time


def _frame_s(t):
    """A place's frame time: one warm-up draw, then the best of three rounds of five (a spike of load on the machine
    doesn't fail a place that is fast; a slow one is slow every round). Unova 11-24."""
    t.draw()
    best = None
    for _ in range(3):
        _t0 = _time.perf_counter()
        for _ in range(5):
            t.draw()
        k = (_time.perf_counter() - _t0) / 5
        best = k if best is None else min(best, k)
    return best
def _slow_again(slow, rebuild):
    """(Checks 11-29) a place over 40 ms is timed twice more a moment later, still the best of three rounds each: it
    fails only if slow all three times, with its best time shown (a busy evening's spike failed a different fast place
    each run, even run alone). A place that is really slow is slow every time."""
    out = []
    for key in slow:
        t = rebuild(key)
        ms = [_frame_s(t) for _ in range(2)]
        if min(ms) > 0.04:
            out.append((key, round(min(ms) * 1000)))
    return out
for _area, _m in _all.items():
    if not isinstance(_m, dict):
        continue
    for _rn, _r in [(None, _m)] + list((_m.get("rooms") or {}).items()):
        _f = str(((_r.get("roofs") or {}).get("_picture") or {}).get("f") or "") if isinstance(_r, dict) else ""
        if not _f.startswith("b2_ground/"):
            continue
        t = place(_area, _rn)
        if not t._live():
            continue
        for _p in t.people:   # (nobody up on an awning, a roof or a counter: level with the ground beside them)
            _nb = [t._live_height(*q) for q in ((_p[0] + 1, _p[1]), (_p[0] - 1, _p[1]), (_p[0], _p[1] + 1), (_p[0], _p[1] - 1)) if t._open(q)]
            if _nb and t._live_height(*_p) - max(_nb) > 1.5:
                _high.append((_area, _rn, _p, round(t._live_height(*_p), 1)))
        if _frame_s(t) > 0.04:
            _slow.append((_area, _rn))
check(not _high, f"nobody in Unova stands up on an awning, a roof or a counter ({_high[:4]})")
_slow = _slow_again(_slow, lambda k: place(*k))
check(not _slow, f"every live place draws a frame in under 40 ms ({_slow[:4]})")
t = place("ASPERTIA_CITY", None, (3, 8))
check(abs(t._live_height(3, 8) - 9.0) < 0.5 and t._cam_zone(3, 8),
      f"Aspertia's Outlook: up its stairs, on its deck ({round(t._live_height(3, 8), 1)}), the camera sliding north over the edge")

# 11-21 (Jordan: "Yes, block them"): no stepping off one level onto another (both the 3D ground and Black 2's heights
# say it's a drop), and nothing you need cut off by it
t = place("VIRBANK_CITY", None, (15, 19))
t.step(-1, 0); settle(20)
check(tuple(g.current_state.player) == (15, 19), f"Virbank: no stepping off the street down onto the canal walkway, 3.5 below ({g.current_state.player})")
t = g.current_state
_pp = t._path((14, 19))
check((t._level_edge((15, 19), (14, 19)) or not t._open((14, 19))) and (not _pp or _pp[0] != (14, 19)),   # (11-23: the canal there is water now, from the file)
      f"...and a tapped path won't drop straight off either (it goes the long way round, under the bridge: {len(_pp)} steps)")
_lost = []
for _area, _m in _all.items():
    if not isinstance(_m, dict):
        continue
    for _rn, _r in [(None, _m)] + list((_m.get("rooms") or {}).items()):
        _f = str(((_r.get("roofs") or {}).get("_picture") or {}).get("f") or "") if isinstance(_r, dict) else ""
        if not _f.startswith("b2_ground/"):
            continue
        t = place(_area, _rn)
        if not t._live():
            continue
        _N = ((0, 1), (0, -1), (1, 0), (-1, 0))

        def _reach(block):
            seen, todo = set(), []
            for e in list(t.exits) + list(t.doors):
                for dx, dy in _N:
                    q = (e[0] + dx, e[1] + dy)
                    if t._open(q) and q not in t.exits:
                        seen.add(q); todo.append(q)
            while todo:
                x, y = todo.pop()
                for dx, dy in _N:
                    q = (x + dx, y + dy)
                    if q in seen or not t._open(q) or q in t.exits or q in t.doors or (block and t._level_edge((x, y), q)):
                        continue
                    seen.add(q); todo.append(q)
            return seen
        _b, _a = _reach(False), _reach(True)
        _near = lambda T, S: any((T[0] + dx, T[1] + dy) in S for dx, dy in _N)
        _lost += [(_area, _rn, k, e) for k, es in (("exit", t.exits), ("door", t.doors), ("person", t.people)) for e in es if _near(e, _b) and not _near(e, _a)]
check(not _lost, f"blocking the drops cuts nobody and no way out off ({_lost[:4]})")
t = place("MARVELOUS_BRIDGE")
if t._live():   # (11-24: the towers' steel over the deck read as drops and cut the middle span off; each end still reached its own way out)
    _seen, _todo = {(14, 32)}, [(14, 32)]
    while _todo:
        _x, _y = _todo.pop()
        for _dx, _dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            _q = (_x + _dx, _y + _dy)
            if _q not in _seen and t._open(_q) and _q not in t.doors and not t._level_edge((_x, _y), _q):
                _seen.add(_q); _todo.append(_q)
    check(any((161 + _dx, 31 + _dy) in _seen for _dx, _dy in ((0, 1), (-1, 0), (1, 0))) and (112, 32) in _seen,
          "Marvelous Bridge: across the whole deck from Route 16's gate to the Bridge Gate, under the towers (live 3D)")
t = place("ASPERTIA_CITY", None, (3, 8))
check(any(t._open(q) for q in ((4, 6),)) and not t._level_edge((10, 21), (11, 21)), "Aspertia: the way up to the Outlook (and Bianca) stays open")

# 11-21 (Jordan: "Bring live 3D to the route walker first"): the route-type places, walked by the route walker
# (dungeon.DungeonState + dungeon_live.RouteLive) as the game itself hands them out, not opened as towns
from src.states.overworld import PlayState as _PS
_rflat, _rcut, _rsky, _rslow = [], [], [], []
live3d.Scene.render = lambda self, *a, **k: _render0(self, *a, **dict(k, backdrop=False))   # (the flat sky colour, as above)
_N4 = ((0, 1), (0, -1), (1, 0), (-1, 0))
for _area in ("UNOVA_ROUTE_19", "UNOVA_ROUTE_20", "PLEDGE_GROVE", "FLOCCESY_RANCH", "FLOCCESY_RANCH_OUTSIDE", "CASTELIA_SEWERS",
              "VIRBANK_COMPLEX", "VIRBANK_COMPLEX_OUTSIDE", "CASTELIA_EMPTY_LOT", "LIBERTY_GARDEN", "ROYAL_UNOVA",
              "UNOVA_ROUTE_4", "DESERT_RESORT_ENTRANCE", "DESERT_RESORT", "RELIC_CASTLE"):
    story.current_area_key = _area
    story.story_flags["visited_" + _area] = True
    g.walk_town_pos = g.walk_town_room = None
    g.change_state(_PS(g)); settle(6)
    t = g.current_state
    if type(t).__name__ != "DungeonState" or not t._dl_live():
        _rflat.append((_area, type(t).__name__))
        continue
    _f = t.run.floor
    _W = {(x, y) for y in range(_f.h) for x in range(_f.w) if _f.walkable(x, y)}

    def _rreach(block):
        seen, todo = set(), []
        for e in _f.exits:
            for dx, dy in _N4:
                q = (e[0] + dx, e[1] + dy)
                if q in _W:
                    seen.add(q); todo.append(q)
        while todo:
            x, y = todo.pop()
            for dx, dy in _N4:
                q = (x + dx, y + dy)
                if q in seen or q not in _W or (block and t._level_edge((x, y), q)):
                    continue
                seen.add(q); todo.append(q)
        return seen
    _b0, _b1 = _rreach(False), _rreach(True)
    _nr = lambda T, S: T in S or any((T[0] + dx, T[1] + dy) in S for dx, dy in _N4)
    _rcut += [(_area, m.kind, (m.x, m.y)) for m in _f.movers if _nr((m.x, m.y), _b0) and not _nr((m.x, m.y), _b1)]
    _rcut += [(_area, "exit", e) for e in _f.exits if _nr(e, _b0) and not _nr(e, _b1)]
    _op = sorted(_W)
    for _c in (min(_op, key=lambda p: p[0] + p[1]), max(_op, key=lambda p: p[0] + p[1]),
               min(_op, key=lambda p: p[0] - p[1]), max(_op, key=lambda p: p[0] - p[1])):
        t.run.player = t.anim_from = t.partner = t.partner_from = _c; t.anim = 0
        t.facing = _inward(_c, _op); t._tp_yaw = None   # (12-06, the camera behind you: facing into the place)
        t.draw()
        _px = pygame.surfarray.array3d(pygame.display.get_surface().subsurface(t._view())).astype(int)
        _px = _px[:, _px.shape[1] * 45 // 100:]   # (the ground round you; the sky past the horizon is meant)
        _sky = float((_np.abs(_px - _np.array([150, 190, 235])).sum(2) < 12).mean())
        if _sky > 0.2:
            _rskyp = (_area, _c, round(_sky, 2)); _rsky.append(_rskyp)
    if _frame_s(t) > 0.04:
        _rslow.append(_area)
live3d.Scene.render = _render0
check(not _rflat, f"every Unova route-type place is walked in the live 3D view by the route walker, as in play ({_rflat})")
check(not _rcut, f"...no drop blocked there cuts off a person or a way out ({_rcut[:4]})")
check(not _rsky, f"...no sky from their corners (Floccesy Ranch, its own small map, gets its ground laid past its edges) ({_rsky[:4]})")
def _route_at(a):   # (the route walker, as above)
    story.current_area_key = a; g.walk_town_pos = g.walk_town_room = None
    g.change_state(_PS(g)); settle(6)
    return g.current_state
_rslow = _slow_again(_rslow, _route_at)
check(not _rslow, f"...each under 40 ms a frame ({_rslow})")
story.current_area_key = "CASTELIA_SEWERS"; g.walk_town_pos = g.walk_town_room = None
g.change_state(_PS(g)); settle(6)
t = g.current_state
check(t._dl_live() and abs(t._dl_height(46, 19) - 4.5) < 0.3 and abs(t._dl_height(50, 19) - 0.5) < 0.3,
      f"the Sewers' stairs up to the Empty Lot: you climb them, not walk under them ({round(t._dl_height(46, 19), 1)})")

# 11-21, batch 3a's leftovers: the piers on the sea (Liberty, Unity, Prime) keep their sea (no paving sheet laid over it),
# and the clouds over them are see-through light sheets, not solid white; item balls carry no name tag
_pier = [(z, k) for z in (36, 37, 38) for k, _t, _v in live3d.scene(g, z).parts if k == 4]
check(not _pier, f"the piers on the sea have no paving sheet over the sea ({_pier[:3]})")
check(any(k == 3 for k, _t, _v in live3d.scene(g, 38).parts), "Prime Pier's cloud layer is drawn see-through (a light sheet)")
from src.states.overworld.walk_town import important_person as _imp
_balls = [o for o in (json.load(open("assets/town_maps.json", encoding="utf-8"))["CASTELIA_CITY"]["rooms"]["prime_pier"]["people"])
          if isinstance(o, dict) and str(o.get("_look", "")).endswith("item_ball.png")]
check(_balls and not any(_imp(o) for o in _balls), "an item ball on the ground has no name tag")
# the cocoon ride in the live view: the silk winds round you going in (Burgh's Gym)
story.story_flags["b2_sewers_done"] = True
t = town("gym", (16, 13))
_silk = []
_orig = t._draw_ride_silk
t._draw_ride_silk = lambda *a, **k: (_silk.append(k.get("centre") is not None), _orig(*a, **k))
t.facing = (0, -1); t.step(0, -1)
for _ in range(10):
    t.update(); t.draw()
check(t._live() and _silk and all(_silk), f"the cocoon ride's silk is drawn in the live view, round the cocoon ({len(_silk)})")

# (12-07, Jordan via the hub: "add their sky and clouds" - Black 2's own sky behind the live view: its open-field battle
#  dome's batt_sky01 by the dome's own rings, and its towns' cloud pieces (Castelia's, Black City's...) in a ring, baked to
#  assets/b2_3d/_sky.png by kanto_handoff/unova_map_tools/b2sky.py; the past (assets/w1_3d) gets Pokemon White's own)
import os as _oss
_skys = {}
for _kind, _z in (("b2", 427), ("w1", 389)):   # (Aspertia City; the past's Nuvema Town)
    _s = live3d.scene(g, _z, kind=_kind)
    _cam = live3d.play_cam(20.0, float(_s.ground_under(20.0, 20.0) or 0.0) if hasattr(_s, "ground_under") else 0.0, 20.0, _s)
    _img = _s.render((96, 64), _cam)
    _px = [tuple(_img.get_at((x, y)))[:3] for x in range(0, 96, 2) for y in range(0, 16, 2)]
    _blue = [q for q in _px if q[2] > 180 and q[2] > q[0] + 50]
    _flat = _s.render((96, 64), _cam, backdrop=False)
    _fl = [tuple(_flat.get_at((x, y)))[:3] for x in range(0, 96, 2) for y in range(0, 16, 2)]
    _skys[_kind] = _s.sky_pic
    check(_s.sky_pic and _oss.path.basename(_oss.path.dirname(_s.sky_pic)) == _kind + "_3d" and len(_blue) > 20
          and (150, 190, 235) not in _px and (150, 190, 235) in _fl,
          f"{_kind}: the game's own sky picture behind the live view ({len(_blue)} / {len(_px)} sky blue), the flat colour with backdrop=False")
from PIL import Image as _PI
_a = _PI.open(_skys["b2"]).convert("RGB")
_b = _PI.open(_skys["w1"]).convert("RGB")
_q = np.asarray(_a.resize((256, 64)), int).reshape(-1, 3)
_wh = int(((_q.min(1) > 225) & (_q[:, 2] - _q[:, 0] < 30)).sum())
check(_a.size == (2048, 512) and _a.tobytes() != _b.tobytes() and _wh > 40,
      f"Black 2's sky and the past's (Pokemon White's) are each their own picture, with clouds ({_a.size}, {_wh} white)")

print(f"##### {len(fails)} failures")
