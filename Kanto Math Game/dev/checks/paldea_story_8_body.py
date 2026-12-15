# Paldea's walked story, part 8 (12-08): batch 6's maps - Medali, Montenevera, West Province Area Three, Glaseado
# (a_w17 with a_w19's south-east piece), Dalizapa Passage (its mouths and the tunnel) and Tagtree re-cut north - each
# loads and every way out is walked to from the first. From part 7's save; part 9 plays the story.
# Maps: dev/builders/town_maps/paldea.py (Batch 6, paldea-2's cut).
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_8
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
import time as _tm8
_t0 = [_tm8.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm8.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm8.time()


_gs_from = gs_load_save(7)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
B6 = ["PALDEA_MEDALI", "PALDEA_MONTENEVERA", "PALDEA_WEST_THREE", "PALDEA_GLASEADO", "PALDEA_DALIZAPA", "PALDEA_TAGTREE"]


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
    return seen


print("37) batch 6's maps: each loads, and every way out is walked to from the first")
for area in B6:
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
    shot("p28_" + area.lower())
    lap(area)
# Every Paldea person's own look is in dungeon_sprites.json "figures" (12-08: none were, so all drew the one townsperson;
#  python dev/builders/unova_figures.py paldea writes them - run it whenever people change)
def _paldea_looks():   # (as dev/builders/unova_figures.py looks("paldea"), read from the built town_maps.json: importing the
    out = {}           #  builder took 52 s, 12-08)
    for key, m in _tm.items():
        if not (key.startswith("PALDEA_") or key in ("CABO_POCO", "INLET_GROTTO", "LOS_PLATOS")):
            continue
        places = [m] + list((m.get("rooms") or {}).values())
        for sm in m.get("story_maps") or []:
            if isinstance(sm.get("map"), dict):
                places += [sm["map"]] + list((sm["map"].get("rooms") or {}).values())
        for pl in places:
            for p in pl.get("people", []):
                for o in (p if isinstance(p, list) else [p]):
                    look = str(o.get("_look", "")) if isinstance(o, dict) else ""
                    if look.startswith("sheet:"):
                        out[f"{key}:{o['text']}"] = {"sheet": look[6:]}
                    elif look.startswith(("pokemon:", "mon:")):
                        out[f"{key}:{o['text']}"] = dict({"pokemon": int(look.split(":")[1])}, **({"form": look.split(":")[2]} if look.count(":") > 1 else {}))
                    elif look == "none":
                        out[f"{key}:{o['text']}"] = {"draw": "none"}
    return out
_want = _paldea_looks()
_have = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]
_own = {k for k, v in _have.items() if v.get("own")}   # (a crowd's one name: each drawn by their own "_look", F10 12-13)
_miss = sorted(k for k, v in _want.items() if k not in _own and _have.get(k) != v)
check(not _miss, f"every Paldea person has their own look ({len(_want)}; missing {_miss[:5]})")
# Every Paldea area's wild pools are where the game looks them up: the area file's top level (12-08: 19 sat inside
#  STORY_PROGRESSION, so from Area Two on nothing was wild)
_ad = json.load(open("assets/data/paldea_area_data.json", encoding="utf-8"))
_bad = sorted({v for k, a in _ad["STORY_PROGRESSION"].items() if k.startswith(("PALDEA_", "INLET", "CABO")) and isinstance(a, dict)
               for f, v in a.items() if f.endswith("pool_percentages") and isinstance(v, str) and not _ad.get(v)})
_inside = sorted(k for k in _ad["STORY_PROGRESSION"] if k.endswith("_PERCENTAGES"))
check(not _bad and not _inside, f"Paldea's wild pools all found at the top level (missing {_bad[:5]}, inside {_inside[:5]})")
gs_write_save(8)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
