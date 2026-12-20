# Seamless world from a real save (12-18, Systems 2 - Jordan played their ALL CHAMPIONS save: "the other routes don't seem
# to have the seamless linked in. there were transition screens in many other regions still"). The suites walked up to
# each seam and waited for the next area to stream in; Jordan runs and rides (20-30 tiles a second) and got there first,
# and a crossing not ready fell back to the old wipe. Now it is held for (seamless.hurry) - never a screen.
# From a copy of that save (dev/checks/old_saves/linked, read only), in every seamless region: a few steps from a way into
# an area not streamed yet, Shift and the arrow key held down through the game's own input - running, then on the
# region's ride where the save has one - and over the edge with no wait: one seamless step, no wipe, no fade.
#   bash dev/checks/run.sh seamless_real_save
import json
import os

exec(open("dev/checks/seamless_walk_lib.py", encoding="utf-8").read())
import pygame
from src.states.overworld.area_transition import AreaTransitionState
from src.vfx import area_changes
from src.world import rides

g.dungeon_routes = True
g.walk_towns = True
g.live3d_headless = True
SAVE = os.path.join("dev", "checks", "old_saves", "linked", "all_champions_1218.json")
g.data.data = json.load(open(SAVE, encoding="utf-8"))["data"]
check(g.load_game_data() is not False, "Jordan's ALL CHAMPIONS save loads (a copy)")
story = g.story_manager
story.autosave = False
check(bool(story.prefs.get("seamless_world")), "its Seamless world switch is on")

# region: (running) A -> B, then (riding where the save has a ride) B -> C; B and C not streamed before
WALKS = {"JOHTO": ["NEW_BARK_TOWN", "JOHTO_ROUTE_29", "CHERRYGROVE_CITY"],
         "SINNOH": ["TWINLEAF_TOWN", "SINNOH_ROUTE_201", "SANDGEM_TOWN"],
         "UNOVA": ["NUVEMA_TOWN", "UNOVA_ROUTE_1", "ACCUMULA_TOWN"],
         "KALOS": ["VANIVILLE_TOWN", "KALOS_ROUTE_1", "AQUACORDE_TOWN"],
         "ALOLA": ["HEAHEA_CITY", "ALOLA_ROUTE_4", "PANIOLA_TOWN"],
         "HISUI": ["ASPIRATION_HILL", "HORSESHOE_PLAINS", "GRUELING_GROVE"],
         "GALAR": ["GALAR_ROUTE_1", "WEDGEHURST", "GALAR_ROUTE_2"],
         "PALDEA": ["PALDEA_MESAGOZA", "PALDEA_AREA_ONE_NORTH", "PALDEA_AREA_ONE_ROAD"]}
if os.environ.get("ONLY"):
    WALKS = {r: w for r, w in WALKS.items() if r in os.environ["ONLY"].split(",")}
from src.world import free_move
KEY = {(0, 1): pygame.K_DOWN, (0, -1): pygame.K_UP, (1, 0): pygame.K_RIGHT, (-1, 0): pygame.K_LEFT}
SCREEN = {k: w for w, k in KEY.items()}
HELD = {"key": None}
_mods0, _pressed0 = pygame.key.get_mods, pygame.key.get_pressed


class _Keys:
    def __getitem__(self, k):
        return k == HELD["key"]


pygame.key.get_mods = lambda: pygame.KMOD_SHIFT if HELD["key"] else _mods0()   # (Shift: running, and the rides that go with it)
pygame.key.get_pressed = lambda: _Keys() if HELD["key"] else _pressed0()
_ATS = AreaTransitionState.__init__
SEEN = []
SLOW = []
HOLDS = []
region_now = [None]
from src.states.overworld.area_transition import HOLD_MAX


def _ats(self, game, to, *a, **k):
    _ATS(self, game, to, *a, **k)
    SEEN.append((to, bool(getattr(self, "seamless", False)), getattr(self, "_hold_from", None) is not None))


AreaTransitionState.__init__ = _ats


def _wall(frames):
    """Seconds on the clock for these frames: each at least its 60th (frame() sleeps out the rest)."""
    return sum(max(f, 1 / 60) for f in frames)


def _sign(v):
    return (v > 0) - (v < 0)


def steer(st, e, still):
    """The arrow key a player holds to get to the way in at e: the one pointing there on screen as the camera shows it
    (third_cam.by_screen - Hisui's and Galar's cameras turn round), and, held up by something on the line, a step round it."""
    from src.world import third_cam
    at = tuple(st.run.player) if getattr(st, "run", None) is not None else tuple(st.player)
    vx, vy = e[0] - at[0], e[1] - at[1]
    want = (_sign(vx), 0) if abs(vx) >= abs(vy) else (0, _sign(vy))
    if still > 8:   # (held up: a step along the other way toward it, else either side)
        want = (0, _sign(vy) or 1) if want[0] else (_sign(vx) or 1, 0)
        if still > 30:
            want = (-want[0], -want[1])
    yaw = third_cam.view_yaw(st)
    return max(KEY.values(), key=lambda k: sum(a_ * b_ for a_, b_ in zip(third_cam.by_screen(SCREEN[k], yaw), want)))


