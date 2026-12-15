# Paldea's walked story, part 22b (12-09, split from part 22 for time): D1 part B's caves, wild Pokemon and items, from
# part 22's save - a side part, it writes no save (part 23 goes on from part 22's). Jordan's cut
# (paldea2/d1/D1A_BLOCKOUT.md): Infernal Pass (Crystal Pool inside its ring road), Oni Mountain, Wistful Fields, Mossfell
# Confluence, Fellhorn Gorge, Paradise Barrens, Kitakami Wilds (the Timeless Woods inside) on Scarlet's own ground; the
# four caves as drawn - Oni Mountain's cave, Chilling Waterhead, Oni's Maw, Dreaded Den - joined only at their mouths;
# each area's own wild Pokemon by version (Bulbapedia's tables, the 25 small caves' Pokemon on their area's map);
# Kitakami's item balls and hidden items from the file.
# Maps: dev/builders/town_maps/paldea.py ("D1 part B"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_22b
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(22)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque
_SP = g.loader.area_data["STORY_PROGRESSION"]
OUTS = ("INFERNAL_PASS", "ONI_MOUNTAIN", "WISTFUL_FIELDS", "MOSSFELL_CONFLUENCE", "FELLHORN_GORGE",
        "KITAKAMI_PARADISE_BARRENS", "KITAKAMI_TIMELESS_WOODS")
CAVES = ("ONI_MOUNTAIN_CAVE", "ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP", "CHILLING_WATERHEAD", "ONIS_MAW", "DREADED_DEN")


def exit_tiles(area):
    got = {}
    for y, row in enumerate(_tm[area]["art"]):
        for x, ch in enumerate(row):
            if ch in _tm[area]["exits"]:
                got.setdefault(ch, []).append((x, y))
    return got


print("76b) the rest of Kitakami walked, continued: Mossfell Confluence, Fellhorn Gorge, Paradise Barrens, Kitakami Wilds - each loads, every way out walked to")
for area in OUTS[3:]:
    ex = exit_tiles(area)
    first = next(iter(ex))
    st = town(area, ex[first][0])
    near = {(x + dx, y + dy) for (x, y) in ex[first] for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if st._open((x + dx, y + dy))}
    seen = set()
    for t in near:
        if t not in seen:
            seen |= walk_from(st, t)
    miss = [_tm[area]["exits"][ch] for ch, tiles in ex.items()
            if not any((x + dx, y + dy) in seen for (x, y) in tiles for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))]
    check(type(st).__name__ in ("CityState", "WalkTownState") and not miss, f"{area} loads, every way out walked to from '{_tm[area]['exits'][first]}' {miss}")

print("77) the four caves: joined to the mountain only at their mouths, dark inside")
_out = {k: set(_tm[k]["exits"].values()) for k in CAVES}
check(_out["ONI_MOUNTAIN_CAVE"] == {"ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN", "ONIS_MAW"} and _out["ONI_MOUNTAIN_CAVE_MIDDLE"] == {"ONI_MOUNTAIN_CAVE", "ONI_MOUNTAIN_CAVE_TOP"}
      and _out["ONI_MOUNTAIN_CAVE_TOP"] == {"ONI_MOUNTAIN_CAVE_MIDDLE", "INFERNAL_PASS"} and _out["CHILLING_WATERHEAD"] == {"ONI_MOUNTAIN"}
      and _out["ONIS_MAW"] >= {"ONI_MOUNTAIN"} and _out["DREADED_DEN"] == {"ONI_MOUNTAIN"}, f"the caves' mouths {_out}")
