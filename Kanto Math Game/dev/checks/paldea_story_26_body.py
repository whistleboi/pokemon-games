# Paldea's walked story, part 26 (12-09): D2's first half, from part 25's save (after The Teal Mask: pd_kt_done). Bulbapedia's
# "After catching Ogerpon" sections: the Loyal Three back where they were beaten, Lv 70, to catch (Fezandipiti on Oni
# Mountain). (The Kitakami Ogre Clan moved to part 26b, 12-10, for time: no later part needs its flags.)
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

gs_write_save(26)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
