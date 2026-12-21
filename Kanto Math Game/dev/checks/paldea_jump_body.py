# Koraidon / Miraidon's jump, and the climb and glide that start from it (12-20; src/world/paldea_jump.py), by the keys held.
#   bash dev/checks/run.sh paldea_jump
import json
import math
import time
import pygame
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.states.overworld import CityState, PlayState
from src.states.overworld.walk_town import WalkTownState
from src.world import paldea_jump as pj, paldea_rides as pr, rides, third_cam
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
R = json.load(open("assets/data/paldea_rides.json", encoding="utf-8"))
story = g.story_manager
flags = story.story_flags
flags.update(paldea_version="SCARLET", received_starter_paldea=True)
AREA = "PALDEA_AREA_ONE_ROAD"


def ride(*kw):
    for f in list(pr.FLAGS.values()) + [pr.RIDE]:
        flags.pop(f, None)
    flags[pr.RIDE] = True
    for k in kw:
        flags[pr.FLAGS[k]] = True


_kept = {}


def at(area, t):
    """The walker of that map, put on tile t (the map opened once for each set of abilities that changes it)."""
    story.current_area_key = area
    k = (area, bool(flags.get(pr.FLAGS["climb"])))
    if k in _kept:
        g.current_state = s = _kept[k]
    else:
        g.walk_town_pos = None
        g.arrive_floor = (area, 0, list(t))
        g.change_state(PlayState(g))
        s = _kept[k] = g.current_state
    s.dialogue_box.visible, s.mode = False, "MAP"
    if hasattr(s, "run"):
        s.run.floor.movers = []
        s._clear_boulders()
        s.run.player = tuple(t)
    else:
        s.player = tuple(t)
    s.anim_from = s.partner = s.partner_from = tuple(t)
    s.draw()   # (its 3D scene)
    s.toast, s.toast_timer = "", 0   # (12-21: that day's own Mass outbreak banner, up as you arrive)
    s._fm_way = (0, 0)
    s.anim, s._fo, s._air, s._jump, s.walk_goal = 0, None, None, None, None
    s._scenes().list[:] = [] if hasattr(s, "run") else s._scenes().list if hasattr(s, "_scenes") else []
    return s


def hold(s, d):
    """The arrows that walk you that way on the map (None: let go)."""
    if d is None:
        s._fm_way = (0, 0)
        return
    yaw = third_cam.view_yaw(s)
    ways = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]

    def fit(w):
        v = third_cam.by_screen(w, yaw)
        return (v[0] * d[0] + v[1] * d[1]) / math.hypot(*v)
    s._fm_way = max(ways, key=fit)


def go(s, n, until=None):
    for i in range(n):
        s.update()
        if until and until():
            return i + 1
    return n


def tap(s, key=pygame.K_b):
    e = pygame.event.Event(pygame.KEYDOWN, key=key, mod=0, unicode="")
    s._map_event(e) if hasattr(s, "run") else s.handle_events([e])


def ends(area, key):
    x, y, w = key.split(",")
    x, y = int(x), int(y)
    d = (1, 0) if w[0] == "e" else (0, 1)
    a, b = (x - d[0], y - d[1]), (x, y)
    while T[area]["art"][b[1]][b[0]] == "/":
        b = (b[0] + d[0], b[1] + d[1])
    return a, b, d


def deep(t, d, n=4):
    """n tiles of plain ground on from t that way."""
    art = T[AREA]["art"]
    return all(art[t[1] + d[1] * i][t[0] + d[0] * i] in ".,uih" for i in range(n))


def shot(s, name):
    s.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/paldea_jump_{name}.png")


def back(d):
    return -d[0], -d[1]


faces = [(k, v) + ends(AREA, k) for k, v in R[AREA].items() if not k.endswith("!")]
low = next(f for f in faces if 1.0 < f[1] <= pr.JUMP and deep(f[2], back(f[4])) and deep(f[3], f[4]))
high = next(f for f in faces if f[1] < -5 and deep(f[2], back(f[4])) and deep(f[3], f[4]))

print("1) the jump", flush=True)
flags.pop(pr.RIDE, None)
s = at(AREA, high[2])
hold(s, None)
check(bool(s._dl_live()), "a map in 3D")
go(s, 5)
s.dialogue_box.visible = False
check(not pj.can(s) and pj.button(s) is None, "on foot, before the Treasure Hunt: no jump")
tap(s)
check(not pj.hopping(s), "and B does nothing")
ride()
for _ in range(40):   # (the send-off's phone call)
    s.update()
    s.dialogue_box.visible = False
