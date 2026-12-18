# Paldea's seamless trial (12-18, Systems 2 - Jordan: "Do the seamless map"): the open world walked with no screen between
# areas. Each area's own 3D scene is the chunk (already in world space: assets/3d/paldea/_world.json, from
# dev/tools/paldea_seamless_bake.py); the next areas stream in on a worker thread and draw beside this one; stepping over an
# old seam swaps maps with no wipe. Behind Options > Gameplay > "Paldea world" (off: map by map, as before). src/world/seamless.py
#   bash dev/checks/run.sh paldea_seamless
import json
import time
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


from src.core import settings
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
story.prefs.pop("paldea_seamless", None)

print("the switch:")
check(settings.DEFAULTS.get("paldea_seamless") is False and not seamless.on(g),
      "off unless chosen in Options (map by map stays the default)")
W = json.load(open("assets/3d/paldea/_world.json", encoding="utf-8"))
check(len(W) >= 92, "%d outdoor scenes placed in the world" % len(W))
A, B, C = "PALDEA_AREA_ONE_ROAD", "PALDEA_AREA_ONE_NORTH", "PALDEA_AREA_THREE"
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


def frame():
    t = time.perf_counter()
    g.current_state.update()
    g.current_state.draw()
    return time.perf_counter() - t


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
story.prefs["paldea_seamless"] = True
check(seamless.open_world(g, A) and seamless.open_world(g, B) and not seamless.open_world(g, "PALDEA_MESAGOZA"),
      "routes are open world; towns keep their doors")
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
    print("   (arrival %.2f s; crossed %s)" % (max(fr), seamless.STATS))
    check(max(fr) < 3.0, "arrival under 3 s (was a 3.5 s wipe)")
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
story.prefs.pop("paldea_seamless", None)
print("##### %d failures" % len(fails))
