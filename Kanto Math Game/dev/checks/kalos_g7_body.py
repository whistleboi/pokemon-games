# Kalos canon gap G7 (12-14, ROADMAP_KALOS "Canon gaps", Tip C): the Gym puzzles' moving parts in live 3D, X's own models
# (kanto_handoff/kalos_map_tools/xgymparts.py -> assets/3d/unova/prop_xy_*): Shalour's rail walls rise a section at a time
# as the skaters are beaten (src/world/kalos_gym_parts.py), Snowbelle's turntables turn half round with their switches.
# Coumarine's vines: X swings its scene's own rope with a CGFX animation - not read yet (a follow-up).
#   bash dev/checks/run.sh kalos_g7
import os

import pygame

from src.states.overworld import CityState, PlayState   # noqa: F401

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "kalos_version": "X"})
from src.world import kalos_gym_parts as KG
SHOTS = os.environ.get("G7_SHOTS")


def parts(st, frames=40):
    out = []
    for _ in range(frames):
        out = KG.props(st, None, lambda x, y: 0.0)
    return out


print("1) X's own models are there")
for n in KG.SHALOUR_WEST + KG.SHALOUR_LAST + ["xy_shalour_hub"] + [s[0] for s in KG.SNOWBELLE]:
    check(os.path.exists("assets/3d/unova/prop_%s.npz" % n), n)

print("2) Shalour: the rail walls rise with the skaters")
for f in KG.SKATERS:
    flags.pop(f, None)
st = town("SHALOUR_CITY", (31, 40), room="gym")
check(getattr(st, "room", None) == "gym", "in Korrina's Gym")
ys = [p[1][1] for p in parts(st)[1:]]
check(len(ys) == 9 and max(ys) == 0.0, f"none beaten: every wall sunk ({ys})")
flags[KG.SKATERS[0]] = True; flags[KG.SKATERS[2]] = True
ys = [p[1][1] for p in parts(st)[1:]]
check(ys[:2] == [KG.RISE] * 2 and max(ys[2:]) == 0.0, f"two beaten: the west rail's first two sections up, from the ring ({[round(y, 1) for y in ys]})")
st.__dict__.pop("_g7_parts", None)
flags[KG.SKATERS[1]] = True; flags[KG.SKATERS[3]] = True
first = [p[1][1] for p in KG.props(st, None, None)[1:]]
ys = [p[1][1] for p in parts(st)[1:]]
check(min(ys) == KG.RISE, f"all four: every wall up, the rail to the entrance too ({[round(y, 1) for y in ys]})")
st.__dict__["_g7_parts"] = {n: 0.0 for n in KG.SHALOUR_LAST}
y1 = [p[1][1] for p in KG.props(st, None, None)[5:]]
check(0.0 < min(y1) < KG.RISE, f"they rise over frames, not at once ({[round(y, 2) for y in y1]})")

print("3) Snowbelle: the turntables turn with their switches")
for k in range(4):
    flags.pop("xy_snowbelle_turn_%d" % k, None)
st = town("SNOWBELLE_CITY", (13, 74), room="gym")
yaws = [p[3][0] for p in parts(st)]
check(len(yaws) == 4 and set(yaws) == {0.0}, f"all four as X starts them ({yaws})")
flags["xy_snowbelle_turn_2"] = True
mid = [p[3][0] for p in KG.props(st, None, None)]
check(0.0 < mid[2] < 180.0, f"the yellow one turning ({mid[2]})")
yaws = [p[3][0] for p in parts(st)]
check(yaws == [0.0, 0.0, 180.0, 0.0], f"turned half round ({yaws})")
if SHOTS:
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), os.path.join(SHOTS, "snowbelle.png"))

print(f"##### {len(fails)} failures")