check(pj.button(s)[0] == "JUMP", "with the ride: the JUMP button")
check(any(b[1] == "JUMP" for b in s._buttons()), "on the map's buttons")
tap(s)
check(pj.hopping(s) and rides.active(s) == "koraidon", "B: up on Koraidon")
tops = []
n = go(s, 40, lambda: tops.append(pj.lift(s)) or not pj.hopping(s))
check(n == pj.HOP[0] and 1.0 < max(tops) <= pj.HOP[1] and pj.lift(s) == 0, f"up {max(tops):.2f} tiles and down in {n} frames")
check(tuple(s.run.player) == high[2] and rides.active(s) is None, "standing still: straight up, and off it again")
flags["paldea_version"] = "VIOLET"
tap(s, pygame.K_SPACE)
check(pj.hopping(s) and rides.active(s) == "miraidon", "Space, with nothing to use in front: Miraidon in Violet")
flags["paldea_version"] = "SCARLET"
go(s, 20)
s0 = tuple(s.run.player)
hold(s, back(high[4]))
tap(s)
go(s, 7)
shot(s, "jump")
go(s, 7)
check(tuple(s.run.player) != s0, f"you keep walking as you jump {s0} -> {tuple(s.run.player)}")
ride("jump")
hold(s, None)
go(s, 20)
tap(s)
check(s._jump["arc"] == pj.HOP_HIGH[1], "High Jump: higher")
s.dialogue_box.visible = True
t = s._jump["t"]
pj.tick(s)
check(s._jump["t"] == t, "someone talking: it waits")
s.dialogue_box.visible = False

print("   the RIDE button", flush=True)
ride()
s = at(AREA, high[2])
check(any(b[1] == "RIDE" for b in s._buttons()) and s.follower() is not None and rides.active(s) is None, "on foot: the RIDE button, your Pokemon behind you")
walk = s._fm_pace()
next(b for b in s._buttons() if b[1] == "RIDE")[3]()
check(rides.active(s) == "koraidon" and s.follower() is None, "pressed: on Koraidon, and nobody follows")
check(any(b[1] == "GET OFF" for b in s._buttons()) and s._fm_pace() == 2 * walk, "at a run without Shift; the button gets you off")
tap(s)
go(s, 20)
check(rides.active(s) == "koraidon" and s.follower() is None, "still on it after a jump")
hold(s, back(high[4]))
go(s, 4)
shot(s, "ride")
hold(s, None)
s._scene_lock = True
check(rides.active(s) is None, "a scene: off it")
s._scene_lock = False
tap(s, pygame.K_r)
check(rides.active(s) is None and s.follower() is not None, "R: off again, your Pokemon back")
print("2) a low face", flush=True)
ride()
s = at(AREA, low[2])
hold(s, low[4])
tap(s)
go(s, 40)
check(tuple(s.run.player) == low[2], "without the High Jump a jump doesn't get you up it")
ride("jump")
s = at(AREA, low[2])
hold(s, low[4])
go(s, 40)
check(tuple(s.run.player) == low[2] and "Jump" in str(s.toast), f"with it: walking at it stops, and says so ({s.toast})")
tap(s)
go(s, 60, lambda: tuple(s.run.player) == low[3])
check(tuple(s.run.player) == low[3], "jumping at it: up on top")

print("3) climbing", flush=True)
ride("jump", "glide", "climb")
_, _, top, foot, d = high
s = at(AREA, foot)
hold(s, back(d))
go(s, 40)
check(tuple(s.run.player) == foot, "walking at a steep face doesn't climb it")
hold(s, None)
go(s, 5)
s._fo = None
hold(s, back(d))
tap(s, pygame.K_SPACE)
go(s, 40, lambda: pj.slope(s, s.run.player))
check(pj.slope(s, s.run.player), f"jumping at it: it takes hold {tuple(s.run.player)}")
go(s, 30, lambda: not pj.hopping(s))
hold(s, None)
go(s, 3)
shot(s, "climb")
check(rides.active(s) == "koraidon" and pj.slope(s, s.run.player), "you hang on, on its back")
hold(s, back(d))
go(s, 200, lambda: tuple(s.run.player) == top)
check(tuple(s.run.player) == top, "and walk on up to the top")
hold(s, None)
go(s, 30)
hold(s, d)
go(s, 30)
check(tuple(s.run.player) == top, "at the top you don't walk off the edge")

