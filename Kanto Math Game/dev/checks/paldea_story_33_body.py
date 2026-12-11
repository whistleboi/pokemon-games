# Paldea's walked story, part 33 (12-10): D4 part B, The Indigo Disk's Area Zero Underdepths walked, from part 27's save -
# a side part like 28-32, it writes no save. Jordan's cut (paldea2/d4/D4A_BLOCKOUT.md, OK'd 12-10): two maps by height
# (UNDERDEPTHS_UPPER, UNDERDEPTHS_LOWER with the pool) and the crystal chamber, from Scarlet's rooms a_w23_d10 / d11; the
# Zero Lab's second lift (opens on pd_ud_open, D4-C); drop and climb spots, a climb spot for every ledge (pick a), the
# ten pits to their landings (pick 3); the five crystal clusters barring the way till their Stellar Pokemon falls
# (pd_ud_gem_a-e, D4-C) and the chamber's passage till A-D are cleared; 20 item balls; the file's wild Pokemon.
# Maps: dev/builders/town_maps/paldea.py ("D4 part B"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_33
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
import os
from collections import deque
from src.pokemon import tms as _tms
import time as _tm33
_t0 = [_tm33.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm33.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm33.time()


UU, UL, UC, LAB = "UNDERDEPTHS_UPPER", "UNDERDEPTHS_LOWER", "UNDERDEPTHS_CHAMBER", "PALDEA_ZERO_LAB"
UD = (UU, UL, UC)
GEMS = ["pd_ud_gem_" + c for c in "abcde"]
_SP = g.loader.area_data["STORY_PROGRESSION"]
for _f in ("pd_kt_done", "beat_paldea_champion", "pd_bb_flown", "bb_league_champion"):
    flags[_f] = True


def near(seen, t):
    return any((t[0] + dx, t[1] + dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))


def ud_reach(start):
    """The Underdepths walked as one place from start (on UU): on foot on each map, through every exit tile with a
    partner (drops, climbs, pits, the chamber's passage) whose map is one of the three. Each map loaded once."""
    st = {}
    for k in UD:
        town(k, open_tile(k)); settle(10)
        st[k] = g.current_state
    seen = {k: set() for k in UD}
    todo = [(UU, start)]
    while todo:
        k, at = todo.pop()
        if at in seen[k]:
            continue
        got = walk_from(st[k], at)
        seen[k] |= got
        for t, to in (_tm[k].get("edge_to") or {}).items():
            x, y = map(int, t.split(","))
            k2 = _tm[k]["exits"].get(_tm[k]["art"][y][x])
            if k2 in UD and (x, y) not in st[k].barred and near(got, (x, y)):
                nb = beside(st[k2], tuple(to))
                if nb not in seen[k2]:
                    todo.append((k2, nb))
    return seen, st


print("113) the maps: the Underdepths' two levels and the chamber, dark, each with its own scene")
check(all(k in _tm for k in UD), "the three maps built")
check(all(_tm[k].get("fog3d") and os.path.exists("assets/3d/paldea/%s.npz" % ("P_CRYSTAL_CHAMBER" if k == UC else "P_" + k))
          for k in UD), "each clears to the dark past the walls and has its live scene")
for k, ch in ((UU, "v"), (UL, "<")):
    n = len(tiles_of(k, ch))
    check(n > 5 and all(t in _tm[k]["edge_to"] for t in ["%d,%d" % p for p in tiles_of(k, ch)]),
          f"{k}: {n} '{ch}' spots ({_tm[k]['labels'].get(ch)}), each with its partner")
_pit = next(c for c, v in _tm[UU]["labels"].items() if v == "PIT")
_pits = tiles_of(UU, _pit)
check(len(_pits) == 10 and all(_tm[UU]["art"][to[1]][to[0]] == "." for to in (_tm[UU]["edge_to"]["%d,%d" % p] for p in _pits)),
      f"the ten pits, each dropping to open floor at its landing ({len(_pits)})")
check(set(_tm[UU]["labels"]) >= set(_tm[UU]["exits"]) and set(_tm[UL]["labels"]) >= set(_tm[UL]["exits"]), "every way out named")
for k, want_to in ((UU, LAB), (UL, UU), (UC, UL)):
    _menu = [o.get("target_area") for o in _SP[k].get("route_menu") or _SP[k].get("travel_options") or []
             if o.get("action") in ("EXIT", None)]
    check(want_to in _tm[k]["exits"].values() and want_to in _menu, f"{k}: a way to {want_to} on the map and in its menu {_menu}")
_lt = [o for o in g.loader.area_data["STORY_PROGRESSION"][LAB]["travel_options"] if o["target_area"] == UU]
check(_lt and _lt[0].get("condition") == "pd_ud_open", f"the Zero Lab's menu: the Underdepths once the lift opens {_lt}")
lap("the maps")

print("114) the Zero Lab's second lift: sealed till the expedition opens it, then down to the Underdepths")
_lift = tiles_of(LAB, next(c for c, v in _tm[LAB]["exits"].items() if v == UU))
flags["pd_ud_open"] = False
st = town(LAB, beside(town(LAB, open_tile(LAB)), _lift[0])); settle(30)
check(_lift and all(t in st.barred for t in _lift), f"sealed {_lift}")
flags["pd_ud_open"] = True
st = town(LAB, beside(st, _lift[0])); settle(30)
check(not any(t in st.barred for t in _lift), "opens on pd_ud_open")
check(left_to(st, UU)[0] == UU, f"down the lift ({getattr(g.current_state, 'area_key', None)} {getattr(g.current_state, 'player', None)})")
settle(60)
shot("p60_underdepths_lift")
_start = tuple(_tm[LAB]["edge_to"]["%d,%d" % _lift[0]])
st = town(UU, beside(town(UU, _start), _start)); settle(30)
check(_tm[UU]["exits"].get(_tm[UU]["art"][_start[1]][_start[0]]) == LAB and left_to(st, LAB)[0] == LAB, f"and back up to the Zero Lab ({getattr(g.current_state, 'area_key', None)})")
lap("the lift")

print("115) walked from the lift: the crystal clusters bar the way till their Stellar Pokemon fall; then every corner")
_door = tiles_of(UL, next(c for c, v in _tm[UL]["exits"].items() if v == UC))
for _f in GEMS:
    flags[_f] = False
_start = beside(st, _start)
seen0, st = ud_reach(_start)
_gem_tiles = {(k, tuple(t)) for k in (UU, UL) for b in _tm[k].get("barred") or [] if any(f in GEMS for f in b["until"]["condition"])
              and len(b["until"]["condition"]) == 1 for t in b["tiles"]}
check(len({b["until"]["condition"][0] for k in (UU, UL) for b in _tm[k]["barred"] if len(b["until"]["condition"]) == 1
           and b["until"]["condition"][0] in GEMS}) == 5 and all(t in st[k].barred for k, t in _gem_tiles),
      f"five clusters standing, {len(_gem_tiles)} tiles barred")
check(_door and _door[0] in st[UL].barred and not seen0[UC], f"the chamber's passage sealed while they stand {_door}")
for _f in GEMS:
    flags[_f] = True
seen, st = ud_reach(_start)
_open = {k: set(tiles_of(k, ".")) for k in UD}
check(all(len(seen[k]) > len(seen0[k]) for k in (UU, UL)), f"cleared, they open more ground {[len(seen0[k]) for k in UD]} -> {[len(seen[k]) for k in UD]}")
check(seen[UC] and near(seen[UL], _door[0]), f"the chamber reached through its passage ({len(seen[UC])} tiles)")
_left = {k: len(_open[k] - seen[k]) for k in UD}
check(all(_left[k] <= len(_open[k]) // 50 for k in UD), f"every map walked from the lift (tiles not reached: {_left})")
lap("the walk")

print("116) the item balls, and the file's wild Pokemon")
_balls = [(k, t) for k in (UU, UL) for t, o in st[k].people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Item ball"]
check(len(_balls) == 51 and all(near(seen[k], t) for k, t in _balls), f"51 item balls (12-10: the Tera Shards too), each reached ({len(_balls)})")
_tmb = next((k, t, c) for k, t in _balls for c in _opts(st[k].people[t]) if isinstance(c, dict)
            and any(str(i).startswith("TM") for i in ((c.get("event") or {}).get("gift_item") or {})))
_tmn = next(i for i in _tmb[2]["event"]["gift_item"] if str(i).startswith("TM"))
_had = _tmn in _tms.owned(story)
s2 = town(_tmb[0], beside(st[_tmb[0]], _tmb[1])); settle(30)
said.clear(); s2._talk(_tmb[1]); settle(80)
check(_tmn in _tms.owned(story) and not _had, f"a ball's {_tmn} picked up {said[-1:]}")
_ad = g.loader.area_data
check(all(_SP[k]["wild_pool_percentages"] == "UNDERDEPTHS_PERCENTAGES" and _SP[k]["battle_type"] == "cave" for k in (UU, UL))
      and _ad["UNDERDEPTHS_PERCENTAGES"] == {"970": 40, "703": 28, "969": 24, "443": 8},
      "Glimmora, Carbink, Glimmet and Gible, as the file's 25")
check(_SP[UC]["area_type"] == "town" and not _SP[UC].get("wild_pool_percentages"), "no wild Pokemon in the chamber")
lap("balls and wild")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
