# The ground sweep's lift (dev/tools/lift_sweep.py, 12-17) puts you on a rock drawn over the land - Infernal Pass's boulders -
# but never up onto a walk-under roof: an awning, a bridge, an arch or tunnel roof, mist, a room's tables. Jordan's card 12-17:
# the same lift for every Paldea place, so the tool has to be safe to run anywhere first. Made-up places, a few tiles each,
# so it needs no sweep and no 3D card. The old way (any covering, steps of 1.2, up to 2.6, rooms too) fails the roof lines.
#   bash dev/checks/run.sh lift_sweep_rules
import importlib.util, json, os, pickle, tempfile

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


spec = importlib.util.spec_from_file_location("lift_sweep", os.path.join("dev", "tools", "lift_sweep.py"))
ls = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ls)


def place(cover, w=15, h=15, solid=True, ch="."):
    """A flat place at height 10, land drawn at your feet everywhere, and over some tiles something more: cover {tile: height over}."""
    T = {}
    for y in range(h):
        for x in range(w):
            ys = [(10.0, 1, 0, True)]
            if (x, y) in cover:
                ys.append((10.0 + cover[(x, y)], 1, 1, solid))
            T[(x, y)] = (10.0, ch, ys)
    return T


def ring(cx, cy, heights):
    """A rock: heights[0] at its middle, one less step each ring out (a dome)."""
    return {(cx + dx, cy + dy): heights[max(abs(dx), abs(dy))] for dx in range(-len(heights) + 1, len(heights))
            for dy in range(-len(heights) + 1, len(heights))}


def flat(x0, y0, x1, y1, over):
    return {(x, y): over for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


rock = ring(7, 7, [1.3, 1.0, 0.7, 0.4])
got, _ = ls.lift(place(rock), covered=True)
check(len(got) == len(rock) and abs(got[(7, 7)] - 11.3) < 1e-6, f"a boulder rising out of the land: stood on, all {len(rock)} tiles ({len(got)})")
got, _ = ls.lift(place(rock), covered=False)
check(not got, f"the first rule leaves land that's drawn alone ({len(got)})")

cases = [("an awning 1.0 over the path", flat(4, 4, 10, 6, 1.0), {}),
         ("a bridge 1.5 over a road", flat(0, 6, 14, 8, 1.5), {}),
         ("a market stall's top 0.9 up, 3 by 3", flat(6, 6, 8, 8, 0.9), {}),
         ("a tunnel's roof 1.6 over, the length of the place", flat(5, 0, 9, 14, 1.6), {}),
         ("a roof 2.0 over", flat(3, 3, 11, 11, 2.0), {}),
         ("mist 0.5 over (see-through)", flat(0, 0, 14, 14, 0.5), {"solid": False})]
for what, cover, kw in cases:
    got, _ = ls.lift(place(cover, **kw), covered=True)
    check(not got, f"{what}: you stay under it ({len(got)} lifted)")
got, _ = ls.lift(place(flat(5, 5, 8, 6, 0.75)), covered=True, indoor=True)
check(not got, f"a table 0.75 up in a room: never stood on ({len(got)})")
got, _ = ls.lift(place(flat(5, 5, 8, 6, 0.75)), covered=True, indoor=False)
check(not got, f"... nor outdoors, where it starts at its full height ({len(got)})")
both = {**flat(0, 0, 14, 2, 1.0), **ring(7, 10, [1.2, 0.9, 0.6, 0.3])}
got, _ = ls.lift(place(both), covered=True)
check(len(got) == 49 and not any(t[1] <= 2 for t in got), f"a rock beside an awning: the rock only ({len(got)})")
step = {(6, 6): 0.3, (7, 6): 0.3, (6, 7): 0.5}   # (a little stall counter / building step, rising 0.3 then 0.5: three tiles)
got, _ = ls.lift(place(step), covered=True)
check(not got, f"a model only three tiles would stand on (a stall's step): left alone ({len(got)})")
got, _ = ls.lift(place(rock, ch="o"), covered=True)
check(not got, f"never in water ({len(got)})")

# the whole tool: REDO keeps a scene's earlier lifts where the new rule doesn't reach, and an indoor scene gets none
with tempfile.TemporaryDirectory() as d:
    here = os.getcwd()
    try:
        os.chdir(d)
        os.makedirs("assets/3d/test")
        json.dump({"P_A": [[[0, 0], 12.0]], "P_B": [[[1, 1], 12.0]]}, open("assets/3d/test/_lifted.json", "w"))
        pickle.dump({"A#0": ("P_A.npz", (0, 0), place(rock)), "B#0": ("P_B.npz", (0, 0), place(rock)),
                     "C#0": ("P_C.npz", (0, 0), place(rock))}, open("d.pkl", "wb"))
        ls.REDO[:] = ["P_A"]
        ls.main(["test=d.pkl"])
        out = json.load(open("assets/3d/test/_lifted.json"))
        a = {tuple(t): h for t, h in out.get("P_A", [])}
        check(len(a) == len(rock) + 1 and a.get((0, 0)) == 12.0, f"REDO: the rock lifted, the earlier lift kept ({len(a)})")
        check(out.get("P_B") == [[[1, 1], 12.0]], "a scene not in REDO keeps its own lifts as they were")
        check("P_C" not in out, "with REDO, a scene not named gets nothing, even one with no lifts yet (a lane touches its own keys)")
    finally:
        ls.REDO[:] = []
        os.chdir(here)

lifted = json.load(open("assets/3d/paldea/_lifted.json", encoding="utf-8"))
check(len(lifted.get("P_INFERNAL_PASS", [])) > 2000, f"Infernal Pass's boulders stay lifted ({len(lifted.get('P_INFERNAL_PASS', []))})")

import numpy as np
from src.dungeon import live3d
sea = np.zeros((16, 16, 4), np.uint8)
sea[...] = (64, 120, 160, 255)
sheet = np.array([[0, 13.5, 0], [4, 13.5, 0], [0, 13.5, 4]] * 2, "f4")
check(live3d.is_water_sheet(sea) or live3d._water(sea, sheet), "Paldea's sea sheet is water to the ground sweep: never ground over your feet (12-17)")
got, _ = ls.lift(place(flat(0, 0, 14, 14, 0.3), solid=False), covered=True)
check(not got, f"...so wading in a shallow sea 0.3 deep: you stay in it, not on its surface ({len(got)} lifted)")
_sea = [k for k in ("P_SOUTH_SEA_3", "P_NORTH_SEA_2", "P_NORTH_SEA_4") if any(abs(h - 13.5) < 0.01 for _t, h in lifted.get(k, []))]
check(not _sea, f"no shallow sea of group 2 has you standing on the water's surface {_sea}")

print("##### %d failures" % len(fails))
