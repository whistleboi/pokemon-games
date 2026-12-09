# Paldea's walked story, part 17 (12-08): batch 9's maps - the Pokemon League's hill (from South Province Area Two and
# back), its door to Rika's interview room, the Elite Test hall and the roof - and Rika's interview, a pick-list quiz: a
# wrong answer starts it again. From part 16's save. Maps: dev/builders/town_maps/paldea.py ("Batch 9"); helpers:
# dev/checks/paldea_b8_lib.py, paldea_b9_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_17
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
_gs_from = gs_load_save(16)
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

print("52) the League's hill: in from Area Two and back out; its door, the interview room, the Elite Test hall, the roof")
check(LG in _tm and RF in _tm and set(_tm[LG].get("rooms") or {}) == {"lobby", "elite"}, f"the League, its two rooms and the roof built")
edge = tiles_of(LG, next(c for c, v in _tm[LG]["exits"].items() if v == AT2))
st = town(LG, beside(town(LG, edge[0]), edge[len(edge) // 2]))
check(type(st).__name__ in ("CityState", "WalkTownState") and st.area_key == LG, f"the League loads ({type(st).__name__})")
seen = walk_from(st, tuple(st.player))
door = tiles_of(LG, "D")
check(door and any((door[0][0] + dx, door[0][1] + dy) in seen for dx, dy in ((0, 1), (1, 0), (-1, 0))),
      f"the League's door {door} is walked to from Area Two's edge")
check(any(o.get("action") == "HEAL" for o in st.people.values() if isinstance(o, dict)) or "Pokemon Center" in str(st.people),
      "the hill's Pokemon Center counter")
check(left_to(st, AT2)[0] == AT2, f"out to Area Two ({g.current_state.area_key})")
st = g.current_state
check(left_to(st, LG)[0] == LG, f"and back to the League ({g.current_state.area_key})")
lap("the hill")
st = town(LG, (7, 9), room="lobby"); settle(40)
check(getattr(st, "room", None) == "lobby", f"the interview room loads ({getattr(st, 'room', None)})")
up = tiles_of(LG, "^", room="lobby")
check(up and all(t in st.barred for t in up), f"the way to the Elite Test is shut before the interview {up}")
st = town(LG, (24, 94), room="elite"); settle(40)
check(getattr(st, "room", None) == "elite", "the Elite Test hall loads")
stairs = tiles_of(LG, "^", room="elite")
check(stairs and all(t in st.barred for t in stairs), f"the roof stairs are shut before the Elite Test {stairs[:2]}")
south = tiles_of(LG, "v", room="elite")
check(south and walk_from(st, (24, 94)) & {(x, y - 1) for x, y in south}, "the hall's south end is its way back")
st = town(RF, open_tile(RF)); settle(40)
check(getattr(st, "area_key", None) == RF and len(walk_from(st, tuple(st.player))) > 400,
      f"the roof loads, its court walked ({len(walk_from(st, tuple(st.player)))} tiles)")
check(left_to(st, LG) == (LG, "elite") and tuple(g.current_state.player) in walk_from(g.current_state, (24, 60)),
      f"the roof's stairs down: back in the hall by its stairs ({getattr(g.current_state, 'room', None)} {g.current_state.player})")
lap("the rooms and the roof")

print("53) Rika's interview: a pick-list quiz; a wrong answer starts again")
check(flags.get("pd_grusha") and not flags.get("pd_interview"), "eight Badges, no interview yet")
k = talk_event(LG, "paldea_rika_interview", room="lobby", at=(7, 9))
check(k is not None and "interview" in heard().lower(), f"Rika greets you ({k}) {said[:2]}")
check(picks(0, 1, 0, 2, 0) and not flags.get("pd_interview") and "start again" in heard().lower(), f"one wrong: try again {said[-1:]}")
t = g.current_state
said.clear(); t._talk(k); settle(100)
check(picks(0, 1, 0, 2, 2) and flags.get("pd_interview") and "passed" in heard().lower(), f"all right: passed {said[-2:]}")
st = town(LG, (7, 9), room="lobby"); settle(40)
check(up and not any(t in st.barred for t in up), "the way to the Elite Test opens")
check(left_to(st, "ROOM:elite")[1] == "elite", f"through to the Elite Test hall ({getattr(g.current_state, 'room', None)})")
shot("p42_league_interview")
lap("the interview")
gs_write_save(17)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
