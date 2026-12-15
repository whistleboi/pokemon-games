# Paldea's walked story, part 20 (12-09): batch 11, the post-game, from part 19's save (the seas, the inspections, the
# tournament, the Ruin shrines done). Area Zero folded into the walk (Jordan 12-09): the menu-only Area Zero, its Great
# Crater and the menu shrines gone; each walked level's own wild Pokemon (Bulbapedia's tables, by version, the Paradox
# ones after the ending); the legends the old menu held - your own Koraidon / Miraidon in the Zero Lab's machine room, the
# Paradox legends by the lab's door in the Depths (the Blueberry ones gated as before; Terapagos is the Underdepths' now).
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
_dlc = shown_opt(st, lambda c: ((c.get("event") or {}).get("legend") or {}).get("id") in (1024, _mine_leg[1]))
check(_dlc[1] is None, "no legend in the machine room (Terapagos: the Indigo Disk's chamber; yours: the Depths, F3 12-10)")
st = town("PALDEA_AREA_ZERO_DEPTHS", open_tile("PALDEA_AREA_ZERO_DEPTHS")); settle(20)   # (Bulbapedia: the bottom of Area Zero)
k, c, on = shown_opt(st, lambda c: ((c.get("event") or {}).get("legend") or {}).get("id") == _mine_leg[1])
check(on, f"{_mine_leg[0]} waits at the bottom of Area Zero after the ending")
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

print("71) Tera Raids: Galar's dens with Scarlet's own tables - a few crystals on each wild area, each its own raid; stars by progress, 6 after the Ace Tournament; the boss Terastallized")
_MR = g.loader.area_data.get("MAX_RAID") or {}
check(sorted(_MR.get("dens") or {}) == list("123456") and (_MR.get("levels") or {}) == {"1": 12, "2": 20, "3": 35, "4": 45, "5": 75, "6": 90}
      and set(_MR["version_dens"]["SCARLET"]["6"]) != set(_MR["version_dens"]["VIOLET"]["6"]),
      "Scarlet's raid tables: 1-6 stars, its levels (12-90), each version its own")
RK = "PALDEA_AREA_TWO"
from src.states.overworld.route import PlayState as _PS


def route(area, came="PALDEA_MESAGOZA"):   # (a wild area as play opens it: the route walker, where the raids are)
    story.current_area_key, story.last_area_key = area, came
    g.change_state(_PS(g)); settle(40)
    return g.current_state


st = route(RK)
_movers = (getattr(getattr(st, "run", None), "floor", None) and st.run.floor.movers) or []
_cr = [m.payload for m in _movers if isinstance(m.payload, dict) and m.payload.get("action") == "MAX_RAID"]
check(len(_cr) >= 2, f"a few Tera Raid crystals stand on Area Two ({len(_cr)}, {type(st).__name__})")
if len(_cr) >= 2:
    _ra, _rb = st.roll_raid(_cr[0]), st.roll_raid(_cr[1])
    check(_ra and _rb and st.roll_raid(_cr[0]) is _ra and st.roll_raid(_cr[1]) is _rb, f"each crystal keeps its own raid till it's fought ({_ra}, {_rb})")
_badges = story.badges.get("PALDEA", [])
_keep = {f: flags.get(f) for f in ("pd_ace_won", "beat_paldea_champion", "pd_six_star")}
_stars = {}
for _lab, _set, _bd in (("new", {"pd_ace_won": False, "beat_paldea_champion": False}, []),
                        ("champion", {"pd_ace_won": False, "beat_paldea_champion": True}, _badges),
                        ("ace", {"pd_ace_won": True, "beat_paldea_champion": True, "pd_six_star": False}, _badges),
                        ("ten wins", {"pd_ace_won": True, "beat_paldea_champion": True, "pd_six_star": True}, _badges)):
    flags.update(_set); story.badges["PALDEA"] = list(_bd)
    _stars[_lab] = {st._roll_raid_star() for _ in range(400)}
flags.update(_keep); story.badges["PALDEA"] = _badges
check(_stars["new"] <= {1, 2} and _stars["champion"] == _stars["ace"] == _stars["ten wins"] == {3, 4, 5},
      f"stars by progress: 1-2 at the start, 3-5 after the Champion; 6 only on the day's black crystal (12-15: paldea_signoff 9) {_stars}")
if _cr:
    _m0 = next(m for m in _movers if m.payload is _cr[0])
    _f = st.run.floor
    st.run.player = next(((_m0.x + dx, _m0.y + dy) for dy in (3, 4, 2, -3) for dx in (0, 1, -1) if _f.walkable(_m0.x + dx, _m0.y + dy)),
                         st.run.player); settle(20)
    shot("p20_tera_crystals")
    said.clear(); st.action_max_raid(_cr[0])
    cur = until(("WildBattleState",), 600)
    b = getattr(cur, "next_state", None) or cur
    _o = getattr(b, "opponent_pokemon", None)
    _lv = _o is not None and int(_o.level) == int(_MR["levels"][str(_o.raid_star)])
    from src.pokemon import forms as _forms
    check(type(b).__name__ == "WildBattleState" and _o is not None and _lv and getattr(_o, "tera_type", None)
          and getattr(_o, "_story_tera", False) and not _forms.is_dynamax(_o) and len(getattr(b, "raid_allies", None) or []) == 3,
          f"a Tera Raid: {_o and (_o.id, getattr(_o, 'raid_star', None), _o.level, getattr(_o, 'tera_type', None))}, three trainers join, not Dynamaxed {said[-2:]}")
    if type(b).__name__ == "WildBattleState":
        settle(90)
        check(getattr(_o, "_tera_types", None) is not None, f"it Terastallizes as it comes out ({_o.types})")
        shot("p20_tera_raid")
        b.player_won = True; b.exit_battle(); settle(300)
    check(st.roll_raid(_cr[0]) is not None, "the crystal raises a new raid after")
lap("Tera Raids")
gs_write_save(20)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
