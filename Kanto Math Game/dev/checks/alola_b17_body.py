# Alola batch 17 (alola-ahead, 12-01): the playthrough's open items - Island Scan's three missing days (from Jordan's USUM
# Island Scan table), Oricorio's Pom-Pom / Pa'u / Sensu Styles as forms in their own places, and the nectars that change
# a style. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b17
import json
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.starting_region = "ALOLA"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_ad = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))

print("1) Island Scan: every island, every day")
from src.world import alola_scan as _as, alola_scan_data as _asd
import datetime as _dt
_have = {(r[0], r[1]) for r in _asd.SCAN}
check(len(_have) == 28, f"four islands x seven days ({len(_have)} of 28)")
_mon = _dt.date(2026, 11, 30)   # (a Monday)
for _isl, _day, _want in (("MELEMELE", 0, (7, "SEAWARD_CAVE")), ("ULAULA", 0, (220, "TAPU_VILLAGE")),
                          ("PONI", 3, (652, "EXEGGUTOR_ISLAND"))):
    _e = _as.today_entry(_isl, _mon + _dt.timedelta(days=_day))
    check(_e is not None and (_e[3], _e[2]) == _want and _e[2] in _tm, f"{_isl} day {_day}: {_e} (USUM's table: {_want})")

print("2) Oricorio's styles")
_fm = {}
for _f in os.listdir("assets/data"):
    if _f.endswith("_area_data.json"):
        _fm.update(json.load(open(os.path.join("assets", "data", _f), encoding="utf-8")).get("FORM_MAP") or {})
_sd = json.load(open("assets/data/species_data.json", encoding="utf-8"))
for _id, _form, _type in ((7041, "pompom", "ELECTRIC"), (7042, "pau", "PSYCHIC"), (7043, "sensu", "GHOST")):
    _m = _fm.get(str(_id)) or {}
    check(_m.get("id") == 741 and _m.get("form") == _form and _m.get("types") == [_type, "FLYING"]
          and (_sd.get(str(_id)) or {}).get("form_of") == 741, f"{_id}: Oricorio's {_form} Style, {_type} / Flying")
    _art = all(os.path.exists(p) for p in ("assets/graphics/sprites/pokemon/altform/741_%s.png" % _form,
                                           "assets/graphics/sprites/pokemon/altform/back/741_%s.png" % _form,
                                           "assets/graphics/dungeon/followers/741_%s.png" % _form))
    check(_art, f"{_form}: battle sprites (front, back) and its walking sheet")
    _p = mk(_id)
    check([str(t).upper() for t in (_p.types or [])] == [_type, "FLYING"], f"{_id} made in the game: {_p.types}")
for _pool, _want in (("MELEMELE_MEADOW_PERCENTAGES", 7041), ("ALOLA_ROUTE_6_PERCENTAGES", 7042),
                     ("PONI_MEADOW_PERCENTAGES", 7043), ("ULAULA_MEADOW_PERCENTAGES", 741)):
    _ks = [int(k) for k in _ad[_pool] if int(k) in (741, 7041, 7042, 7043)]
    check(_ks == [_want], f"{_pool}: Ultra Moon's own style ({_ks})")

print("3) the nectars")
_got = {}
for _k in ("MELEMELE_MEADOW", "ROYAL_AVENUE", "ULAULA_MEADOW", "PONI_MEADOW"):
    for _p in _tm[_k]["people"]:
        for _c in (_p if isinstance(_p, list) else [_p]):
            for _it in ((_c.get("event") or {}).get("gift_item") or {}):
                if _it.endswith("_NECTAR"):
                    _got[_k] = _it
check(_got == {"MELEMELE_MEADOW": "YELLOW_NECTAR", "ROYAL_AVENUE": "PINK_NECTAR", "ULAULA_MEADOW": "RED_NECTAR",
               "PONI_MEADOW": "PURPLE_NECTAR"}, f"each style's flowers give its nectar ({_got})")
from src.states.systems.bag import BagState
_o = mk(741)
_o.level = 30
_o.current_hp = _o.get_max_hp()
story.player_team = [_o]
story.inventory["YELLOW_NECTAR"] = 1
_bag = BagState(g, g.current_state)
_bag.selected_item = "YELLOW_NECTAR"
_bag._back_to_bag = lambda lines: said.extend(lines)
_bag.on_pokemon_select_nectar(0)
_n = story.player_team[0]
check(int(_n.id) == 7041 and [str(t).upper() for t in _n.types] == ["ELECTRIC", "FLYING"] and _n.level == 30
      and not story.inventory.get("YELLOW_NECTAR"), f"Yellow Nectar: Baile -> Pom-Pom, the nectar used up ({_n.id}, {_n.types}; {said})")
story.inventory["RED_NECTAR"] = 1
_bag.selected_item = "RED_NECTAR"
_bag.on_pokemon_select_nectar(0)
check(int(story.player_team[0].id) == 741, "Red Nectar: back to the Baile Style")
story.inventory["RED_NECTAR"] = 1
said.clear()
_bag.on_pokemon_select_nectar(0)
check(story.inventory.get("RED_NECTAR") == 1 and any("effect" in l for l in said), "its own style's nectar does nothing")

print(f"\n##### {len(fails)} failures")
