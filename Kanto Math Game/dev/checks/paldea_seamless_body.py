# Paldea's seamless trial (12-18, Systems 2 - Jordan: "Do the seamless map"): the open world walked with no screen between
# areas. Each area's own 3D scene is the chunk (already in world space: assets/3d/paldea/_world.json, from
# dev/tools/paldea_seamless_bake.py); the next areas stream in on a worker thread and draw beside this one; stepping over an
# old seam swaps maps with no wipe. Behind Options > Gameplay > "Seamless world" (off: map by map, as before). src/world/seamless.py
#   bash dev/checks/run.sh paldea_seamless
import json
import time
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


from src.core import pace, settings
from src.dungeon import live3d
from src.states.overworld import PlayState
from src.world import seamless

g.dungeon_routes = True
g.walk_towns = True
g.live3d_headless = True
story.starting_region = "PALDEA"
story.story_flags.update(paldea_version="SCARLET")
story.story_flags.pop("pd_ride_climb", None)
story.autosave = False
story.prefs.pop("seamless_world", None)

print("the switch:")
check(settings.DEFAULTS.get("seamless_world") is False and not seamless.on(g),
      "off unless chosen in Options (map by map stays the default)")
W = json.load(open("assets/3d/paldea/_world.json", encoding="utf-8"))
check(len(W) >= 92, "%d outdoor scenes placed in the world" % len(W))
A, B, C = "PALDEA_AREA_ONE_ROAD", "PALDEA_AREA_ONE_NORTH", "PALDEA_AREA_THREE"
LIMIT = 0.1   # (seamless_walk_lib.LIMIT: crossings 20-25 ms typical, worst seen 83 ms; room for a busy PC)
check(seamless.crossing(g, A, B) is False, "switched off, a crossing is the old one")


def on(area, last, at=None):
    story.current_area_key, story.last_area_key = area, last
    story.story_flags["visited_" + area] = True
    g.walk_town_pos = None
    g.change_state(PlayState(g))
    for _ in range(3):
        g.current_state.update()
        g.current_state.draw()
    st = g.current_state
    if at is not None:
        st.run.player = list(at) if isinstance(st.run.player, list) else tuple(at)
    return st


from src.states.overworld.dungeon import DungeonState as _DS_walk


def _step_aside(self, mover):   # (12-18, the walker flake: these walks time the seams, not battles - a wild Pokemon met on
    if mover in self.run.floor.movers:   # the way steps aside instead of starting one)
        self.run.remove(mover)


_DS_walk._meet_wild = _step_aside
_change0 = g.change_state


def _no_wild(new, *a, **k):   # (and one met any other way - a roamer on the way in, a step in the grass: no battle either)
    if type(new).__name__ == "WildBattleState":
        return None
    return _change0(new, *a, **k)


g.change_state = _no_wild


def frame():
    t = time.perf_counter()
    pace.busy(True)   # (as Game.run - seamless_walk_lib.frame)
    g.current_state.update()
    if not g.__dict__.pop("hold_draw", False):   # (as Game._frame: a seamless step's new place drawn from the next frame)
        g.current_state.draw()
    took = time.perf_counter() - t
    pace.busy(False)
    time.sleep(max(0.0, 1 / 60 - took))
    return took


