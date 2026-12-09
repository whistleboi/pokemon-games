# Paldea's walked story, part 19 (12-08): batch 9's other finales - Arven at the lighthouse
# (Path of Legends), Clive at the Academy's doors, Penny in the schoolyard, the Director's office, Penny's TM169 on the
# school stairs (Starfall Street). From part 18's save. Maps: dev/builders/town_maps/paldea.py ("Batch 9"); helpers:
# dev/checks/paldea_b8_lib.py, paldea_b9_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_19
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
_gs_from = gs_load_save(18)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import time as _clock_b9


def lap(name):   # (defined after the save is loaded: making an earlier part's save runs its body, with its own lap)
    if not GS_MAKING:
        print(f"   ({name}: {_clock_b9.time() - _t0_b9[0]:.0f} s)", flush=True)
    _t0_b9[0] = _clock_b9.time()


_t0_b9 = [_clock_b9.time()]

AC = "PALDEA_ACADEMY"
PP = "PALDEA_ROUTE_1"
print("56) Path of Legends: Arven's battle at the lighthouse")
heal()
check(flags.get("pd_dondozo") and not flags.get("path_of_legends_complete"), "all five Herba Mystica; the path not yet ended")
k = talk_event(PP, "paldea_arven_lab", room="lighthouse", at=(7, 6))
fight([(820, 58), (949, 61), (934, 62), (952, 60), (91, 59), (943, 63)], "Arven at the lighthouse")
check(flags.get("path_of_legends_complete"), f"Path of Legends complete ({k}) {said[-2:]}")
heal()
lap("Arven")

print("57) Starfall Street: Clive (Clavell) at the doors, Penny in the schoolyard, the office, Penny's TM169")
check(all(flags.get(f) for f in ("pd_giacomo", "pd_mela", "pd_atticus", "pd_ortega", "pd_eri")), "all five Team Star squads beaten")
k = talk_event(AC, "paldea_clavell")
settle(100)
cur = until(BATTLES, 900)
_t = team_of(cur)
check(type(cur).__name__ in BATTLES and _t[:5] == [(765, 60), (460, 60), (130, 60), (855, 60), (591, 60)] and _t[5][1] == 61,
      f"Director Clavell ({k}): {_t} {type(cur).__name__} {said[-3:]}")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_clive"), f"Clavell beaten {said[-1:]}")
st = town(AC, beside(town(AC, (47, 62)), spot_of(g.current_state, "Director Clavell") or (47, 60)))
check(talk(st, "Director Clavell") and "schoolyard" in heard().lower(), f"Clavell isn't Cassiopeia: the schoolyard {said[-1:]}")
heal()
k = talk_event(AC, "paldea_penny", room="schoolyard", at=(59, 58))
fight([(197, 62), (136, 62), (134, 62), (135, 62), (470, 62), (700, 63)], "Penny, Cassiopeia")
check(flags.get("pd_penny"), f"Penny beaten ({k}) {said[-1:]}")
k = talk_event(AC, "paldea_star_office", room="director", at=(7, 14))
check(flags.get("pd_star_office") and "starfall" in heard().lower(), f"the Director's office ({k}) {said[-1:]}")
_tm169 = story.inventory.get("TM169", 0)
k = talk_event(AC, "paldea_penny_tm")
check(flags.get("starfall_street_complete") and story.inventory.get("TM169", 0) == _tm169 + 1,
      f"Penny's TM169 on the stairs; Starfall Street complete ({k}) {said[-1:]}")
shot("p44_starfall")
lap("Starfall Street")
gs_write_save(19)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
