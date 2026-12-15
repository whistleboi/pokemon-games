# Paldea's walked story, part 26b (12-10, split from part 26 for time - region-checks: each visit to a whole Kitakami map
# pays the live-3D setup): the Kitakami Ogre Clan - seven masked trainers, then Muramasa at Kitakami Hall - from part 26's
# save. A side part: it writes no save (part 27 goes on from part 26's; no later part reads pd_kt_ogre_*).
# Maps: dev/builders/town_maps/paldea.py ("D2"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_26b
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(26)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque


print("93) The Kitakami Ogre Clan: seven masked trainers, then Muramasa")
OGRE = (("masamune", "MOSSFELL_CONFLUENCE", [(861, 75), (282, 75), (743, 76), (36, 77)]),
        ("hasebe", "FELLHORN_GORGE", [(186, 75), (272, 75), (834, 76), (902, 77)]),
        ("kunitsuna", "ONI_MOUNTAIN", [(703, 75), (76, 75), (478, 76), (473, 77)]),
        ("munechika", "ONI_MOUNTAIN", [(424, 75), (925, 75), (820, 76), (143, 77)]),
        ("kotetsu", "ONI_MOUNTAIN_CAVE_MIDDLE", [(214, 75), (475, 75), (534, 76), (784, 77)]),
        ("kanemitsu", "KITAKAMI_PARADISE_BARRENS", [(38, 75), (275, 75), (609, 76), (549, 77)]))
for n, area, team in OGRE:
    check(talk_event(area, "kitakami_ogre_" + n), f"{n.title()} of the Ogre Clan, in {area}")
    fight(team, f"{n.title()} (Lv 75-77)")
    check(flags.get("pd_kt_ogre_" + n), f"{n.title()} beaten")
st = town("KITAKAMI_HALL", open_tile("KITAKAMI_HALL")); settle(20)
check(spot_of(st, "Muramasa") is not None and not any(st._shown(c) for o in st.people.values() for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Muramasa"), "Muramasa isn't at the Hall while one of the seven is unbeaten")
check(talk_event("APPLE_HILLS", "kitakami_ogre_raikiri"), "Raikiri, the seventh, in Apple Hills")
fight([(26, 75), (476, 75), (405, 76), (738, 77)], "Raikiri (Lv 75-77)")
check(talk_event("KITAKAMI_HALL", "kitakami_ogre_muramasa"), "all seven beaten: Muramasa waits at Kitakami Hall")
fight([(94, 75), (342, 75), (709, 76), (356, 77), (983, 80)], "Muramasa (Gengar ... Kingambit, Lv 75-80)")
check(flags.get("pd_kt_ogre_muramasa"), "the Ogre Clan disbands")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
