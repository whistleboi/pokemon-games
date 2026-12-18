# Braviary's glide off Hisui's cliffs (12-17, Jordan at Veilstone Cape: "shouldn't I be able to glide down off cliffs?" and
# "check glide speed. it seemed slow"): off a sea cliff on Braviary you glide on and down, steerable, faster than running,
# and meeting the sea puts you down on the nearest land (src/world/hisui_rides.py plan / steer, hisui_field._glide).
# Pictures: dev/checks/out/hisui_glide/. Glue after harness_head.py:  bash dev/checks/run.sh hisui_glide
import json
import math
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
flags = story.story_flags
S = "dev/checks/out/hisui_glide"; os.makedirs(S, exist_ok=True)
from src.world import hisui_rides as HR
from src.world import hisui_field as HF
from src.dungeon import core
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
art = _tm["VEILSTONE_CAPE"]["art"]


def shot(name, look=None):
    if look:   # (the camera turned to look the way you're going, as you'd turn it)
        from src.world import third_cam as _tc
        for sw in (0, 90, 180, 270):
            g.current_state._cam_swing = g.current_state._cam_swing_shown = sw
            if _tc.swing_name(g.current_state) == look:
                break
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/{name}.png")


def fly(ds, n=400, steer=None):
    """Let the glide play out (steer: a map way to hold, the first frames); the frames it took."""
    k = 0
    while getattr(ds, "anim", 0) > 0 and k < n:
        if steer and k < 12:
            HR.steer(ds, ds._air, steer)
        ds.anim = max(0, ds.anim - 1)
        HF.tick(ds)
        k += 1
    HF.tick(ds)
    return k


print("1) Veilstone Cape: off the sea cliffs on Braviary")
flags.pop(HR.GLIDE_FLAG, None)
ds = walked("VEILSTONE_CAPE", next((x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == "."))
f, h = ds.run.floor, ds._dl_height
check(ds._dl_live() is not None, "the Cape in the live 3D view")
edges = []
for y in range(f.h):
    for x in range(f.w):
        if not f.walkable(x, y):
            continue
        for d in ((0, -1), (1, 0), (-1, 0), (0, 1)):
            far = [(x + d[0] * k, y + d[1] * k) for k in range(2, 25)]
            if any(0 <= t[1] < f.h and 0 <= t[0] < f.w and art[t[1]][t[0]] == "o" for t in far):
                edges.append(((x, y), d))
check(not any(HR.glide(ds, a, *d) for a, d in edges[::5]), "no Braviary yet: no glide")
flags[HR.GLIDE_FLAG] = True
found = [(a, d, HR.glide(ds, a, *d)) for a, d in edges]
found = [e for e in found if e[2] and h(*e[0]) - h(*e[2]) > 3]
check(len(found) >= 6, f"with Braviary: sea cliffs to glide off ({len(found)} edges, high over the water)")
check(all(f.tile(*t) not in (core.SURF, core.WATER) and f.walkable(*t) for _a, _d, t in found), "every glide comes down on dry land")
sea_ahead = lambda e: sum(1 for k in range(2, 25) if 0 <= e[0][1] + e[1][1] * k < f.h and 0 <= e[0][0] + e[1][0] * k < f.w
                         and art[e[0][1] + e[1][1] * k][e[0][0] + e[1][0] * k] == "o")
a, d, t = max(found, key=lambda e: (sea_ahead(e), h(*e[0])))   # (the cliff with the most open sea before it)
print(f"   the cliff: {a} at {h(*a):.1f} tiles, off it {d} -> {t} at {h(*t):.1f}")
LOOK = {(0, -1): "N", (1, 0): "E", (0, 1): "S", (-1, 0): "W"}
ds.run.player = a; ds.facing = d; ds.anim = 0
settle(3)
shot("0_on_the_cliff_top", LOOK[d])
ds.step(*d)
check(getattr(ds, "_air", None) and ds._air["kind"] == "glide" and tuple(ds.run.player) == tuple(t), "off the edge: Braviary glides")
HF.tick(ds)
n0 = ds._air["n"]
dist = math.hypot(t[0] - a[0], t[1] - a[1])
check(flags.get(HR.GLIDING) and HR.current(story) == "braviary", "in the air on Braviary")
check(n0 == HR.glide_frames(a, t) and dist / max(1, n0 - HR.GLIDE_LIFT) > 0.5,
      f"faster than running (2 tiles in 3 frames would be 0.67; running is 0.33): {dist:.1f} tiles in {n0} frames")
for _ in range(24):
    ds.anim -= 1; HF.tick(ds)
shot("1_gliding_off_veilstone_cape", LOOK[d])
fly(ds)
check(not flags.get(HR.GLIDING) and h(*ds.run.player) < h(*a) - 10, f"landed lower down ({h(*ds.run.player):.1f} from {h(*a):.1f})")
shot("2_landed_below_the_cliff", LOOK[d])

print("2) steering: the arrows held turn the glide")
ds.run.player = a; ds.facing = d; ds.anim = 0; ds._air = None
ds.step(*d); HF.tick(ds)
straight = tuple(ds.run.player)
A = ds._air
d0 = math.atan2(A["to"][1] - A["from"][1], A["to"][0] - A["from"][0])
want = (math.cos(d0 + math.pi / 2), math.sin(d0 + math.pi / 2))   # (held a quarter round from where it's heading)
turned = [HR.steer(ds, A, want) for _ in range(6)]
d1 = math.atan2(A["dir"][1], A["dir"][0]) if A.get("dir") else d0
turn = abs((math.degrees(d1 - d0) + 180) % 360 - 180)
check(all(turned) and abs(turn - 6 * HR.GLIDE_TURN) < 1, f"held to one side: it turns {turn:.0f} degrees in 6 frames, toward the arrow (lands {straight} -> {tuple(ds.run.player)})")
check(not HR.steer(ds, ds._air, (-ds._air["dir"][0], -ds._air["dir"][1])), "never straight back round")
fly(ds)
check(not flags.get(HR.GLIDING) and f.walkable(*ds.run.player) and f.tile(*ds.run.player) not in (core.SURF, core.WATER), "comes down on land")

print("3) the sea: a glide that meets the water sets you on the nearest land")
sea = next(((x, y) for y in range(f.h) for x in range(f.w) if art[y][x] == "o" and f.tile(x, y) in (core.SURF, core.WATER)
            and any(0 <= y + b < f.h and 0 <= x + c < f.w and f.walkable(x + c, y + b) and f.tile(x + c, y + b) not in (core.SURF, core.WATER)
                    for c, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))), None)
got = HR.nearest_land(ds, sea, 999.0) if sea else None
check(got is not None and f.tile(*got) not in (core.SURF, core.WATER) and abs(got[0] - sea[0]) + abs(got[1] - sea[1]) <= 2,
      f"the sea at {sea}: nearest land {got}")
far_out = HR.plan(ds, a, h(*a), d[0], d[1])
check(far_out is not None and f.tile(*far_out) not in (core.SURF, core.WATER), f"straight out to sea from the cliff: put down on land {far_out}")

print("4) only in Hisui, only on Braviary")
flags.pop(HR.GLIDE_FLAG, None)
check(HR.glide(ds, a, *d) is None, "without Braviary: no glide")
flags[HR.GLIDE_FLAG] = True
print(f"##### {len(fails)} failures")
