# Paldea's walked story, part 20 (12-09): batch 11, the post-game, from part 19's save (the seas, the inspections, the
# tournament, the Ruin shrines done). Area Zero folded into the walk (Jordan 12-09): the menu-only Area Zero, its Great
# Crater and the menu shrines gone; each walked level's own wild Pokemon (Bulbapedia's tables, by version, the Paradox
# ones after the ending); the legends the old menu held - your own Koraidon / Miraidon in the Zero Lab's machine room, the
# Paradox legends by the lab's door in the Depths (the Blueberry ones and Terapagos gated as before).
# Maps: dev/builders/town_maps/paldea.py ("Batch 11 part C"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_20
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(19)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json as _json
import time as _clock_b11


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_clock_b11.time() - _t0_b11[0]:.0f} s)", flush=True)
    _t0_b11[0] = _clock_b11.time()


_t0_b11 = [_clock_b11.time()]


def shown_opt(st, pred):
    """(spot, option) of the first option on the map that pred likes - and whether it's shown now."""
    for k, o in st.people.items():
        for c in _opts([o]) if "any" not in o else o["any"]:
            if isinstance(c, dict) and pred(c):
                return k, c, st._shown(c)
    return None, None, False


print("70) Area Zero folded into the walk: the menu-only Area Zero gone; each level's own Pokemon by version, the Paradox ones after the ending; its legends by the lab")
_SP = g.loader.area_data["STORY_PROGRESSION"]
OLD = ("AREA_ZERO", "ZERO_LAB", "GREAT_CRATER_OF_PALDEA", "PALDEA_RUINOUS_SHRINES", "PALDEA_WO_CHIEN_SHRINE")
check(not any(k in _SP for k in OLD) and not [a for a, v in _SP.items() for k in OLD if '"%s"' % k in _json.dumps(v)],
      "the menu-only Area Zero, its crater and the menu shrines are gone, and nothing leads to them")
from src.world import version_pools as _vpo
ANCIENT, FUTURE = set(range(984, 990)) | {1005}, set(range(990, 996)) | {1006}
_side = (flags.get("paldea_version") or "SCARLET")
_bad = []
for _lv in ("UPPER", "LOWER", "DEPTHS"):
    _a = _SP["PALDEA_AREA_ZERO_" + _lv]
    _now = g.loader.area_data.get(_vpo.pool_name(story, _a, _a["wild_pool_percentages"])) or {}
    flags["beat_paldea_champion"] = False
    _then = g.loader.area_data.get(_vpo.pool_name(story, _a, _a["wild_pool_percentages"])) or {}
    flags["beat_paldea_champion"] = True
    _ids_now, _ids_then = {int(k) for k in _now}, {int(k) for k in _then}
    _mine, _other = (ANCIENT, FUTURE) if _side == "SCARLET" else (FUTURE, ANCIENT)
    if not (_now and _then and _ids_now & _mine and not (_ids_now | _ids_then) & _other   # (a few live in the caves all along)
            and len(_ids_then & _mine) < len(_ids_now & _mine) and _ids_then <= _ids_now):
        _bad.append((_lv, sorted(_ids_now & (ANCIENT | FUTURE)), sorted(_ids_then & (ANCIENT | FUTURE))))
check(not _bad, f"each level's own wild Pokemon ({_side}): Paradox ones of your version only after the ending {_bad}")
# the legends: your own Koraidon / Miraidon in the machine room; the Paradox legend by the lab's door; the DLC ones shut
_mine_leg = ("Koraidon", 1007, "caught_koraidon") if _side == "SCARLET" else ("Miraidon", 1008, "caught_miraidon")
st = town("PALDEA_ZERO_LAB", tiles_of("PALDEA_ZERO_LAB", ".", room="deep")[0], room="deep"); settle(20)
k, c, on = shown_opt(st, lambda c: ((c.get("event") or {}).get("legend") or {}).get("id") == _mine_leg[1])
_dlc = shown_opt(st, lambda c: ((c.get("event") or {}).get("legend") or {}).get("id") == 1024)
check(on and not _dlc[2] and _dlc[1] is not None, f"{_mine_leg[0]} waits by the machine; Terapagos stays asleep (Blueberry gates)")
if k is not None and on:
    st.player = beside(st, k); said.clear(); st._talk(k)
    cur = until(BATTLES + ("WildBattleState",), 600)
    b = getattr(cur, "next_state", None) or cur
    _o = getattr(b, "opponent_pokemon", None)
    check(type(b).__name__ == "WildBattleState" and _o is not None and int(_o.id) == _mine_leg[1] and int(_o.level) == 72
          and b.victory_flag == _mine_leg[2], f"a wild battle with {_mine_leg[0]} Lv72 ({_o and (_o.id, _o.level)})")
    if type(b).__name__ == "WildBattleState":
        b._record_boss_win(); b.player_won = True; b.exit_battle(); settle(300)
    flags.pop("legend_rematch_" + _mine_leg[2], None)   # (caught)
ZDK = "PALDEA_AREA_ZERO_DEPTHS"
_pl = ("Walking Wake", 1009) if _side == "SCARLET" else ("Iron Leaves", 1010)
st = town(ZDK, open_tile(ZDK)); settle(20)
k, c, on = shown_opt(st, lambda c: ((c.get("event") or {}).get("legend") or {}).get("id") == _pl[1])
_d4 = [shown_opt(st, lambda c, i=i: ((c.get("event") or {}).get("legend") or {}).get("id") == i) for i in (1020, 1021, 1022, 1023)]
check(on and all(x[1] is not None and not x[2] for x in _d4),
      f"{_pl[0]} prowls by the Zero Lab's door; the four Blueberry Paradox legends stay away")
lap("Area Zero")
gs_write_save(20)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