def approach(st, there):
    fl = st.run.floor
    ex = [p for p, k in fl.exits.items() if k == there]
    for e in ex[len(ex) // 2:] + ex[:len(ex) // 2]:
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            back = [(e[0] - dx * i, e[1] - dy * i) for i in range(1, 5)]
            if all(fl.walkable(*b) and b not in fl.exits for b in back):
                return back[-1], (dx, dy)
    return None, None


st = on(A, B)
for _ in range(5):
    frame()
check(seamless.STATS["started"] == 0, "switched off, nothing streams (%s)" % seamless.STATS)

print("switched on:")
story.prefs["seamless_world"] = True
check(seamless.open_world(g, A) and seamless.open_world(g, B) and seamless.open_world(g, "PALDEA_MESAGOZA")
      and not seamless.open_world(g, "PALDEA_ACADEMY") and not seamless.open_world(g, "INLET_GROTTO"),
      "routes and towns are open world (12-18, Jordan met screens at Paldea's towns); the Academy and caves keep their doors")
dx_, dz_ = seamless.offset(g, A, B)
wa, wb = W[seamless.scene_name(g, A)]["at"], W[seamless.scene_name(g, B)]["at"]
check((dx_, dz_) == (wb[0] - wa[0], wb[1] - wa[1]), "the next area sits at its place in the world (%s, %s)" % (dx_, dz_))
try:
    p, (dx, dy) = approach(st, B)
    st.run.player = p
    for _ in range(2):
        st.step(dx, dy)
        for _ in range(12):
            frame()
    n, worst = 0, 0.0
    while not seamless.ready(g, B) and n < 3000:
        worst = max(worst, frame())
        time.sleep(0.004)
        n += 1
    check(seamless.ready(g, B), "%s streamed in while you walk: %d frames, worst %.3f s" % (B, n, worst))
    sc = st._dl_live()[0]
    frame()
    got = [x for x in sc.neighbours if x[0] is live3d._SCENES.get(("sv", seamless.scene_name(g, B), (0, 0)))]
    check(bool(got), "drawn beside this area (%d beside)" % len(sc.neighbours))
    whole = live3d.Scene(seamless._path(g, seamless.scene_name(g, B)), (0, 0))
    nb = got[0][0] if got else None
    check(nb is not None and len(nb.parts) == len(whole.parts) and nb._flat.shape == whole._flat.shape,
          "streamed in, the same scene as loaded whole (%s parts)" % len(whole.parts))
    whole = None
    for _ in range(1):
        st.step(dx, dy)
        for _ in range(12):
            frame()
    face = st.facing
    if "_ds_init0" in globals():   # (the checks' own memory trim - harness_head - is not the game's: not timed)
        _DS_mem.__init__ = _ds_init0
    fr, seen = [], set()
    t0 = time.perf_counter()
    st.step(dx, dy)
    fr.append(time.perf_counter() - t0)
    for _ in range(60):
        seen.add(type(g.current_state).__name__)
        fr.append(frame())
        if story.current_area_key == B and getattr(g.current_state, "run", None) is not None and len(fr) > 2:
            break
    check(story.current_area_key == B and "AreaTransitionState" in seen and len(fr) < 10, "stepped over the old seam into %s in %d frames (%s)" % (B, len(fr), sorted(seen)))
    check(g.current_state.facing == face and not getattr(g, "_fade_left", 0), "no fade, still facing the way you walked")
    after = []   # (12-18, Jordan "cut pauses": walking on into the new area counts too)
    for i in range(36):
        if i % 12 == 0 and getattr(g.current_state, "run", None) is not None:
            g.current_state.step(dx, dy)
        after.append(frame())
    worst = max(fr + after)
    print("   (arrival %.2f s; worst frame at the crossing %.0f ms; crossed %s)" % (max(fr), worst * 1000, seamless.STATS))
    check(worst < LIMIT, "the step over the seam: no frame over %.0f ms (%.0f ms)" % (LIMIT * 1000, worst * 1000))
except Exception as e:
    import traceback
    traceback.print_exc()
    check(False, "walking %s -> %s: %s %s" % (A, B, type(e).__name__, e))

print("cliffs hold:")
HI, LO = "PALDEA_WEST_TWO", "PALDEA_ASADO_DESERT"
st = on(LO, HI, (343, 14))
st.step(0, -1)
for _ in range(60):
    frame()
check(story.current_area_key == LO, "switched on, Asado Desert's way up to West Two is still shut (in %s)" % story.current_area_key)
story.prefs.pop("seamless_world", None)

print("towns' ways out, switched off:")   # (12-19: each town edge listed, so the switch-off game agrees with the open world)
from src.states.overworld.walk_town import custom as _custom
_SP = g.loader.area_data.get("STORY_PROGRESSION", {})
_cm = _custom(g)
_gaps = []
for _k, _v in _SP.items():
    if not (isinstance(_v, dict) and _v.get("region") == "PALDEA" and _v.get("area_type") == "town" and _k in _cm):
        continue
    _ex = (_cm[_k] or {}).get("exits") or {}
    _tv = {o.get("target_area") for o in _v.get("travel_options") or []}
    _gaps += ["%s->%s" % (_k, t) for t in sorted(set(_ex.values() if isinstance(_ex, dict) else ())) if isinstance(t, str)
              and t in _SP and t not in _tv]
check(not _gaps, "every Paldea town edge has its travel entry (%d missing: %s)" % (len(_gaps), ", ".join(_gaps[:6])))
_lp = [o.get("target_area") for o in _SP["LOS_PLATOS"].get("travel_options") or []]
check(_lp == ["PALDEA_AREA_ONE_ROAD"], "Los Platos leads into South Province (Area One), as in Scarlet (%s)" % _lp)
print("##### %d failures" % len(fails))
