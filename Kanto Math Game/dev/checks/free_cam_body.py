# The free camera and off-grid walking of the open-world regions (12-16, Jordan: "for the open world 3d games (hisui, galar,
# paldea), have free camera control in all locations, add mouse scroll to control distance. is there a way to free the
# movement from the tile grid?"; Alola and Kalos the same day: "Do that camera for alola too", "Yes kalos free camera"): src/world/third_cam.free + free_move.slide. Walks by the screen at odd camera angles in the
# five regions, along narrow paths to a goal, through a door, up to somebody; the camera left where it was put, the wheel's
# distance and its limits, kept from place to place; forced views and the other regions as they were.
#   bash dev/checks/run.sh free_cam
import json, math
from collections import deque
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import free_move, third_cam
fails = []
def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
story.story_flags.update({"galar_version": "SHIELD", "paldea_version": "SCARLET", "kalos_version": "X", "xy_woke": True, "received_starter_kalos": True})
story.repel_routes = 9999   # (no wild meetings mid-walk)


def area(region, key, at, room=None):
    story.starting_region = region; story.badges.setdefault(region, [])
    kind = g.loader.area_data["STORY_PROGRESSION"][key].get("area_type")
    return town(key, at, room=room) if kind == "town" else walked(key, at)


def feet(st):
    return st._live_feet() if not hasattr(st, "run") else st._dl_feet()


def tile(st):
    return tuple(st._fm_here())


def cam(st, yaw, tilt=0.0):
    st._cam_swing, st._cam_tilt = yaw, tilt
    for _ in range(40):
        st.update(); st.draw()


def hold(st, way, frames):
    st._fm_way = way
    for _ in range(frames):
        g.current_state.update(); g.current_state.draw()
    st._fm_way = None


def open_spot(key, ok='.=,'):
    """The most open tile near the middle of a map."""
    a = TM[key]["art"]; h, w = len(a), len(a[0])
    for r in (4, 3, 2, 1):
        got = [(abs(x - w / 2) + abs(y - h / 2), (x, y)) for y in range(r, h - r) for x in range(r, w - r)
               if all(a[y + j][x + i] in ok for j in range(-r, r + 1) for i in range(-r, r + 1))]
        if got:
            return min(got)[1]


def wheel(y, **kw):
    return pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=y, flipped=False, **kw)


def dist(st):
    c = st._live_cam() if not hasattr(st, "run") else st._dl_cam()
    return math.dist(c["eye"], c["target"])


WAYS = {"up": (0, -1), "right": (1, 0), "down": (0, 1), "up-left": (-1, -1)}
PLACES = [("HISUI", "HORSESHOE_PLAINS"), ("GALAR", "WILD_AREA"), ("GALAR", "WEDGEHURST"), ("PALDEA", "LOS_PLATOS"), ("PALDEA", "PALDEA_AREA_TWO"),
          ("ALOLA", "ALOLA_ROUTE_1"), ("ALOLA", "HAUOLI_CITY"), ("KALOS", "KALOS_ROUTE_3"), ("KALOS", "LUMIOSE_CITY")]
