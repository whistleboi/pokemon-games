# Paldea's walked story, part 18 (12-08): batch 9's Victory Road finale - the Elite Four in the
# Elite Test hall (Rika, Poppy, Larry, Hassel in turn), the roof opens, Geeta on its court (Champion), down to the front,
# Nemona's challenge, her battle in Mesagoza's plaza. From part 17's save. Maps: dev/builders/town_maps/paldea.py ("Batch 9"); helpers:
# dev/checks/paldea_b8_lib.py, paldea_b9_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_18
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
_gs_from = gs_load_save(17)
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

def e4(key, want, flag, label):
    k = talk_event(LG, key, room="elite", at=(24, 60))
    fight(want, label)
    check(flags.get(flag), f"{label} beaten ({k}) {said[-1:]}")
    heal()


print("54) the Elite Test: Rika, Poppy, Larry, Hassel in turn; then the roof opens")
heal()
st = town(LG, (24, 60), room="elite"); settle(40)
check(by_event(st, "paldea_poppy") is None or not st._shown(next(c for c in _opts(st.people[by_event(st, "paldea_poppy")]) if c.get("_from_event") == "paldea_poppy")),
      "Poppy waits her turn")
e4("paldea_rika", [(340, 57), (323, 57), (232, 57), (51, 57), (980, 58)], "pd_rika", "Rika")
e4("paldea_poppy", [(879, 58), (462, 58), (437, 58), (823, 58), (959, 59)], "pd_poppy", "Poppy")
e4("paldea_larry_e4", [(357, 59), (741, 59), (334, 59), (398, 59), (973, 60)], "pd_larry_e4", "Larry")
e4("paldea_hassel", [(715, 60), (612, 60), (691, 60), (841, 60), (998, 61)], "pd_hassel", "Hassel")
st = town(LG, (24, 60), room="elite"); settle(40)
stairs = tiles_of(LG, "^", room="elite")
check(not any(t in st.barred for t in stairs) and stairs[0] in walk_from(st, (24, 60)) | set(stairs)
      and any((x, y + 1) in walk_from(st, (24, 60)) for x, y in stairs), "the roof stairs open, walked to from the court")
check(left_to(st, RF)[0] == RF, f"up to the roof ({getattr(g.current_state, 'area_key', None)})")
lap("the Elite Test")

print("55) Geeta on the roof: the Champion; down to the front; Nemona's challenge and her battle in Mesagoza's plaza")
k = talk_event(RF, "paldea_geeta_champ", at=tuple(g.current_state.player))
check(k is not None and "geeta" in heard().lower(), f"Geeta on her court ({k}) {said[:1]}")
cur = fight([(956, 61), (673, 61), (976, 61), (713, 61), (983, 61), (970, 62)], "Top Champion Geeta")
check(flags.get("pd_geeta_champ"), f"Geeta beaten {said[-1:]}")
heal()
k = talk_event(RF, "paldea_champion")
settle(300)
check(flags.get("pd_champion") and not flags.get("beat_paldea_champion") and getattr(g.current_state, "area_key", None) == LG, f"Champion: Geeta takes you down to the front ({getattr(g.current_state, 'area_key', None)}) {said[:1]}")
st = g.current_state
check(talk(st, "Nemona") or talk(town(LG, beside(st, spot_of(st, "Nemona"))), "Nemona"), "Nemona's at the front")
check(flags.get("pd_nemona_ask") and "plaza" in heard().lower(), f"she asks for a battle in Mesagoza's plaza {said[-1:]}")
k = talk_event(MZ, "paldea_nemona_8")
cur = until(BATTLES, 900)
_t = team_of(cur)
check(type(cur).__name__ in BATTLES and len(_t) == 6 and _t[:5] == [(745, 65), (706, 65), (982, 65), (968, 65), (923, 65)] and _t[5][1] == 66,
      f"Champion Nemona in the plaza ({k}): {_t}")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_nemona_champ"), f"Nemona beaten {said[-2:]}")
shot("p43_champion")
lap("the Champion")
gs_write_save(18)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
