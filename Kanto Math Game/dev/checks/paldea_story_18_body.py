# Paldea's walked story, part 18 (12-08): all of batch 10, The Way Home. The Zero Gate on West Province Area Three's rim
# (its lobby, Arven, the lift room); Area Zero's three levels (the Upper Field, the Lower Field, the Depths - drop spots
# down, climb spots back up), its four Research Stations (Glimmora, Scream Tail, Great Tusk; a lock in each); the Zero
# Lab's door (the Paradox Pokemon), its hall (the AI Professor), the time machine room (the AI Professor's battle, the
# other Koraidon); home to the Director's office, the Master Ball - Paldea done. From part 17's save.
# Maps: dev/builders/town_maps/paldea.py ("Batch 10"); helpers: dev/checks/paldea_b8_lib.py, paldea_b9_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_18
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
_gs_from = gs_load_save(17)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import time as _clock_b10


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_clock_b10.time() - _t0_b10[0]:.0f} s)", flush=True)
    _t0_b10[0] = _clock_b10.time()


_t0_b10 = [_clock_b10.time()]
W3, ZU, ZL, ZD, LAB, AC = ("PALDEA_WEST_THREE", "PALDEA_AREA_ZERO_UPPER", "PALDEA_AREA_ZERO_LOWER", "PALDEA_AREA_ZERO_DEPTHS",
                           "PALDEA_ZERO_LAB", "PALDEA_ACADEMY")
LEVELS = (ZU, ZL, ZD)