print("1) by the screen, at any angle; the camera stays put")
for region, key in PLACES:
    at = open_spot(key)
    st = area(region, key, at)
    for q in sorted(((at[0] + i, at[1] + j) for i in range(-9, 10) for j in range(-9, 10)), key=lambda q: abs(q[0] - at[0]) + abs(q[1] - at[1])):
        if hasattr(st, "run") and st.run.floor.walkable(*q):   # (and level with all its neighbours)
            st.run.player = q
            if all(st._fm_plain(*d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                at = q
                break
    if not free_move.on(st):
        check(False, f"{key}: walked freely (mode {getattr(st, 'mode', None)})"); continue
    check(third_cam.free(st), f"{key} ({type(st).__name__}): the camera is yours")
    bad = []
    for yaw in (0.0, 37.0, 200.0):
        for name, (sx, sy) in WAYS.items():
            st = area(region, key, at); cam(st, yaw)
            if hasattr(st, "run"):   # (a wild Pokemon right beside you stops you: not what this asks; 12-17)
                st.run.floor.movers[:] = [m for m in st.run.floor.movers if m.kind != "wild"]
            x0, y0 = feet(st); hold(st, (sx, sy), 3); x1, y1 = feet(st)
            a = math.radians(yaw); n = math.hypot(sx, sy)
            # (written out here from the camera's own forward (-sin, -cos) and right (cos, -sin), not by third_cam.by_screen)
            want = ((-math.sin(a) * -sy + math.cos(a) * sx) / n, (-math.cos(a) * -sy - math.sin(a) * sx) / n)
            d = math.hypot(x1 - x0, y1 - y0)
            off = math.degrees(math.acos(max(-1, min(1, ((x1 - x0) * want[0] + (y1 - y0) * want[1]) / d)))) if d > 1e-6 else 999
            if off > 2 or not 0.4 < d < 0.6 or abs((third_cam.view_yaw(st) - yaw + 540) % 360 - 180) > 0.5:
                bad.append((yaw, name, round(off, 1), round(d, 2), round(third_cam.view_yaw(st), 1)))
    check(not bad, f"{key}: up / right / down / up-left at 0, 37, 200 degrees: that way on screen, half a tile in 3 frames, the camera unmoved {bad[:4]}")

print("2) a long walk turns nothing; a narrow path steered to its end at an odd angle")
def steer(st, goal, frames=900):
    """Hold whichever of the 8 ways points best at the way to goal. -> the furthest the camera moved, frames used."""
    f = st.run.floor
    def near(t):
        return [q for q in ((t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1))
                if f.walkable(*q) and f.mover_at(*q) is None and not f.decor.get(q) and q not in f.exits]
    dd, todo = {goal: 0}, deque([goal])
    while todo:
        t = todo.popleft()
        for q in near(t):
            if q not in dd:
                dd[q] = dd[t] + 1; todo.append(q)
    y0, swung = third_cam.view_yaw(st), 0.0
    for n in range(frames):
        here = tile(st)
        if here == goal or g.current_state is not st:
            break
        t = here
        for _ in range(2):
            if t != goal:
                t = min(near(t) or [t], key=lambda q: dd.get(q, 1e9))
        fx, fy = feet(st); vx, vy = t[0] - fx, t[1] - fy
        if max(abs(vx), abs(vy)) > 1.5 or not all(f.walkable(*q) for q in ((here[0], t[1]), (t[0], here[1]))):   # (round a corner: the next tile first)
            t = min(near(here) or [here], key=lambda q: dd.get(q, 1e9)); vx, vy = t[0] - fx, t[1] - fy
        best = max(((sx, sy) for sx in (-1, 0, 1) for sy in (-1, 0, 1) if sx or sy),
                   key=lambda w: (lambda m: (m[0] * vx + m[1] * vy) / math.hypot(*w))(third_cam.by_screen(w, third_cam.view_yaw(st))))
        st.run.floor.movers = []   # (none turning up on the way either)
        st._fm_way = best; st.update()
        swung = max(swung, abs((third_cam.view_yaw(st) - y0 + 540) % 360 - 180))
        if n % 6 == 0:
            st.draw()
    st._fm_way = None
    return swung, n, dd


def far_goal(st, steps):
    f = st.run.floor; here = tile(st); dd, todo = {here: 0}, deque([here])
    while todo:
        t = todo.popleft()
        if dd[t] == steps:
            return t
        for q in ((t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)):
            if q not in dd and f.walkable(*q) and f.mover_at(*q) is None and not f.decor.get(q) and q not in f.exits and q not in f.bridge:
                dd[q] = dd[t] + 1; todo.append(q)
    return max(dd, key=dd.get)


def narrow_spot(key):
    """A tile of a path one or two wide, with more of it each way."""
    a = TM[key]["art"]; h, w = len(a), len(a[0]); ok = '.=,'
    got = [(abs(x - w / 2) + abs(y - h / 2), (x, y)) for y in range(4, h - 4) for x in range(3, w - 3)
           if all(a[y + j][x] in ok for j in range(-4, 5)) and a[y][x - 1] not in ok + '"' and (a[y][x + 1] not in ok + '"' or a[y][x + 2] not in ok + '"')]
    return min(got)[1] if got else None


for region, key in (("GALAR", "GALAR_ROUTE_3"), ("GALAR", "GALAR_MINE"), ("HISUI", "DEERTRACK_PATH"), ("PALDEA", "PALDEA_AREA_ONE_NORTH"),
                    ("ALOLA", "ALOLA_ROUTE_1"), ("KALOS", "KALOS_ROUTE_3")):
    at = narrow_spot(key) or open_spot(key)
    st = area(region, key, at); st.run.floor.movers = []   # (no Pokemon or trainers: the walking alone)
    cam(st, 37.0)
    goal = far_goal(st, 24)
    swung, n, dd = steer(st, goal)
    check(tile(g.current_state) == goal and swung < 0.5 if hasattr(g.current_state, "run") else False,
          f"{key}: {at} to {goal} by the arrows alone, the camera at 37 degrees all the way ({n} frames, moved {swung:.1f}; at {tile(st)}, mode {getattr(st, 'mode', None)})")
    g.current_state.draw(); pygame.image.save(g.screen, f"{S}/free_cam_{key}.png")

print("3) doors and people, from an odd angle")
st = area("GALAR", "WEDGEHURST", open_spot("WEDGEHURST"))
door = next(d for d, r in sorted(st.doors.items()) if st._open((d[0], d[1] + 1)) and st._open((d[0], d[1] + 2)))
st = area("GALAR", "WEDGEHURST", (door[0], door[1] + 2)); cam(st, 40.0)
yaw_out = st._cam_swing
for _ in range(60):
    if g.current_state is not st or getattr(st, "room", None) or st._busy():
        break
    vx, vy = door[0] - feet(st)[0], door[1] - feet(st)[1]
    st._fm_way = max(((sx, sy) for sx in (-1, 0, 1) for sy in (-1, 0, 1) if sx or sy),
                     key=lambda w: (lambda m: (m[0] * vx + m[1] * vy) / math.hypot(*w))(third_cam.by_screen(w, third_cam.view_yaw(st))))
    st.update(); st.draw()
st._fm_way = None; settle(40)
st = g.current_state
check(bool(getattr(st, "room", None)), f"Wedgehurst's door {door} walked in at with the camera at 40 degrees (room {getattr(st, 'room', None)})")
if getattr(st, "room", None):
    check(third_cam.free(st) and abs((st._cam_swing + 180) % 360 - 180) < 1, f"the room starts from its own view, yours to turn ({st._cam_swing})")
    cam(st, 250.0)
    check(abs((third_cam.view_yaw(st) - 250 + 540) % 360 - 180) < 1, f"turned inside ({third_cam.view_yaw(st):.0f})")
    st = area("GALAR", "WEDGEHURST", open_spot("WEDGEHURST"))
    check(abs(st._cam_swing - yaw_out) < 1, f"out again: as it was left out there ({st._cam_swing})")
folk = [p for p in st._people() if any(st._open((p[0] + i, p[1] + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
ok = 0
for p in folk[:6]:
    for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)):
        q = (p[0] + i, p[1] + j)
        if not st._open(q):
            continue
        st = area("GALAR", "WEDGEHURST", q); cam(st, 60.0)
        vx, vy = -i, -j
        st._fm_way = max(((sx, sy) for sx in (-1, 0, 1) for sy in (-1, 0, 1) if sx or sy),
                         key=lambda w: (lambda m: (m[0] * vx + m[1] * vy) / math.hypot(*w))(third_cam.by_screen(w, third_cam.view_yaw(st))))
        for _ in range(3):
            st.update()
        st._fm_way = None
        ok += st._facing_tile() in st._people() or st._busy() or g.current_state is not st
        break
check(folk and ok == len(folk[:6]), f"walked up to {len(folk[:6])} townspeople with the camera at 60 degrees: each one in front of you for A ({ok})")

print("4) the wheel: nearer and further, with limits")
g.__dict__.pop("_cam_far", None)
st = area("PALDEA", "LOS_PLATOS", open_spot("LOS_PLATOS")); cam(st, 0.0)
d0 = dist(st)
st.handle_events([wheel(-1)] * 3); cam(st, 0.0); d1 = dist(st)
check(d1 > d0 * 1.2, f"three notches down: further back ({d0:.1f} -> {d1:.1f} tiles)")
st.handle_events([wheel(-1)] * 60); cam(st, 0.0); d2 = dist(st)
check(abs(g._cam_far - third_cam.FAR_RANGE[1]) < 1e-6 and d2 < d0 * 2.4, f"never past its far limit ({d2:.1f})")
st.handle_events([wheel(1)] * 80); cam(st, 0.0); d3 = dist(st)
check(abs(g._cam_far - third_cam.FAR_RANGE[0]) < 1e-6 and 2.0 < d3 < d0 * 0.6, f"nor its near one ({d3:.1f})")
st.handle_events([wheel(-3, pad=True)])
check(abs(g._cam_far - third_cam.FAR_RANGE[0]) < 1e-6, "a controller's made-up wheel (its list scrolling) leaves the camera alone")
far = g._cam_far = 1.4
st = area("GALAR", "GALAR_ROUTE_3", (40, 16)); cam(st, 10.0)
check(g._cam_far == far and st._cam_far_shown > 1.3, f"the next place keeps it ({st._cam_far_shown:.2f})")
third_cam.reset(st)
check(g._cam_far == 1.0 and st._cam_tilt == 0.0, "the pad's L: its own angle, tip and distance again")

from src.core.pad import Pad
class _Pad:
    state, _camera = st, lambda self: True
got = []
for _ in range(4):
    Pad._r3(_Pad()); got.append(g._cam_far)
check(got == [1.5, 2.2, 0.6, 1.0], f"a controller's R3 steps through the distances and back to its own ({got})")

print("5) forced views, and the other regions as they were")
st = area("GALAR", "STOW_ON_SIDE", open_spot("STOW_ON_SIDE"), room="gym")
check(getattr(st, "room", None) != "gym" or (third_cam.locked(st) and not third_cam.free(st) and not free_move.on(st)),
      f"Stow-on-Side Gym: its own camera and steps (room {getattr(st, 'room', None)})")
for region, key in (("ALOLA", "ALOLA_ROUTE_1"), ("KALOS", "LUMIOSE_CITY"), ("HISUI", "HORSESHOE_PLAINS")):   # (a scene's "look": its view, not yours)
    st = area(region, key, open_spot(key)); cam(st, 130.0)
    make = st._dl_cam if hasattr(st, "run") else st._live_cam
    x, y = tile(st); st._cam_focus = (x + 3, y) if hasattr(st, "run") else (x + 3, y, None, 0.0)
    for _ in range(40):
        st.draw()
    a = make()
    st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=2, pos=(600, 400)),
                      pygame.event.Event(pygame.MOUSEMOTION, rel=(90, 40), pos=(690, 440), buttons=(0, 1, 0)),
                      pygame.event.Event(pygame.MOUSEBUTTONUP, button=2, pos=(690, 440)),
                      pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=-3)])
    for _ in range(40):
        st.draw()
    b = make()
    turned = math.dist([a["eye"][i] - a["target"][i] for i in range(3)], [b["eye"][i] - b["target"][i] for i in range(3)])
    st._cam_focus = None; g._cam_far = 1.0
    check(turned < 0.2, f"{key}: a scene's own view stays put while you drag and wheel ({turned:.2f})")
