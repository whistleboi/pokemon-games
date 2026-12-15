# Drayden's Gym stacked up the wall (11-30, Jordan: "Rebuild levels stacked"): Black 2's white dragon behind the four
# levels and a black dragon head under each lift pad that carries you to the far pad's level
# (kanto_handoff/unova_map_tools/drayden_gym.py -> assets/3d/unova/121.npz + prop_121_head.npz; src/world/drayden_gym.py).
#   bash dev/checks/run.sh drayden_gym
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import os as _os
import numpy as _np
from src.states.overworld import CityState as _CS
from src.dungeon import live3d as _l3
from src.world import drayden_gym as _dg

print("1) the files")
check(_os.path.isfile("assets/3d/unova/121.npz") and _os.path.isfile("assets/3d/unova/prop_121_head.npz"), "the Gym's scene and the black head")
_z = _np.load("assets/3d/unova/121.npz")
_tall = max(float(_z[k][:, 1].max()) for k in _z.files if k.startswith("v"))
check(_tall > 50, f"the white dragon stands up the wall ({_tall:.0f} tiles high)")

g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
if not _l3.available(g):
    print("   (no OpenGL 3.3 here: the rest skipped)")
else:
    story.story_flags["unova_version"] = "BLACK_2"
    story.enter_region("UNOVA")
    story.current_area_key = "OPELUCID_CITY"; story.story_flags["visited_OPELUCID_CITY"] = True
    story.story_flags["b2_opelucid_thawed"] = True
    g.walk_town_room = ("OPELUCID_CITY", "gym"); g.walk_town_pos = ("OPELUCID_CITY", (15, 27), (0, -1))
    g.change_state(_CS(g))
    t = g.current_state

    def settle(n=40):
        for _ in range(n):
            if getattr(t, "npc_active", False):
                t.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            t.update(); t.draw()

    settle()
    print("2) the levels stand one above another")
    check(_dg.here(t), "in the Gym's room, live 3D")
    hs = [round(t._live_height(*s)) for s in ((15, 27), (15, 21), (14, 12), (15, 5))]
    check(hs[0] < 3 and hs[0] + 10 < hs[1] < hs[2] < hs[3], f"Lucius's level, then two more, Drayden's at the top ({hs})")
    sc = t._live()[0]
    props = _dg.props(t, sc, t._live_height)
    check(len(props) == len(t.links), f"a black head under each lift pad ({len(props)} of {len(t.links)})")

    print("3) the head carries you up")
    for k in range(1, 9):
        story.story_flags.pop("gym_trainer_OPELUCID_CITY_%d" % k, None)
    t.player = t.anim_from = (15, 27); t.facing = (0, -1)
    t.step(0, -1)
    check(t.player == (15, 27) or not getattr(t, "_dride", None), "the pad is dark till a Trainer on the level is beaten: no ride")
    settle(20)   # (its "dark triangle" lines)
    for k in range(1, 9):
        story.story_flags["gym_trainer_OPELUCID_CITY_%d" % k] = True
    g.walk_town_pos = ("OPELUCID_CITY", (15, 27), (0, -1))   # (the pads open as you come in: back in, the Trainers beaten)
    g.change_state(_CS(g))
    t = g.current_state
    settle()
    sc = t._live()[0]
    t.player = t.anim_from = (15, 27); t.anim = 0; t.facing = (0, -1)
    t.step(0, -1)
    check(bool(getattr(t, "_dride", None)), "stepping on the pad: the head lifts off (no warp fade)")
    mid = []
    for n in range(_dg.FRAMES + 5):
        t.update(); t.draw()
        if n == _dg.FRAMES // 2:
            mid = [t._live_feet(), t._live_height(*t._live_feet()), len(_dg.props(t, sc, t._live_height))]
    check(mid and hs[0] < mid[1] < hs[1], f"halfway: you're between the levels ({mid[1] if mid else None})")
    check(mid and mid[2] == len(t.links), "...on the moving head (its pad's head goes with you)")
    check(t.player == (15, 21) and not getattr(t, "_dride", None), f"set down on the second level ({t.player})")
    check(abs(t._live_height(*t.player) - hs[1]) < 0.5, "at its height")
    t.player = t.anim_from = (15, 21); t.anim = 0
    t.step(0, 1)
    for n in range(_dg.FRAMES + 5):
        t.update(); t.draw()
    check(t.player == (15, 28), f"and the pad down takes you back to the bottom ({t.player})")
print(f"##### {fails} failures")