print("4) gliding", flush=True)
ride("jump")
s = at(AREA, top)
hold(s, d)
tap(s)
go(s, 5)
tap(s)
go(s, 60)
check(tuple(s.run.player) == top and not pj.soaring(s), "not before the Titan that teaches it")
ride("jump", "glide")
s = at(AREA, top)
hold(s, d)
tap(s)
go(s, 40, lambda: pj.soaring(s))
check(pj.soaring(s), "off a high face mid-jump: it glides")
h0 = s._air["z"]
check(rides.active(s) == "koraidon" and pj.button(s)[0] == "LET GO", "on its back, the button lets go")
go(s, 15)
shot(s, "glide")
n = go(s, 400, lambda: not pj.soaring(s))
go(s, 60, lambda: s.anim == 0)
far = math.dist(top, s.run.player)
check(not pj.soaring(s) and s.anim == 0 and far > math.dist(top, foot), f"down {far:.0f} tiles on, in {n} frames, from {h0:.1f} to {s._dl_height(*s.run.player):.1f}")
check(s.run.floor.walkable(*s.run.player), "on open ground")
ride("jump", "glide", "climb")
s = at(AREA, top)
hold(s, d)
tap(s)
go(s, 4)
tap(s)
check(pj.soaring(s), "B again in the air: it glides")
a0 = s._air["ang"]
hold(s, (d[1], d[0]))
go(s, 6)
check(pj.soaring(s) and abs(s._air["ang"] - a0) > 0.4, "the arrows turn it")
spot = (s._air["x"], s._air["y"])
m = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m, mod=0, unicode="m")
check(pj.event(s, m) and not pj.event(s, pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP, mod=0, unicode="")), "no menu in the air, the arrows get through")
tap(s)
hold(s, None)
go(s, 200, lambda: not pj.soaring(s))
go(s, 60, lambda: s.anim == 0)
check(math.dist(spot, s.run.player) < 4, f"let go: straight down ({math.dist(spot, s.run.player):.1f} tiles off)")
ride("jump", "glide", "climb", "fly")
s = at(AREA, foot)
hold(s, d)
tap(s)
go(s, 4)
tap(s)
z0 = s._air["z"]
_h, pj._holding = pj._holding, lambda: True
go(s, 40)
pj._holding = _h
check(pj.soaring(s) and s._air["z"] > z0 + 5, f"with Fly: held, it rises ({z0:.1f} -> {s._air['z']:.1f})")

print("5) never down where you couldn't have got to", flush=True)


def flight(s, turn):
    """One glide from here, however it goes; the tile it ends on."""
    pj.soar(s, turn[0])
    for i in range(1200):
        hold(s, turn[(i // 40) % len(turn)])
        s.update()
        if not pj.soaring(s):
            break
    s._fm_way = (0, 0)
    go(s, 60, lambda: s.anim == 0)
    return tuple(s.run.player)


t0, bad, flown = time.time(), [], 0
tries = [(A, (k, v) + ends(A, k)) for A in (AREA, "PALDEA_EAST_TWO", "PALDEA_AREA_FOUR") for k, v in [q for q in R[A].items() if q[1] < -4][:4]]   # (pockets too)
for kit in (("jump", "glide"), ("jump", "glide", "climb"), ("jump", "glide", "swim")):
    ride(*kit)
    for area, f in tries:
        s = at(area, f[2])
        if s.run.floor.mover_at(*f[2]) or not s.run.floor.walkable(*f[2]):
            continue
        z, may = pj.zones(s)
        end = flight(s, [f[4], (f[4][1], f[4][0]), f[4]])
        flown += 1
        if pj.soaring(s) or end != f[2] and (z.at(end) not in may or not s.run.floor.walkable(*end) or (pj._kind(s, end) == "water" and "swim" not in kit)):
            bad.append((kit, f[2], end, pj._kind(s, end)))
check(flown > 12 and not bad, f"{flown} glides in {time.time() - t0:.0f} s: each down where its own abilities could have taken you {bad[:3]}")

print("6) in town", flush=True)
ride("jump", "glide", "climb")
for town in ("PALDEA_CASCARRAFA", "PALDEA_ARTAZON", "PALDEA_MEDALI"):
    if town not in T:
        continue
    story.current_area_key = town
    g.walk_town_pos = None
    g.change_state(CityState(g))
    s = g.current_state
    s.draw()
    if not isinstance(s, WalkTownState) or not s._live():
        continue
    s.scenes = None
    s.npc_active = False
    s._fm_way = (0, 0)
    spot = next(((x, y) for y in range(s.h) for x in range(s.w) if all(pj._kind(s, (x + i, y + j)) == "land" for i in range(-5, 6) for j in range(-5, 6))), None)
    if spot is None:
        print("   (no open square in", town, ")")
        continue
    s.player = s.anim_from = s.partner = s.partner_from = spot
    s.anim = 0
    check(any(b[1] == "JUMP" for b in s._buttons()), f"{town}: the JUMP button")
    tap(s, pygame.K_r)
    check(rides.active(s) == "koraidon" and s.follower() is None and any(b[1] == "GET OFF" for b in s._buttons()), "R: riding in town, nobody behind")
    shot(s, "town_ride")
    tap(s, pygame.K_r)
    check(rides.active(s) is None and s.follower() is not None, "and off")
    tap(s)
    check(pj.hopping(s) and rides.active(s) == "koraidon", "B: up on Koraidon")
    go(s, 5)
    s.draw()
    hold(s, (1, 0))
    tap(s)
    check(pj.soaring(s), "again: it glides")
    shot(s, "town")
    go(s, 200, lambda: not pj.soaring(s))
    hold(s, None)
    go(s, 60, lambda: s.anim == 0)
    check(s.player != spot and pj._kind(s, s.player) in ("land", "face") and s.anim == 0, f"and down {spot} -> {tuple(s.player)}")
    break
else:
    check(False, "a Paldea town in 3D")

print("7) everywhere else as it was", flush=True)
story.current_area_key = "KALOS_ROUTE_1" if "KALOS_ROUTE_1" in T else "PALLET_TOWN"
check(not pj.can(s), "no jump outside Paldea")
print(f"##### {len(fails)} failures")
