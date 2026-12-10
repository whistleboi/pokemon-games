# Paldea's walked story, part 26 (12-09): D2's first half, from part 25's save (after The Teal Mask: pd_kt_done). Bulbapedia's
# "After catching Ogerpon" sections: the Loyal Three back where they were beaten, Lv 70, to catch (Fezandipiti on Oni
# Mountain); the Kitakami Ogre Clan - seven battles, then Muramasa at Kitakami Hall.
# Maps: dev/builders/town_maps/paldea.py ("D2"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_26
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(25)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from collections import deque


def catch(area, pid, lv, vf, label):
    st = town(area, open_tile(area)); settle(20)
    k = next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict)
              and ((c.get("event") or {}).get("legend") or {}).get("id") == pid and st._shown(c)), None)
    check(k is not None, f"{label}: back, to catch")
    if k is None:
        return
    st = town(area, beside(st, k)); said.clear(); st._talk(k)
    cur = until(BATTLES + ("WildBattleState",), 600)
    b = getattr(cur, "next_state", None) or cur
    _o = getattr(b, "opponent_pokemon", None)
    check(type(b).__name__ == "WildBattleState" and _o is not None and int(_o.id) == pid and int(_o.level) == lv and b.victory_flag == vf,
          f"{label}: a wild battle, Lv {lv} ({type(b).__name__} {_o and (_o.id, _o.level)})")
    if type(b).__name__ == "WildBattleState":
        b._record_boss_win(); b.player_won = True; b.exit_battle(); settle(300)
    flags.pop("legend_rematch_" + vf, None)   # (caught)
    check(flags.get(vf), f"{label} caught")


print("92) The Loyal Three return, to catch")
catch("KITAKAMI_PARADISE_BARRENS", 1014, 70, "pd_kt_catch_okidogi", "Okidogi in Paradise Barrens")
catch("WISTFUL_FIELDS", 1015, 70, "pd_kt_catch_munkidori", "Munkidori at Wisteria Pond")
catch("ONI_MOUNTAIN", 1016, 70, "pd_kt_catch_fezandipiti", "Fezandipiti on Oni Mountain")

print("93) The Kitakami Ogre Clan: seven masked trainers, then Muramasa")
OGRE = (("masamune", "MOSSFELL_CONFLUENCE", [(861, 75), (282, 75), (743, 76), (36, 77)]),
        ("hasebe", "FELLHORN_GORGE", [(186, 75), (272, 75), (834, 76), (902, 77)]),
        ("kunitsuna", "ONI_MOUNTAIN", [(703, 75), (76, 75), (478, 76), (473, 77)]),
        ("munechika", "ONI_MOUNTAIN", [(424, 75), (925, 75), (820, 76), (143, 77)]),
        ("kotetsu", "ONI_MOUNTAIN", [(214, 75), (475, 75), (534, 76), (784, 77)]),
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
gs_write_save(26)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
