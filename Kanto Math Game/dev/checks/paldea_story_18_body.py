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
VIOLET = flags.get("paldea_version") == "VIOLET"   # (the save's side: each check expects that side's own Paradox Pokemon)
SIDE = {False: {"st2": ("paldea_zero_screamtail", 985, "Scream Tail"), "st3": ("paldea_zero_greattusk", 984, "Great Tusk"),
                "book": "scarlet book", "door": ("paldea_zero_lab_door", [984, 986, 987]),
                "ai": ("paldea_ai_sada", [988, 985, 986, 987, 989, 1005]), "legend": ("paldea_zero_koraidon", 1007)},
        True: {"st2": ("paldea_zero_ironbundle", 991, "Iron Bundle"), "st3": ("paldea_zero_irontreads", 990, "Iron Treads"),
               "book": "violet book", "door": ("paldea_zero_lab_door_v", [990, 992, 993]),
               "ai": ("paldea_ai_turo", [994, 991, 992, 993, 995, 1006]), "legend": ("paldea_zero_miraidon", 1008)}}
MINE, OTHER = SIDE[VIOLET], SIDE[not VIOLET]
W3, ZU, ZL, ZD, LAB, AC = ("PALDEA_WEST_THREE", "PALDEA_AREA_ZERO_UPPER", "PALDEA_AREA_ZERO_LOWER", "PALDEA_AREA_ZERO_DEPTHS",
                           "PALDEA_ZERO_LAB", "PALDEA_ACADEMY")
LEVELS = (ZU, ZL, ZD)


def zero_reach():
    """Area Zero walked as one place from the landing: on foot (and over "/" walls on the ride) on each level, down its
    drop spots and up its climb spots to their partners. Each level's map loaded once (12-09, Checks: ~90 s a part).
    -> {level: tiles walked}."""
    st = {}
    for k in LEVELS:
        town(k, open_tile(k)); settle(10)
        st[k] = g.current_state
    land = tiles_of(ZU, next(c for c, v in _tm[ZU]["exits"].items() if v == W3))[0]
    seen = {k: set() for k in LEVELS}
    todo = [(ZU, beside(st[ZU], land))]
    while todo:
        k, at = todo.pop()
        if at in seen[k]:
            continue
        got = walk_from(st[k], at)
        seen[k] |= got
        for t, to in (_tm[k].get("edge_to") or {}).items():
            x, y = map(int, t.split(","))
            k2 = _tm[k]["exits"].get(_tm[k]["art"][y][x])
            if k2 in LEVELS and near(got, (x, y)):
                nb = beside(st[k2], tuple(to))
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
# (12-17: the Lower Field is all of Scarlet's - Station No. 3 on the ground it stands on, its door at the building's own)
_low = _tm[ZL]
check(sum(r.count(".") for r in _low["art"]) > 50000 and abs(len(_low["art"][0]) - 435) < 3, "the Lower Field's whole ground is there")
check(sum(_low["art"][y][x] in ".N" for y in range(219, 229) for x in range(297, 317)) > 190, "open grass before Station No. 3's door")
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
from src.world import levels as _lv
flags["pd_zero_gate"] = False   # (12-09: between Geeta and the Zero Gate, Nemona's Lv 66 ace is in the cap)
check(_lv.story_ace(story) == 66 and _lv.story_level_cap(story) == 68, f"after Geeta the cap fits Nemona's champion battle (ace 66): cap {_lv.story_level_cap(story)}")
flags["pd_zero_gate"] = True
check(not _lv.is_postgame(story) and _lv.story_ace(story) == 67 and _lv.story_level_cap(story) == 69,
      f"Area Zero lifts the story cap past Geeta's: the AI Professor's ace 67, cap {_lv.story_level_cap(story)}")
st = town(W3, (20, 20), room="zero_gate"); settle(40)
check(not any(t in st.barred for t in lift), "the lift opens")
check(left_to(st, "ROOM:zero_lift")[1] == "zero_lift", f"down in the lift ({getattr(g.current_state, 'room', None)})")
said.clear()
check(left_to(g.current_state, ZU)[0] == ZU, f"out onto the landing ({getattr(g.current_state, 'area_key', None)} {getattr(g.current_state, 'player', None)})")
for _ in range(60):   # (G12 12-14: played as you step off the lift - Arven, then Nemona and Penny come down after you)
    if flags.get("pd_zero_landing"):
        break
    settle(30)
