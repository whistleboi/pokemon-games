# Paldea's walked story, part 10 (12-08): batch 7's maps - Alfornada, South Province Area Six, Alfornada Cavern (the
# tunnel under the plateau), the Ruchbah and Caph bases, North Province Areas Three and Two, and Glaseado's north side
# (a_w19's rest) - each loads and every way out is walked to from the first. From part 9's save; parts 11 and 12 play
# the story. Maps: dev/builders/town_maps/paldea.py (Batch 7, paldea-2's cut).
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_10
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
import time as _tm10
_t0 = [_tm10.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm10.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm10.time()


_gs_from = gs_load_save(9)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
B7 = ["PALDEA_ALFORNADA", "PALDEA_SOUTH_SIX", "PALDEA_ALFORNADA_CAVERN", "PALDEA_RUCHBAH_BASE", "PALDEA_NORTH_THREE",
      "PALDEA_CAPH_BASE", "PALDEA_NORTH_TWO", "PALDEA_GLASEADO_NORTH"]


def exit_tiles(area):
    """Each way out of a map: its edge mark in the art -> the tiles that carry it."""
    got = {}
    for y, row in enumerate(_tm[area]["art"]):
        for x, ch in enumerate(row):
            if ch in _tm[area]["exits"]:
                got.setdefault(ch, []).append((x, y))
    return got


def walk_from(st, start):
    """Every tile you can walk to from start (rides not taken)."""
    ppl = st._people()   # (once, not per tile: Checks 12-09)
    seen, q = {start}, deque([start])
    while q:
        t = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (t[0] + dx, t[1] + dy)
            if n not in seen and st._open(n, ppl):
                seen.add(n)
                q.append(n)
        far = getattr(st, "links", {}).get(t)   # (12-11: a link pad walks you to its far pad - Alfornada Cavern's low passage)
        if far and tuple(far) not in seen and t not in getattr(st, "room_links", {}):
            seen.add(tuple(far))
            q.append(tuple(far))
    return seen


print("41) batch 7's maps: each loads, and every way out is walked to from the first")
for area in B7:
    check(area in _tm, f"{area} built")
    if area not in _tm:
        continue
    ex = exit_tiles(area)
    first = next(iter(ex))
    st = town(area, ex[first][0])
    check(type(st).__name__ in ("CityState", "WalkTownState") and st.area_key == area, f"{area} loads ({type(st).__name__})")
    near = set()
    for (x, y) in ex[first]:
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if st._open((x + dx, y + dy)):
                near.add((x + dx, y + dy))
    seen = set()
    for t in near:
        if t not in seen:
            seen |= walk_from(st, t)
    for ch, tiles in ex.items():
        if ch in (_tm[area].get("surf_exits") or ()):   # (12-09, Batch 11: a way out to the sea is swum - paldea_story_19)
            continue
        hit = any((x + dx, y + dy) in seen for (x, y) in tiles for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        check(hit, f"{area}: from '{first}' ({_tm[area]['exits'][first]}) you walk to '{ch}' ({_tm[area]['exits'][ch]})")
    shot("p32_" + area.lower())
    lap(area)
gs_write_save(10)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
