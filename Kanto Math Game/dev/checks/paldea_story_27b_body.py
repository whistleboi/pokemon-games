# Paldea's walked story, part 27b (12-10, split from part 27 for time - region-checks: seven whole-map visits): the
# Glitterati's seven meetings (Billy and O'Nare), Kitakami to the Great Crater, from part 27's save. A side part: it writes
# no save (no later part reads pd_gl_* or the Big Nuggets).
# Maps: dev/builders/town_maps/paldea.py ("D2"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_27b
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque


def talk_to(area, label):
    st = town(area, open_tile(area))
    k = spot_of(st, label)
    if k is None:
        return None
    st = town(area, beside(st, k)); settle(30)
    said.clear(); st._talk(k); settle(150)
    return k


print("95) The Glitterati: Billy and O'Nare's seven meetings, Kitakami to the Great Crater")
GL = ((1, "KITAKAMI", "battle", [(53, 65)]), (2, "PALDEA_NORTH_TWO", "BIG_PEARL", 15), (3, "PALDEA_AREA_ONE_EAST", "NUGGET", 15),
      (4, "APPLE_HILLS", "battle", [(53, 65)]), (5, "PALDEA_CASSEROYA", "PEARL_STRING", 10), (6, "PALDEA_GLASEADO_NORTH", "BIG_NUGGET", 10),
      (7, "PALDEA_AREA_THREE", "battle", [(930, 65), (53, 69)]))
st = town("APPLE_HILLS", open_tile("APPLE_HILLS")); settle(20)
check(not any(st._shown(c) for o in st.people.values() for c in _opts(o) if isinstance(c, dict) and c.get("text") == "O'Nare"),
      "O'Nare isn't in Apple Hills before the first meeting")
for n, area, what, x in GL:
    if what == "battle":
        check(talk_event(area, "glitterati_%d" % n), f"meeting {n}: O'Nare challenges you ({area})")
        fight(x, f"O'Nare, meeting {n} ({x})")
    else:
        _had = story.inventory.get(what, 0)
        check(talk_to(area, "O'Nare") is not None and story.inventory.get(what, 0) == _had + x, f"meeting {n}: {x} x {what} ({area}) {said[-1:]}")
    check(flags.get("pd_gl_%d" % n), f"meeting {n} done")
_had = story.inventory.get("BIG_NUGGET", 0)
check(talk_to("PALDEA_AREA_THREE", "O'Nare") is not None and flags.get("pd_gl_prize") and story.inventory.get("BIG_NUGGET", 0) == _had + 25,
      f"the last meeting's prize: 25 Big Nuggets {said[-1:]}")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