shot("p45_area_zero_landing")
check(flags.get("pd_zero_landing") and "station" in heard().lower() and "wait up" in heard().lower(),
      f"Nemona and Penny catch up; the Professor's call {said[-1:]}")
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
check(MINE["book"] in station(2, ZL, MINE["st2"][0], MINE["st2"][1], 62, MINE["st2"][2]), f"Arven finds the {MINE['book'].title()}")
_bk = MINE["book"].upper().replace(" ", "_")
check(story.inventory.get(_bk, 0) == 1, f"the {MINE['book'].title()} in your Bag (F12) {_bk}: {story.inventory.get(_bk)}")
station(3, ZL, MINE["st3"][0], MINE["st3"][1], 62, MINE["st3"][2])
lap("Stations 2 and 3")
print("62) Research Station No. 4 (the Depths): the last lock")
said.clear()   # (F12 12-14: up to Station No. 4's door, through the caves - it's wrecked)
_d4 = next(tuple(map(int, t.split(","))) for t, v in _tm[ZD]["inside"].items() if v == "station4")
st = town(ZD, beside(town(ZD, open_tile(ZD)), _d4))
for _ in range(6):
    settle(150)
    if flags.get("pd_zero_st4_seen") and not _busy(g.current_state):
        break
check(flags.get("pd_zero_st4_seen") and "tore through" in heard().lower(), f"Station No. 4 wrecked: your friends see it {said[:2]}")
station(4, ZD, None, 0, 0, "")
said.clear()   # (F12 12-14, as in Scarlet: each station's journals on the desk, and its warp panel - to any station unlocked)
st = town(ZD, (16, 6), room="station4"); settle(20)
_jk = next((k for k, o in st.people.items() if k == (16, 5)), None)
if _jk:
    st._talk(_jk); settle(100)
check(_jk and "aggressive" in heard().lower(), f"Station No. 4's journal: the second {MINE['book'].split()[0]} Paradox {said[-1:]}")
st = town(ZD, (14, 10), room="station4"); settle(20)
_pk = (14, 9) if (14, 9) in st.people else None
if _pk:
    st._talk(_pk); settle(100)
check(_pk and picks("@Research Station No. 1"), "the warp panel: to Research Station No. 1")
settle(300)
_cur = g.current_state
_fl = ((getattr(_cur, "recipe", None) or {}).get("art") or {}).get("room_floors") or {}   # (a route's rooms are floors of it)
_at = (getattr(_cur, "area_key", None), getattr(getattr(_cur, "run", None), "index", None), getattr(getattr(_cur, "run", None), "player", None))
check(_at[0] == ZU and _fl.get("station1") is not None and _at[1] == _fl["station1"] and tuple(_at[2]) == (14, 13),
      f"warped to Station No. 1, by its pad ({_at}, {_fl})")
flags["pd_zero_gate"] = True   # (batch 6: the Zero Gate's own panel, back down to any station unlocked)
st = town("PALDEA_WEST_THREE", (20, 15), room="zero_gate"); settle(20)
_gk = (20, 14) if (20, 14) in getattr(st, "people", {}) else None
if _gk:
    st._talk(_gk); settle(100)
check(_gk and picks("@Research Station No. 4"), "the Zero Gate's warp panel: to Research Station No. 4")
settle(300)
_cur = g.current_state
_fl = ((getattr(_cur, "recipe", None) or {}).get("art") or {}).get("room_floors") or {}
_at = (getattr(_cur, "area_key", None), getattr(getattr(_cur, "run", None), "index", None), getattr(getattr(_cur, "run", None), "player", None))
check(_at[0] == ZD and _at[1] == _fl.get("station4") and tuple(_at[2]) == (14, 13), f"warped from the Zero Gate to Station No. 4 ({_at})")
from src.pokemon import wild_items as _wi   # (batch 6: Booster Energy, Bulbapedia's - a wild Paradox Pokemon holds one 5% of the time)
_bt = _wi.table(g, type("M", (), {"id": 984})())
check(_bt.get("uncommon") == "BOOSTER_ENERGY" and not _bt.get("common"), f"a wild Great Tusk may hold Booster Energy (5%): {_bt}")
_lb = [o for p in _tm["PALDEA_ZERO_LAB"]["people"] for o in (p if isinstance(p, list) else [p]) if isinstance(o, dict)
       and "BOOSTER_ENERGY" in __import__("json").dumps(o)]
check(len(_lb) == 1, f"a Booster Energy ball in the Zero Lab's hall ({len(_lb)})")
lap("Station 4")

print("63) the Zero Lab's door: the Paradox Pokemon; into the lab")
heal()
st = town(ZD, beside(town(ZD, open_tile(ZD)), lab_door[0]))
check(lab_door[0] in st.barred, "the lab's door sealed")
k = talk_event(ZD, MINE["door"][0])
win(until(BATTLES, 900)); no_evolve()   # (begun by talking; now as the game walks it, a route map: back where you stood after each)
for _f in ("pd_zero_door_1", "pd_zero_door_2"):
    flags.pop(_f, None)