def zero_reach():
    """Area Zero walked as one place from the landing: on foot (and over "/" walls on the ride) on each level, down its
    drop spots and up its climb spots to their partners. -> {level: tiles walked}."""
    st = {k: town(k, open_tile(k)) for k in LEVELS}
    land = tiles_of(ZU, next(c for c, v in _tm[ZU]["exits"].items() if v == W3))[0]
    seen = {k: set() for k in LEVELS}
    todo = [(ZU, beside(st[ZU], land))]
    while todo:
        k, at = todo.pop()
        if at in seen[k]:
            continue
        s = st[k] if getattr(g.current_state, "area_key", None) == k else town(k, at)
        st[k] = s
        got = walk_from(s, at)
        seen[k] |= got
        for t, to in (_tm[k].get("edge_to") or {}).items():
            x, y = map(int, t.split(","))
            k2 = _tm[k]["exits"].get(_tm[k]["art"][y][x])
            if k2 in LEVELS and any((x + dx, y + dy) in got for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                s2 = town(k2, tuple(to))
                st[k2] = s2
                nb = beside(s2, tuple(to))
                if nb not in seen[k2]:
                    todo.append((k2, nb))
    return seen


def here(area, room=None):
    """Where you stand, if the map is up; else a tile beside the map's way in (after a ride the state may be a wipe)."""
    settle(60)
    cur = g.current_state
    if getattr(cur, "area_key", None) == area and hasattr(cur, "player"):
        return tuple(cur.player)
    land = tiles_of(area, "^") if area == ZU else tiles_of(area, "v")
    return (land[0][0], land[0][1] + 1) if area != ZU else (land[0][0], land[0][1] + 1)


def near(seen, t):
    return any((t[0] + dx, t[1] + dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))


print("58) the maps: the Zero Gate's rooms on West Three, Area Zero's three levels and their drop and climb spots, the Zero Lab")
check(all(k in _tm for k in LEVELS + (LAB,)) and {"zero_gate", "zero_lift"} <= set(_tm[W3].get("rooms") or {}),
      "the three levels, the lab and the gate's two rooms built")
check(set(_tm[LAB].get("rooms") or {}) == {"deep"}, "the lab's time machine room")
for k, ch in ((ZU, "v"), (ZU, "g"), (ZL, "<"), (ZL, "v"), (ZD, "<"), (ZD, "h")):
    n = len(tiles_of(k, ch))
    check(n > 5 and all(t in (_tm[k].get("edge_to") or {}) for t in ["%d,%d" % p for p in tiles_of(k, ch)]),
          f"{k[7:]}: {n} '{ch}' spots ({_tm[k]['exits'].get(ch)}), each with its partner")
gate = tiles_of(W3, "D")
st = town(W3, beside(town(W3, open_tile(W3)), next(tuple(map(int, d.split(","))) for d, r in _tm[W3]["inside"].items() if r == "zero_gate")))
check(getattr(st, "area_key", None) == W3, "West Three loads by the Zero Gate's door")
seen = zero_reach()
want = [(ZU, "station1"), (ZL, "station2"), (ZL, "station3"), (ZD, "station4")]
for k, r in want:
    d = next(tuple(map(int, t.split(","))) for t, v in _tm[k]["inside"].items() if v == r)
    check(near(seen[k], d), f"{r}'s door {d} on {k[7:]} reached from the landing")
lab_door = tiles_of(ZD, "l")
check(lab_door and near(seen[ZD], lab_door[0]), f"the Zero Lab's door {lab_door} reached from the landing")
check(all(len(seen[k]) > 2000 for k in LEVELS), f"each level walked: {[len(seen[k]) for k in LEVELS]}")
from src.states.overworld.dungeon import recipe_for as _recipe
for k, want_to in ((W3, ZU), (ZU, W3), (ZU, ZL), (ZL, ZD), (ZD, "PALDEA_ZERO_LAB")):   # (as the game walks them: routes, rooms as floors)
    _fl = ((_recipe(g, k).get("art") or {}).get("floors")) or []
    _to = [i for i, f in enumerate(_fl) if want_to in (f.get("exits") or {}).values()]
    _menu = [o.get("target_area") for o in g.loader.area_data["STORY_PROGRESSION"][k].get("route_menu") or [] if o.get("action") == "EXIT"]
    check(_to and want_to in _menu, f"{k[7:]} as the game walks it: a way to {want_to[7:]} on floor {_to}, in its route menu")
lap("the maps")

print("59) the Zero Gate: Arven in the lobby; the lift opens; down to the landing")
check(all(flags.get(f) for f in ("pd_nemona_champ", "path_of_legends_complete", "starfall_street_complete")), "the three paths done")
st = town(W3, (20, 20), room="zero_gate"); settle(40)
lift = tiles_of(W3, "^", room="zero_gate")
check(getattr(st, "room", None) == "zero_gate" and lift and all(t in st.barred for t in lift), f"the lobby loads, its lift shut {lift}")
k = talk_event(W3, "paldea_zero_gate", room="zero_gate", at=(20, 20))
check(flags.get("pd_zero_gate") and "zero gate" in heard().lower(), f"Arven ({k}) {said[:1]}")
st = town(W3, (20, 20), room="zero_gate"); settle(40)
check(not any(t in st.barred for t in lift), "the lift opens")
check(left_to(st, "ROOM:zero_lift")[1] == "zero_lift", f"down in the lift ({getattr(g.current_state, 'room', None)})")
check(left_to(g.current_state, ZU)[0] == ZU, f"out onto the landing ({getattr(g.current_state, 'area_key', None)} {getattr(g.current_state, 'player', None)})")
shot("p45_area_zero_landing")
k = talk_event(ZU, "paldea_zero_landing", at=beside(town(ZU, here(ZU)), here(ZU)))
check(flags.get("pd_zero_landing") and "station" in heard().lower(), f"Nemona and Penny catch up; the Professor's call ({k}) {said[-1:]}")
st = town(ZU, here(ZU))
check(left_to(st, W3)[0] == W3, f"and back up the lift to West Three ({getattr(g.current_state, 'area_key', None)})")
lap("the Zero Gate")


def station(n, area, key, mon, lv, label):
    heal()
    r = "station%d" % n
    d = next(tuple(map(int, t.split(","))) for t, v in _tm[area]["inside"].items() if v == r)
    if key:
        st = town(area, beside(town(area, open_tile(area)), d))
        check(d in st.barred, f"Station {n}'s door shut while {label} prowls")
        k = talk_event(area, key)
        fight([(mon, lv)], label)
    st = town(area, beside(town(area, open_tile(area)), d))
    check(d not in st.barred, f"Station {n}'s door opens")
    k = talk_event(area, "paldea_zero_lock%d" % n, room=r, at=(14, 18))
    words = " ".join(said).lower()
    check(flags.get("pd_zero_lock%d" % n) and "lock" in words, f"Station {n}'s lock ({k}) {said[:1]}")
    st = town(area, (14, 18), room=r)
    check(any(isinstance(o, dict) and o.get("action") == "HEAL" for o in st.people.values()), f"Station {n}'s bed")
    return words


print("60) Research Station No. 1 (Upper Field): Glimmora, the first lock")
station(1, ZU, "paldea_zero_glimmora", 970, 62, "Glimmora")
lap("Station 1")
print("61) Research Stations No. 2 and 3 (Lower Field): Scream Tail and the Scarlet Book; Great Tusk")
check("scarlet book" in station(2, ZL, "paldea_zero_screamtail", 985, 62, "Scream Tail"), "Arven finds the Scarlet Book")
station(3, ZL, "paldea_zero_greattusk", 984, 62, "Great Tusk")
lap("Stations 2 and 3")
print("62) Research Station No. 4 (the Depths): the last lock")
station(4, ZD, None, 0, 0, "")
lap("Station 4")

print("63) the Zero Lab's door: the Paradox Pokemon; into the lab")
heal()
st = town(ZD, beside(town(ZD, open_tile(ZD)), lab_door[0]))
check(lab_door[0] in st.barred, "the lab's door sealed")
k = talk_event(ZD, "paldea_zero_lab_door")
fight([(984, 64), (986, 64), (987, 64)], "the Paradox Pokemon")
check(flags.get("pd_zero_lab_open"), f"the lab's door opens ({k}) {said[-2:]}")
st = town(ZD, beside(town(ZD, open_tile(ZD)), lab_door[0]))
check(lab_door[0] not in st.barred, "the lab's door open (its way in, the Depths' route exit, checked in 58)")
lap("the lab's door")

print("64) the Zero Lab: the AI Professor; the time machine room; the battle; the other Koraidon; home")
_lab_in = tiles_of(LAB, "v")[0]
st = town(LAB, (_lab_in[0], _lab_in[1] - 1)); settle(40)
_lab_walk = walk_from(st, tuple(st.player)) if hasattr(st, "player") else set()
check(getattr(st, "area_key", None) == LAB and near(_lab_walk, tiles_of(LAB, "^")[0]),
      f"the Zero Lab loads, in by its door; the hall's lift walked to ({getattr(st, 'area_key', None)} {getattr(st, 'player', None)} {len(_lab_walk)} tiles)")
down = tiles_of(LAB, "^")
check(down and all(t in st.barred for t in down), f"the hall's lift shut till you've talked {down}")
k = talk_event(LAB, "paldea_ai_sada_talk", at=tuple(st.player))
_lab_at = tuple(st.player)
check(flags.get("pd_zero_lab_talk") and "ai" in heard().lower(), f"the AI Professor ({k}) {said[1:2]}")
st = town(LAB, _lab_at)
check(not any(t in st.barred for t in down) and left_to(st, "ROOM:deep")[1] == "deep", "down the lift to the time machine room")
shot("p46_zero_lab")
heal()
k = talk_event(LAB, "paldea_ai_sada", room="deep", at=(50, 30))
fight([(988, 66), (989, 66), (985, 66), (987, 66), (986, 66), (1005, 67)], "the AI Professor")
check(flags.get("pd_ai_sada"), f"the AI Professor beaten {said[-1:]}")
heal()
k = talk_event(LAB, "paldea_zero_koraidon", room="deep", at=(50, 30))
fight([(1007, 66)], "the other Koraidon")
check(flags.get("pd_zero_koraidon") and "second koraidon" in " ".join(said).lower(), f"the other Koraidon beaten {said[:1]}")
st = town(LAB, (50, 30), room="deep")
said.clear(); st._talk(spot_of(st, "Arven")); settle(400)
check(flags.get("pd_zero_home") and getattr(g.current_state, "area_key", None) == AC and getattr(g.current_state, "room", None) == "director",
      f"home: the Director's office ({getattr(g.current_state, 'area_key', None)} {getattr(g.current_state, 'room', None)})")
_mb = story.inventory.get("MASTER_BALL", 0)
k = talk_event(AC, "paldea_way_home_end", room="director", at=(7, 14))
check(flags.get("beat_paldea_champion") and story.inventory.get("MASTER_BALL", 0) == _mb + 1,
      f"the Master Ball; Paldea done ({k}) {said[-2:]}")
shot("p47_way_home")
lap("the Zero Lab")
gs_write_save(18)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