_reg = story.get_current_region
for name, walks in (("KANTO", False), ("HOENN", False), ("SINNOH", True), ("UNOVA", True), ("JOHTO", True)):
    story.get_current_region = lambda: name   # (12-17: Johto, Sinnoh, Unova - the game's own camera, yours to turn and draw back: game_cameras)
    check(third_cam.can_swing(g) == walks and third_cam.game_cam(g) == walks and not free_move.on(st), f"{name}: its own camera, tile by tile")
story.get_current_region = _reg

print("6) places that were shown flat till 12-16 are drawn live (the flat pictures have no camera)")
for key, room in [("HISUI_JUBILIFE", r) for r in ("hall_1f", "hall_b1", "hall_2f", "hall_3f")] + [(k, None) for k in (
        "OREBURROW_TUNNEL", "SOLACEON_RUINS_INSIDE", "ICEPEAK_CAVERN", "SECRET_HOLLOW", "ICE_COLUMN_CHAMBER", "BONECHILL_CAVE",
        "HIBERNAL_CAVE", "CREVASSE_PASSAGE", "TEMPLE_STAIRWAY", "TEMPLE_STAIRWAY_TOP", "GALAR_MINE_NO_2")]:
    a = (TM[key]["rooms"][room] if room else TM[key])["art"]
    at = min((abs(x - len(a[0]) / 2) + abs(y - len(a) / 2), (x, y)) for y in range(1, len(a) - 1) for x in range(1, len(a[y]) - 1) if a[y][x] in '.=,')[1]
    st = area("GALAR" if key.startswith("GALAR") else "HISUI", key, at, room=room)
    check(free_move.on(st) and third_cam.free(st), f"{key}{' ' + room if room else ''}: live 3D, the camera yours")