heal()
from src.states.overworld.route import PlayState as _PS18
from src.states.overworld.common import _run_story_event
story.current_area_key, story.last_area_key = ZD, ZL
g.change_state(_PS18(g)); settle(5); st = g.current_state
st.run.player = min(((x, y) for x in range(142, 151) for y in range(170, 179) if _tm[ZD]["art"][y][x] == "."), key=lambda p: abs(p[0] - 146) + abs(p[1] - 174))
_run_story_event(st, MINE["door"][0], lambda c: True, lambda l: None)
for _n, _p in enumerate(MINE["door"][1]):   # (F8 12-12: three tag battles, one straight after the other)
    _cur = fight([(_p, 64)], "the Paradox Pokemon, with " + ("Nemona", "Penny", "Arven")[_n])
    check(getattr(_cur, "partner_name", None) == ("Nemona", "Penny", "Arven")[_n] or
          getattr(getattr(_cur, "next_state", None), "partner_name", None) == ("Nemona", "Penny", "Arven")[_n], "beside you")
settle(200)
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
# (12-17: the AI Professor, then the other legend, on the open floor in front of the machine - they had stood inside its tower)
st = town(LAB, (50, 33), room="deep")
_ai_at = by_event(st, MINE["ai"][0])
check(_ai_at is not None and _ai_at[1] < 36 and near(walk_from(st, tuple(st.player)), _ai_at), f"the AI Professor stands out in the open ({_ai_at})")
check(not any(o.get("_partner_of") for o in st.people.values() if isinstance(o, dict)), "and alone")
shot("p46_zero_lab")
heal()
k = talk_event(LAB, MINE["ai"][0], room="deep", at=(50, 30))
fight([(p, 66) for p in MINE["ai"][1][:5]] + [(MINE["ai"][1][5], 67)], "the AI Professor")
check(flags.get("pd_ai_sada"), f"the AI Professor beaten {said[-1:]}")
check(not story.inventory.get(_bk), f"the {MINE['book'].title()} went into the machine (F12): {story.inventory.get(_bk)}")
heal()
k = talk_event(LAB, MINE["legend"][0], room="deep", at=(50, 30))
fight([(MINE["legend"][1], 72)], "the other legend")
check(flags.get("pd_zero_koraidon") and ("second miraidon" if VIOLET else "second koraidon") in " ".join(said).lower(),
      f"the other legend beaten {said[:1]}")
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
print("65) the other side (12-09, the encyclopedia): its own Paradox Pokemon, book, AI Professor and legend - each shown on its map")
_keep = {f: flags.get(f) for f in ("paldea_version", "beat_paldea_champion", "pd_zero_st2_mon", "pd_zero_lock2", "pd_zero_st3_mon",
                                    "pd_zero_lab_open", "pd_zero_lab_talk", "pd_ai_sada", "pd_zero_koraidon", "pd_zero_door_1", "pd_zero_door_2")}
flags["paldea_version"] = "SCARLET" if VIOLET else "VIOLET"
for _f in list(_keep)[1:]:
    flags[_f] = False


def _shows(area, key, room=None, at=None):
    st = town(area, at or open_tile(area), room=room); settle(20)
    if not hasattr(st, "people"):
        return False
    k = by_event(st, key)
    return k is not None and st._shown(next(c for c in _opts(st.people[k]) if c.get("_from_event") == key))


check(_shows(ZL, OTHER["st2"][0]) and not _shows(ZL, MINE["st2"][0]), f"Station 2: {OTHER['st2'][2]}")
flags["pd_zero_st2_mon"] = True
_l2 = "paldea_zero_lock2" if VIOLET else "paldea_zero_lock2_v"
check(_shows(ZL, _l2, room="station2", at=(23, 18)), f"Station 2's lock: the {OTHER['book'].title()}")
flags["pd_zero_lock2"] = True
check(_shows(ZL, OTHER["st3"][0]), f"Station 3: {OTHER['st3'][2]}")
check(_shows(ZD, OTHER["door"][0]) and not _shows(ZD, MINE["door"][0]), "the lab's door: that side's Paradox Pokemon")
flags.update(pd_zero_st3_mon=True, pd_zero_lab_open=True, pd_zero_lab_talk=True)
check(_shows(LAB, OTHER["ai"][0], room="deep", at=(50, 30)) and not _shows(LAB, MINE["ai"][0], room="deep", at=(50, 30)),
      f"{OTHER['ai'][0]}, not {MINE['ai'][0]}")
flags["pd_ai_sada"] = True
check(_shows(LAB, OTHER["legend"][0], room="deep", at=(50, 30)), f"the other side's legend ({OTHER['legend'][0]})")
_EV = __import__("src.world.story_events", fromlist=["EVENTS"]).EVENTS
from src.world import paldea_bosses as _PB
check(all(_EV[SIDE[v]["ai"][0]]["battle"]["team"] == SIDE[v]["ai"][1] and _EV[SIDE[v]["legend"][0]].get("guardian") and _PB.GUARDIAN_LEVEL == 72
          for v in (False, True)), "both AI Professors' teams and the legends' Lv72 (Bulbapedia's Zero Lab)")
flags.update(_keep)
lap("the other side")
gs_write_save(18)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