check(all(_tm[k].get("fog3d") for k in CAVES), "each cave clears to its own dark past the walls")
for area in CAVES:   # (a cave's floor comes in pieces - Oni Mountain's cave has a chamber by Infernal Pass apart from the
    st = town(area, tiles_of(area, ".")[0])   #  rest: each piece walked has a way out, none a dead pocket)
    left, pieces = set(tiles_of(area, ".")), []
    face = set(tiles_of(area, "/")) if area.startswith("ONI") else set()   # (climbed, 12-12; paldea_ways checks no one is stuck on foot)
    balls = {k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Item ball"}
    ppl = st._people()   # (once, not per tile: Checks 12-09)
    while left:   # (an item ball in a one-tile passage is picked up and gone: its tile walked)
        seen, q = {next(iter(left))}, deque([next(iter(left))])
        while q:
            t = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (t[0] + dx, t[1] + dy)
                if n not in seen and (st._open(n, ppl) or n in balls or n in face):
                    seen.add(n)
                    q.append(n)
        left -= seen
        pieces.append((any(_tm[area]["art"][y + dy][x + dx] in _tm[area]["exits"] for (x, y) in seen
                          for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                          if 0 <= y + dy < len(_tm[area]["art"]) and 0 <= x + dx < len(_tm[area]["art"][0])), len(seen), min(seen)))
    check(all(p for p, _n, _t in pieces), f"{area}: each of its {len(pieces)} pieces of floor has a way out {[(n, t) for p, n, t in pieces if not p]}")
_bad = [(k, t, v) for k in CAVES for t, v in _tm[k]["edge_to"].items()
        if _tm[k]["art"][int(t.split(",")[1])][int(t.split(",")[0])] in _tm[k]["exits"]
        and _tm[_tm[k]["exits"][_tm[k]["art"][int(t.split(",")[1])][int(t.split(",")[0])]]]["art"][v[1]][v[0]] in "cX#"]
check(not _bad, f"every cave mouth lands on open ground outside {_bad[:4]}")

print("78) each area's own wild Pokemon by version; the small caves' Pokemon on their area's map")
from src.world import version_pools as _vpo
_ver = flags.get("paldea_version")


def pool(area, ver):
    flags["paldea_version"] = ver
    a = _SP[area]
    return {int(k) for k in (g.loader.area_data.get(_vpo.pool_name(story, a, a["wild_pool_percentages"])) or {})}


_fs, _fv = pool("FELLHORN_GORGE", "SCARLET"), pool("FELLHORN_GORGE", "VIOLET")
_rs, _rv = pool("KITAKAMI_REVELERS_ROAD", "SCARLET"), pool("KITAKAMI_REVELERS_ROAD", "VIOLET")
_ps, _pv = pool("KITAKAMI_PARADISE_BARRENS", "SCARLET"), pool("KITAKAMI_PARADISE_BARRENS", "VIOLET")
flags["paldea_version"] = _ver
check(207 in _fs and 207 not in _fv and 190 in _fv and 190 not in _fs, f"Fellhorn Gorge: Gligar in Scarlet, Aipom in Violet")
check(190 in _rv and 190 not in _rs and 877 in _pv and 877 not in _ps, "Reveler's Road's Aipom and Paradise Barrens' Morpeko: Violet's")
_kr = pool("KITAKAMI", _ver or "SCARLET")
_wf = pool("WISTFUL_FIELDS", _ver or "SCARLET")
check({74, 161} <= _kr and {56, 443, 624} <= _wf, "the small caves' Pokemon on their area: Kitakami Road's Geodude, Wistful Fields' Mankey, Gible, Pawniard")
_lv = {k: (_SP[k].get("early") or {}).get("level") for k in OUTS + CAVES[:3]}
check(all(_lv.values()) and _lv["ONI_MOUNTAIN"] < _lv["FELLHORN_GORGE"] < 40, f"each area's own level from Scarlet's tables, before The Way Home {_lv}")
_la = {k: _SP[k].get("level") for k in OUTS + CAVES[:3]}
check(all((_SP[k].get("early") or {}).get("until") == "beat_paldea_champion" for k in _la) and all(50 <= v <= 70 for v in _la.values())
      and _SP["KITAKAMI"]["level"] == 55 < _la["INFERNAL_PASS"], f"...and after it, Scarlet's bolded levels (Lv 51-70) {_la}")
from src.world import levels as _lvm
check(_lvm.canon_area_level(g, "FELLHORN_GORGE") == (70 if flags.get("beat_paldea_champion") else 30),
      f"Fellhorn Gorge's level follows The Way Home ({_lvm.canon_area_level(g, 'FELLHORN_GORGE')}, champion {bool(flags.get('beat_paldea_champion'))})")

print("79) Kitakami's item balls and hidden items, from the file")
_nb = {k: sum(1 for o in _tm[k]["people"] for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Item ball")
       for k in OUTS + CAVES}
_nh = {k: len(_tm[k].get("hidden") or {}) for k in OUTS}
check(sum(_nb.values()) > 400 and all(_nb[k] for k in OUTS) and _nb["CHILLING_WATERHEAD"], f"item balls on every map and in the caves {_nb}")
check(all(_nh.values()) and sum(_nh.values()) > 1000, f"hidden items on every outdoor map {_nh}")
st = town("ONI_MOUNTAIN_CAVE", tiles_of("ONI_MOUNTAIN_CAVE", ".")[0])
_bk = spot_of(st, "Item ball")
_b = next(c for c in _opts(st.people[_bk]) if isinstance(c, dict) and c.get("text") == "Item ball")
_it = next(iter(_b["event"]["gift_item"]))
_had = story.inventory.get(_it, 0) if _it != "balls" else 0
st = town("ONI_MOUNTAIN_CAVE", beside(st, _bk)); said.clear(); st._talk(_bk); settle(100)
check(flags.get(_b["event"]["flag"]) and (_it == "balls" or story.inventory.get(_it, 0) > _had),
      f"an item ball in Oni Mountain's cave: {_it} ({said[-1:]})")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
