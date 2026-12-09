# Paldea's walked story, part 14 (12-08): batch 8's story - the Glaseado Gym's test: sign up, the Snow Slope Run too slow and then in time, the goal's prize. From part 13's save.
# Maps: dev/builders/town_maps/paldea.py ("Batch 8 story"); events src/world/story_events.py; the run's clock
# src/world/paldea_story.py ("slope"). Helpers: dev/checks/paldea_b8_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_14
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
import time as _tm14
_t0 = [_tm14.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm14.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm14.time()




_gs_from = gs_load_save(13)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())


print("49) the Glaseado Gym: sign up, the Snow Slope Run (too slow, then in time), the goal's prize")
heal()
t = town(GL, (15, 10), room="gym"); settle(60)
check(talk(t, "Receptionist") and flags.get("pd_slope_signup") and "90 seconds" in heard(), f"the lobby signs you up {said[:2]}")
check(talk(t, "Nemona") and not flags.get("pd_grusha") and "no battle" in heard().lower(), f"Nemona watches, no battle {said[-1:]}")
t, k = go_to(GL, "Gym Staff")
check(k is not None and talk(t, "Gym Staff") and flags.get("pd_slope_on"), f"the staff starts the clock ({k}) {said[-2:]}")
goal = zone_tile(GL, "pd_slope_on")
course = walk_from(t, beside(t, k))
check(goal in course, f"the goal {goal} is walked to from the start")
g._pd_slope_t0 -= 100   # (a slow run: past the 90 seconds)
said.clear(); t = town(GL, goal); settle(300)
check(not flags.get("pd_slope") and not flags.get("pd_slope_on") and "too slow" in heard().lower(), f"too slow: try again {said[-2:]}")
t, k = go_to(GL, "Gym Staff")
check(talk(t, "Gym Staff") and flags.get("pd_slope_on"), "the clock again")
said.clear(); t = town(GL, goal); settle(300)
check(flags.get("pd_slope") and not flags.get("pd_slope_on") and "in time" in heard().lower(), f"in time: the test passed {said[-3:]}")
_ice = story.inventory.get("NEVER_MELT_ICE", 0)
t = g.current_state
kk = [k2 for k2, o in t.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Course Staff"]
prize = min(kk, key=lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1])) if kk else None
t = town(GL, beside(t, prize)); settle(40)
said.clear(); t._talk(prize); settle(200)
check(flags.get("pd_slope_prize") and story.inventory.get("NEVER_MELT_ICE", 0) == _ice + 1, f"the prize: Never-Melt Ice {said[-1:]}")
shot("p39_slope")
lap("the Snow Slope Run")
gs_write_save(14)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
