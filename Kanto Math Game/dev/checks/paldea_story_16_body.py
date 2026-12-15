# Paldea's walked story, part 16 (12-08): batch 8's story - the False Dragon Titan at Casseroya Lake (the Tatsugiri calls Dondozo, Dondozo again at its den with Arven, then
# the Tatsugiri itself; the Spicy Herba Mystica lets the ride climb). From part 15's save.
# Maps: dev/builders/town_maps/paldea.py ("Batch 8 story"); events src/world/story_events.py; the run's clock
# src/world/paldea_story.py ("slope"). Helpers: dev/checks/paldea_b8_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_16
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
import time as _tm16
_t0 = [_tm16.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm16.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm16.time()




_gs_from = gs_load_save(15)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())


def step_in(area, at, n=400):
    """Onto at: in the map already up (zone scenes fire on the tile you stand on) - not opened again (12-09: Casseroya ~20 s
    an open); else opened there."""
    st = g.current_state
    if getattr(st, "area_key", None) == area and hasattr(st, "_open") and not getattr(st, "room", None):
        st.player = tuple(at)
    else:
        st = town(area, at)
    settle(n)
    return st


print("51) the False Dragon Titan: Dondozo, Dondozo at its den with Arven, then the Tatsugiri; the ride climbs")
heal()
check(flags.get("pd_tusk") and not flags.get("pd_ride_climb"), "after the fourth Titan; the ride can't climb yet")
t = town(CS, open_tile(CS))
k = next((k2 for k2, o in t.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("_from_event") == "paldea_dondozo_1"), None)
t = town(CS, beside(t, k)) if k else t
settle(40)
said.clear()
if k is not None:
    t._talk(k); settle(100)
check(k is not None and "taitaaan" in heard().lower(), f"the Tatsugiri calls the Titan ({k}) {said[:2]}")
fight([(977, 56)], "Dondozo")
check(flags.get("pd_dondozo_1"), f"Dondozo fled {said[-2:]}")
heal()
t = step_in(CS, zone_tile(CS, "pd_dondozo_1"))
fight([(977, 56)], "Dondozo at its den")
check(flags.get("pd_dondozo_2"), f"Dondozo beaten at its den {said[-2:]}")
heal()
for _ in range(2):
    if type(g.current_state).__name__ in BATTLES or flags.get("pd_dondozo"):
        break
    t = step_in(CS, zone_tile(CS, "pd_dondozo_2"))
fight([(978, 57)], "the Tatsugiri, the real Titan")
check(flags.get("pd_dondozo"), f"the False Dragon Titan beaten {said[-2:]}")
for _ in range(2):
    if flags.get("pd_ride_climb"):
        break
    t = step_in(CS, zone_tile(CS, "not:pd_ride_climb"))
check(flags.get("pd_ride_climb") and "climb" in heard().lower(), f"the Spicy Herba Mystica: the ride climbs {said[-2:]}")
shot("p41_false_dragon")
lap("the False Dragon Titan")
gs_write_save(16)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
