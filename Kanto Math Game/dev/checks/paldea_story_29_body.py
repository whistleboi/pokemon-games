# Paldea's walked story, part 29 (12-10): D3 part C, The Indigo Disk's arrival, from part 27's save - a side part like 28,
# it writes no save. Director Cyrano in the Academy's Entrance Hall -> the flight (src/states/blueberry_flight.py, clicked
# through) -> Lacey's welcome double in Blueberry's Entrance Hall -> the Terarium -> Lacey's class (an Alolan form shown)
# -> Carmine's double at the Central Plaza -> Drayton and the League Club Room (BP, the Catching Charm) -> Carmine in your
# dorm room -> the Cafeteria's vote -> the front desk; the exchange desks both ways.
# Maps: dev/builders/town_maps/paldea.py ("D3 part C"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_29
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
_SP = g.loader.area_data["STORY_PROGRESSION"]
PLAZA, AC = "TERARIUM_CENTRAL_PLAZA", "PALDEA_ACADEMY"
_BBT = json.load(open("dev/builders/town_maps/blueberry_teams.json", encoding="utf-8"))["trainers"]


def want(tid):
    return list(zip(_BBT[tid]["team"], _BBT[tid]["levels"]))


def fly_through(n=3000):
    """Click through the flight scene; where you end up."""
    import pygame
    seen = False
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "FlightState":
            seen = True
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 400))])
            st.update(); st.draw(); pygame.time.wait(4)
        elif seen:
            break
        else:
            settle(1)
    settle(200)
    cur = g.current_state
    return seen, getattr(cur, "area_key", None), getattr(cur, "room", None)


