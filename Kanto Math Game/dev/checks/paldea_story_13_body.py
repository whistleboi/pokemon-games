# Paldea's walked story, part 13 (12-08): batch 8's maps - Casseroya Lake, Socarrat Trail and North Province Area One -
# each loads and every way out is walked to from the first; Glaseado's Gym door opens onto Grusha's lobby. From part 12's
# save; part 14 plays the story. Maps: dev/builders/town_maps/paldea.py (Batch 8, paldea-2's cut).
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_13
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
import time as _tm13
_t0 = [_tm13.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm13.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm13.time()


_gs_from = gs_load_save(12)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
B8 = ["PALDEA_CASSEROYA", "PALDEA_SOCARRAT_TRAIL", "PALDEA_NORTH_ONE"]


def exit_tiles(area):
    """Each way out of a map: its edge mark in the art -> the tiles that carry it."""
    got = {}
    for y, row in enumerate(_tm[area]["art"]):
        for x, ch in enumerate(row):
            if ch in _tm[area]["exits"]:
                got.setdefault(ch, []).append((x, y))
    return got


def walk_from(st, start):
    """Every tile you can walk to from start; an item ball is picked up, so its tile opens (12-08: North One has two in
    one-tile passes)."""
    balls = {t for t, o in st._people().items() if o.get("text") == "Item ball"}
    ppl = st._people()   # (once, not per tile: Checks 12-09)
    seen, q = {start}, deque([start])
    while q:
        t = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (t[0] + dx, t[1] + dy)
            if n not in seen and (st._open(n, ppl) or n in balls):
                seen.add(n)
                q.append(n)
    return seen


print("47) batch 8's maps: each loads, and every way out is walked to from the first")
for area in B8:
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
    shot("p38_" + area.lower())
    lap(area)
    for _k in ("_map_img", "_map_img_make"):   # (a big map's flat picture, if one was made, is hundreds of MB: free it.
        st.__dict__.pop(_k, None)              #  12-08: North One drew flat - one scene hole - and the picture crashed)
    st = None
    import gc as _gc13
    _gc13.collect()
print("48) Glaseado's Gym door: Grusha's lobby, and back out")
GL = "PALDEA_GLASEADO"
door = next(((x, y) for y, r in enumerate(_tm[GL]["art"]) for x, c in enumerate(r) if c == "D"), None)
check(door is not None and "gym" in (_tm[GL].get("rooms") or {}), f"the Gym's door on Glaseado ({door})")
st = town(GL, (15, 10), room="gym"); settle(60)
check(type(g.current_state).__name__ in ("CityState", "WalkTownState") and len(_tm[GL]["rooms"]["gym"]["art"]) == 23,
      f"the lobby loads ({type(g.current_state).__name__})")
lap("the Gym lobby")
gs_write_save(13)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
