# Paldea's walked story, part 22 (12-09): D1 part B, all of Kitakami walked, from part 21's save. Jordan's cut
# (paldea2/d1/D1A_BLOCKOUT.md): Infernal Pass (Crystal Pool inside its ring road), Oni Mountain, Wistful Fields, Mossfell
# Confluence, Fellhorn Gorge, Paradise Barrens, Kitakami Wilds (the Timeless Woods inside) on Scarlet's own ground; the
# four caves as drawn - Oni Mountain's cave, Chilling Waterhead, Oni's Maw, Dreaded Den - joined only at their mouths;
# each area's own wild Pokemon by version (Bulbapedia's tables, the 25 small caves' Pokemon on their area's map);
# Kitakami's item balls and hidden items from the file.
# Maps: dev/builders/town_maps/paldea.py ("D1 part B"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_22
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(21)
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


print("76) the rest of Kitakami walked: seven maps and four caves on Scarlet's own ground; the menu places gone")
_bad = [k for k in OUTS + CAVES if not (_tm.get(k) and _tm[k]["roofs"]["_picture"]["f"].startswith("sv_ground/"))]
check(not _bad, f"Infernal Pass, Oni Mountain, Wistful Fields, Mossfell, Fellhorn, Paradise Barrens, Kitakami Wilds and the caves walked {_bad}")
check("CRYSTAL_POOL" not in _SP and not [a for a, v in _SP.items() if '"CRYSTAL_POOL"' in str(v).replace("'", '"')],
      "Crystal Pool's menu place gone: it is walked inside Infernal Pass")
check(not [k for k in OUTS + CAVES if _SP[k].get("area_boss") or _SP[k].get("on_enter_event") or _SP[k].get("trainer_pool")],
      "the menu-era bosses and battles are off the walked maps (D1-C's story)")
for area in OUTS[:3]:   # (the other four: part 22b, for time)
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

gs_write_save(22)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