def run_over(here, there, how):
    """From a few steps short of the way into there, hold Shift and the key toward it till you're over: no waiting."""
    st = g.current_state
    p, d = approach(st, there, back_n=6)
    if p is None:
        check(False, "%s: a way into %s (%s)" % (here, there, how))
        return None
    _place(st, p)
    cold = not seamless.ready(g, there)
    SEEN[:], SLOW[:] = [], []
    held0 = seamless.STATS["held"]
    ex, _ok = _exits(st)
    e = next(((p[0] + d[0] * i, p[1] + d[1] * i) for i in range(1, 9) if ex.get((p[0] + d[0] * i, p[1] + d[1] * i)) == there), None)
    HELD["key"] = KEY[d]
    ride, worst, n, last, still, hold = None, 0.0, 0, None, 0, []
    try:
        while story.current_area_key != there and n < 900:
            _shoo()
            if g.current_state is st:
                if ride is None:
                    ride = rides.active(st) or (st._cycling() and "bike" if getattr(st, "run", None) is not None else None)
                HELD["key"] = steer(st, e or (p[0] + d[0] * 9, p[1] + d[1] * 9), still)
                if free_move.on(st):   # (free movement's own way for a check to hold the arrows: src/world/free_move.py)
                    st._fm_way = SCREEN[HELD["key"]]
                at = tuple(st.run.player) if getattr(st, "run", None) is not None else tuple(st.player)
                still = still + 1 if at == last else 0
                last = at
            holding = getattr(g.current_state, "_hold_from", None) is not None
            f = frame()
            if holding:
                hold.append(f)
            else:
                worst = max(worst, f)
            n += 1
            if f > 0.05 and not holding:
                SLOW.append((n, type(g.current_state).__name__, round(f * 1000)))
            if area_changes.ACTIVE is not None:
                break
        HELD["key"] = None   # (there: the keys let go, and on a few frames as you stand)
        st.__dict__.pop("_fm_way", None)
        for _ in range(6):
            worst = max(worst, frame())
        while type(g.current_state).__name__ == "AreaTransitionState" and n < 1200:
            holding = getattr(g.current_state, "_hold_from", None) is not None
            f = frame()
            if holding:
                hold.append(f)
            worst = worst if holding else max(worst, f)
            n += 1
    finally:
        HELD["key"] = None
        st.__dict__.pop("_fm_way", None)
    wiped = area_changes.ACTIVE is not None or getattr(g, "_fade_left", 0) > 0
    ok = story.current_area_key == there and SEEN and all(s for _t, s, _h in SEEN) and not wiped
    print("   (%s -> %s %s%s: %d frames, %s, worst frame %.0f ms%s)" % (here, there, how, " on " + str(ride) if ride else "",
          n, ("held for it %.1f s, %d frames, %.0f ms a frame at most" % (_wall(hold), len(hold), max(hold) * 1000)) if hold
          else "ready", worst * 1000, "" if cold else "; was in already"))
    HOLDS.append((region_now[0], here, there, how, _wall(hold)))
    check(len(hold) <= HOLD_MAX, "%s -> %s %s: the hold for it ended once it was in (%d frames)" % (here, there, how, len(hold)))
    if SLOW:
        print("   (frames over 50 ms: %s)" % SLOW[:8])
    check(ok, "%s -> %s %s: one seamless step, no wipe, no fade (%s)" % (here, there, how, SEEN))
    check(worst < 0.1, "%s -> %s %s: walking, over the edge and on, no frame over 100 ms (%.0f ms; the hold apart)" % (here, there, how, worst * 1000))
    return ride


if not os.environ.get("CHECKS_NO_MEMTRIM"):   # (12-20: the harness's own collection when memory grows - harness_head's
    _DS_mem.__init__ = _ds_init0               #  _ds_init_mem - landed on the timed arrival, 150 ms the game never spends;
for region, (a, b, c) in WALKS.items():   #          between the regions instead)
    _gc_mem.collect()
    print("%s:" % region)
    region_now[0] = region
    enter(a, a)
    check(seamless.open_world(g, a) and b in seamless.ways(g, a) and c in seamless.ways(g, b),
          "%s: %s, %s and %s joined" % (region, a, b, c))
    check(seamless._region(g) == region and seamless.on(g), "%s: the save reads as %s, the switch on" % (region, seamless._region(g)))
    run_over(a, b, "running")
    ride = run_over(b, c, "riding")
    print("   (%s's ride in this save: %s)" % (region, ride or "none here - running"))
print("held for: %d crossings of %d" % (seamless.STATS["held"], seamless.STATS["crossed"]))
for r_, a_, b_, how_, t_ in HOLDS:
    print("   hold %-7s %s -> %s %s: %.1f s" % (r_, a_, b_, how_, t_))
print("##### %d failures" % len(fails))