# (12-17: the caves' own floors, exported whole - a tile's middle may lie past the floor's edge, as the game has it)
import numpy as np
from src.dungeon.live3d import _part
_geo = json.load(open("dev/builders/town_maps/hisui_geo.json", encoding="utf8"))
_few = {}
for _k, _most in (("OREBURROW_TUNNEL", 30), ("ICEPEAK_CAVERN", 2), ("SECRET_HOLLOW", 1), ("ICE_COLUMN_CHAMBER", 3), ("BONECHILL_CAVE", 8),
                  ("HIBERNAL_CAVE", 0), ("CREVASSE_PASSAGE", 8), ("TEMPLE_STAIRWAY", 102), ("TEMPLE_STAIRWAY_TOP", 116)):
    _d = np.load("assets/3d/hisui/L_%s.npz" % _k)
    _t = np.concatenate([np.asarray(_part(_d, i)[0], "f8")[:, [0, 2]].reshape(-1, 3, 2)
                         for i in sorted({n[1:] for n in _d.files if n[:1] in "vq" and n[1:].isdigit()}) if int(_d["k" + i]) in (0, 1, 5)])
    _lo, _hi, _n = _t.min(1), _t.max(1), 0
    for _y, _r in enumerate(_geo[_k]["rows"]):
        for _x, _c in enumerate(_r):
            if _c != ".":
                continue
            _p = np.array([_x + 0.5, _y + 0.5])
            _q = _t[((_lo <= _p) & (_hi >= _p)).all(1)]
            _s = [(_q[:, (j + 1) % 3, 0] - _q[:, j, 0]) * (_p[1] - _q[:, j, 1]) - (_q[:, (j + 1) % 3, 1] - _q[:, j, 1]) * (_p[0] - _q[:, j, 0]) for j in range(3)]
            _w = np.stack(_s, 1)
            _n += not (((_w >= -1e-4).all(1) | (_w <= 1e-4).all(1)) & (np.abs(_w).sum(1) > 1e-6)).any()
    if _n > _most:
        _few[_k] = _n
check(not _few, f"Hisui's nine caves: their own floor under what you walk ({_few or 'all'})")

print(f"##### {len(fails)} failures")