def fight2(tid, label):
    cur = until(BATTLES, 900)
    b = getattr(cur, "next_state", None) or cur
    check(type(cur).__name__ in BATTLES and team_of(cur) == want(tid), f"{label}: {want(tid)} ({type(cur).__name__} {team_of(cur)})")
    _tb = getattr(b, "trainer_data", None) or getattr(b, "t_info", None) or {}
    check(type(b).__name__ == "DoubleBattleState" or type(getattr(b, "next_state", None)).__name__ == "DoubleBattleState"
          or any(((c.get("event") or {}).get("battle") or {}).get("name") == _BBT[tid]["name"] and c["event"]["battle"].get("double")
                 for o in g.current_state.people.values() for c in _opts(o) if isinstance(c, dict)) if hasattr(g.current_state, "people") else type(b).__name__ == "DoubleBattleState",
          f"{label}: a double battle ({type(cur).__name__} / {type(b).__name__})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve(); settle(200)


for _f in [f for f in list(flags) if f.startswith("pd_bb_")]:
    flags[_f] = False
flags["pd_kt_done"] = flags["beat_paldea_champion"] = True

print("99) the menu-era Blueberry battles gone; Director Cyrano in the Academy, and the flight")
check(not any(_SP[k].get("on_enter_event") for k in (PLAZA, "BLUEBERRY_ACADEMY") if k in _SP),
      "the plaza's and the academy's menu-era battles (Carmine, Lacey) are gone: the walked story has them")
st = town(AC, (47, 50), room="entrance"); settle(40)
check(talk(st, "Director Cyrano"), f"Director Cyrano waits in the Entrance Hall {said[-1:]}")
_seen, _area, _room = fly_through()
check(_seen, "the flight plays: a scene of its own, clicked through")
check(flags.get("pd_bb_flown") and story.current_area_key == PLAZA,
      f"set down in Blueberry's Entrance Hall: Cyrano and Lacey meet you ({story.current_area_key}, {_area}, {_room})")

print("100) Lacey's welcome double; the Terarium; Lacey's class")
fight2("fairy4_02_01", "Lacey's welcome battle")
check(flags.get("pd_bb_lacey1"), f"Lacey beaten {said[-2:]}")
st = town(PLAZA, (47, 205), room="entrance"); settle(20)
_bd = next(tuple(map(int, t.split(","))) for t, v in _tm[PLAZA]["inside"].items() if v == "entrance")
st = town(PLAZA, (_bd[0], _bd[1] + 1)); settle(200)   # (G12 12-14: out of the Academy's door - Cyrano's tour, played)
for _ in range(60):
    if flags.get("pd_bb_terarium"):
        break
    settle(30)
check(flags.get("pd_bb_terarium") and "Cyrano" in heard(), f"down the escalators: the Terarium, Cyrano's tour {said[-1:]}")
st = town("COASTAL_BIOME", (101, 196)); settle(30)
check(talk(st, "Instructor") and not flags.get("pd_bb_class1") and "Alolan" in heard(), f"no Alolan form yet: the assignment {said[-1:]}")
from src.world import blueberry_story as _bs
_al = sorted(_bs.alolan_ids())
check(len(_al) >= 18, f"the Alolan forms known ({len(_al)})")
from src.pokemon.data import Pokemon
_mon = Pokemon(g.loader.fetch_specific(_al[0]), g.assets, size_mult=3.125)
_mon.level = 50
_keep = list(story.player_team)
story.player_team[-1 if len(story.player_team) >= 6 else len(story.player_team):] = [_mon]
check(talk(st, "Instructor") and flags.get("pd_bb_class1"), f"an Alolan form shown: class dismissed {said[-2:]}")
story.player_team[:] = _keep

print("101) Carmine's double at the Central Plaza, then Drayton and the League Club Room")
st = town(PLAZA, (83, 76)); settle(30)
check(talk(st, "Carmine"), f"Carmine at the plaza's battle court {said[-1:]}")
fight2("sister_02_01", "Carmine")
check(flags.get("pd_bb_carmine1"), "Carmine beaten")
_bp0 = __import__("src.world.battle_points", fromlist=["bp"]).bp(story)
st = town(PLAZA, (83, 76)); settle(30)
check(talk(st, "Drayton"), f"Drayton: you're in the League Club {said[-1:]}")
settle(400)
cur = g.current_state
check(flags.get("pd_bb_club"), f"the League Club Room: Drayton's welcome ({getattr(cur, 'area_key', None)}, {getattr(cur, 'room', None)}) {said[-2:]}")
_bp1 = __import__("src.world.battle_points", fromlist=["bp"]).bp(story)
check(_bp1 - _bp0 == 50, f"his coupon: 50 BP after the Baseball Club's share ({_bp0} -> {_bp1})")
_bag = g.data.data.get("bag") or {}
check(any("CATCHING_CHARM" in str(k) for k in (_bag if isinstance(_bag, dict) else {})) or "CATCHING_CHARM" in json.dumps(g.data.data.get("key_items") or g.data.data.get("items") or {}) or "Catching Charm" in heard(),
      f"and the Catching Charm {said[-1:]}")
settle(300)
cur = g.current_state
if not flags.get("pd_bb_dorm"):
    st = town(PLAZA, tuple(_tm[PLAZA]["rooms"]["dorm_1"]["landings"][0]), room="dorm_1"); settle(300)
check(flags.get("pd_bb_dorm"), f"your dorm room: Carmine on Kieran {said[-2:]}")

print("102) the Cafeteria's vote, the front desk, the exchange desks both ways")
st = town(PLAZA, (6, 10), room="cafe"); settle(30)
_t29 = talk(st, "Drayton")
for _ in range(60):   # (G12 12-14: the vote is played now - the Elite Four round the table, Kieran walks in)
    if flags.get("pd_bb_cafe"):
        break
    settle(30)
check(_t29 and flags.get("pd_bb_cafe"), f"the Elite Four and the Champion, Kieran {said[-3:]}")
check("Kieran" in heard(), "Kieran is the Champion")
settle(200)
st = town(PLAZA, (47, 31), room="entrance"); settle(30)
check(talk(st, "Front Desk") and flags.get("pd_bb_registered"), f"signed up for the BB League {said[-2:]}")
check(talk(st, "Exchange Desk"), "Blueberry's exchange desk")
_seen, _area, _room = fly_through()
check(_seen and _area == AC and _room == "entrance", f"the flight home to Paldea's Academy ({_area}, {_room})")
st = town(AC, (47, 50), room="entrance"); settle(30)
check(not talk(st, "Director Cyrano"), "Cyrano has gone home")
check(talk(st, "Exchange Desk"), "Paldea's exchange desk")
_seen, _area, _room = fly_through()
check(_seen and _area == PLAZA and _room == "entrance", f"and back to Blueberry ({_area}, {_room})")
_lc = [c for o in _tm[PLAZA]["people"] for c in _opts(o) if isinstance(c, dict)
       and ((c.get("event") or {}).get("battle") or {}).get("class") == "LEAGUE CLUB"]
check(_lc and all(c["event"]["battle"].get("double") for c in _lc if len(c["event"]["battle"]["team"]) > 1),
      f"the League Club members battle in doubles ({len(_lc)} on the plaza)")
story.player_team[:] = _keep
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
