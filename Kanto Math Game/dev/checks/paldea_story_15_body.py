# Paldea's walked story, part 15 (12-08): batch 8's story - Grusha on his court (the Ice Badge, TM124), then Nemona and Geeta in the lobby. From part 14's save.
# Maps: dev/builders/town_maps/paldea.py ("Batch 8 story"); events src/world/story_events.py; the run's clock
# src/world/paldea_story.py ("slope"). Helpers: dev/checks/paldea_b8_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_15
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
import time as _tm15
_t0 = [_tm15.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm15.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm15.time()




_gs_from = gs_load_save(14)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())


print("50) Grusha on his court, then Nemona and Geeta in the lobby")
heal()
t, k = go_to(GL, "Grusha")
gym_out = beside(t, next((x, y) for y, r in enumerate(_tm[GL]["art"]) for x, c in enumerate(r) if c == "D"))
check(k is not None and any(abs(k[0] - a) + abs(k[1] - b) <= 2 for (a, b) in walk_from(t, gym_out)),
      f"Grusha's court {k} is walked to from the Gym's door")
check(talk(t, "Grusha"), f"Grusha {said[:1]}")
cur = until(BATTLES, 900)
check(team_of(cur) == [(873, 47), (614, 47), (975, 47), (334, 48)] and tera_of(cur, 334) == ["ICE"],
      f"Grusha's team, Altaria Tera Ice ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_grusha") and "ICE" in [str(b).upper() for b in (story.badges.get("PALDEA") or [])],
      f"the Ice Badge ({story.badges.get('PALDEA')})")
check(story.inventory.get("TM124"), "TM124 Ice Spinner")
t = town(GL, (15, 10), room="gym"); settle(60)
check(talk(t, "Nemona") and flags.get("pd_grusha_league") and "league" in heard().lower(), f"Nemona and Geeta: on to the League {said[-2:]}")
shot("p40_grusha")
lap("Grusha")
gs_write_save(15)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
