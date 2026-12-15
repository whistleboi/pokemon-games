# Paldea's walked story, part 17 (12-08): all of batch 9, the three finales. Victory Road: the Pokemon League's hill (from
# South Province Area Two and back), its door to Rika's interview room, the Elite Test hall and the roof; Rika's
# interview, a pick-list quiz (a wrong answer starts it again); the Elite Four in turn, Geeta on the roof, Nemona's
# challenge and her battle in Mesagoza's plaza. Path of Legends: Arven at the lighthouse. Starfall Street (as in Scarlet,
# F12 12-14): Clive at the Academy's doors, Penny in the schoolyard, her memory, Clive is Clavell, the five squad bosses,
# Clavell's battle in his office, TM169 on the school stairs.
# One part, not three (region-checks 12-08: ~67 s together; fewer saves to remake). From part 16's save. Maps: dev/builders/town_maps/paldea.py ("Batch 9"); helpers:
# dev/checks/paldea_b8_lib.py, paldea_b9_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_17
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
_gs_from = gs_load_save(16)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import time as _clock_b9


def lap(name):   # (defined after the save is loaded: making an earlier part's save runs its body, with its own lap)
    if not GS_MAKING:
        print(f"   ({name}: {_clock_b9.time() - _t0_b9[0]:.0f} s)", flush=True)
    _t0_b9[0] = _clock_b9.time()


_t0_b9 = [_clock_b9.time()]

print("52) the League's hill: in from Area Two and back out; its door, the interview room, the Elite Test hall, the roof")
check(LG in _tm and RF in _tm and set(_tm[LG].get("rooms") or {}) == {"lobby", "elite"}, f"the League, its two rooms and the roof built")
edge = tiles_of(LG, next(c for c, v in _tm[LG]["exits"].items() if v == AT2))
st = town(LG, beside(town(LG, edge[0]), edge[len(edge) // 2]))
check(type(st).__name__ in ("CityState", "WalkTownState") and st.area_key == LG, f"the League loads ({type(st).__name__})")
seen = walk_from(st, tuple(st.player))
door = tiles_of(LG, "D")
check(door and any((door[0][0] + dx, door[0][1] + dy) in seen for dx, dy in ((0, 1), (1, 0), (-1, 0))),
      f"the League's door {door} is walked to from Area Two's edge")
check(any(o.get("action") == "HEAL" for o in st.people.values() if isinstance(o, dict)) or "Pokemon Center" in str(st.people),
      "the hill's Pokemon Center counter")
check(left_to(st, AT2)[0] == AT2, f"out to Area Two ({g.current_state.area_key})")
st = g.current_state
check(left_to(st, LG)[0] == LG, f"and back to the League ({g.current_state.area_key})")
lap("the hill")
st = town(LG, (7, 9), room="lobby"); settle(40)
check(getattr(st, "room", None) == "lobby", f"the interview room loads ({getattr(st, 'room', None)})")
up = tiles_of(LG, "^", room="lobby")
check(up and all(t in st.barred for t in up), f"the way to the Elite Test is shut before the interview {up}")
st = town(LG, (24, 94), room="elite"); settle(40)
check(getattr(st, "room", None) == "elite", "the Elite Test hall loads")
stairs = tiles_of(LG, "^", room="elite")
check(stairs and all(t in st.barred for t in stairs), f"the roof stairs are shut before the Elite Test {stairs[:2]}")
south = tiles_of(LG, "v", room="elite")
check(south and walk_from(st, (24, 94)) & {(x, y - 1) for x, y in south}, "the hall's south end is its way back")
st = town(RF, open_tile(RF)); settle(40)
check(getattr(st, "area_key", None) == RF and len(walk_from(st, tuple(st.player))) > 400,
      f"the roof loads, its court walked ({len(walk_from(st, tuple(st.player)))} tiles)")
check(left_to(st, LG) == (LG, "elite") and tuple(g.current_state.player) in walk_from(g.current_state, (24, 60)),
      f"the roof's stairs down: back in the hall by its stairs ({getattr(g.current_state, 'room', None)} {g.current_state.player})")
lap("the rooms and the roof")

print("53) Rika's interview: a pick-list quiz; a wrong answer starts again")
check(flags.get("pd_grusha") and not flags.get("pd_interview"), "eight Badges, no interview yet")
k = talk_event(LG, "paldea_rika_interview", room="lobby", at=(7, 9))
check(k is not None and "interview" in heard().lower(), f"Rika greets you ({k}) {said[:2]}")
check(picks(0, 1, 0, 2, 0) and not flags.get("pd_interview") and "start again" in heard().lower(), f"one wrong: try again {said[-1:]}")
t = g.current_state
said.clear(); t._talk(k); settle(100)
check(picks(0, 1, 0, 2, 2) and flags.get("pd_interview") and "passed" in heard().lower(), f"all right: passed {said[-2:]}")
st = town(LG, (7, 9), room="lobby"); settle(40)
check(up and not any(t in st.barred for t in up), "the way to the Elite Test opens")
check(left_to(st, "ROOM:elite")[1] == "elite", f"through to the Elite Test hall ({getattr(g.current_state, 'room', None)})")
shot("p42_league_interview")
lap("the interview")

def e4(key, want, flag, label):
    k = talk_event(LG, key, room="elite", at=(24, 60))
    fight(want, label)
    check(flags.get(flag), f"{label} beaten ({k}) {said[-1:]}")
    heal()


print("54) the Elite Test: Rika, Poppy, Larry, Hassel in turn; then the roof opens")
heal()
st = town(LG, (24, 60), room="elite"); settle(40)
check(by_event(st, "paldea_poppy") is None or not st._shown(next(c for c in _opts(st.people[by_event(st, "paldea_poppy")]) if c.get("_from_event") == "paldea_poppy")),
      "Poppy waits her turn")
e4("paldea_rika", [(340, 57), (323, 57), (232, 57), (51, 57), (980, 58)], "pd_rika", "Rika")
e4("paldea_poppy", [(879, 58), (462, 58), (437, 58), (823, 58), (959, 59)], "pd_poppy", "Poppy")
e4("paldea_larry_e4", [(357, 59), (7041, 59), (334, 59), (398, 59), (973, 60)], "pd_larry_e4", "Larry")
e4("paldea_hassel", [(715, 60), (612, 60), (691, 60), (841, 60), (998, 61)], "pd_hassel", "Hassel")
st = town(LG, (24, 60), room="elite"); settle(40)
stairs = tiles_of(LG, "^", room="elite")
check(not any(t in st.barred for t in stairs) and stairs[0] in walk_from(st, (24, 60)) | set(stairs)
      and any((x, y + 1) in walk_from(st, (24, 60)) for x, y in stairs), "the roof stairs open, walked to from the court")
check(left_to(st, RF)[0] == RF, f"up to the roof ({getattr(g.current_state, 'area_key', None)})")
lap("the Elite Test")

print("55) Geeta on the roof: the Champion; down to the front; Nemona's challenge and her battle in Mesagoza's plaza")
k = talk_event(RF, "paldea_geeta_champ", at=tuple(g.current_state.player))
check(k is not None and "geeta" in heard().lower(), f"Geeta on her court ({k}) {said[:1]}")
cur = fight([(956, 61), (673, 61), (976, 61), (713, 61), (983, 61), (970, 62)], "Top Champion Geeta")
check(flags.get("pd_geeta_champ"), f"Geeta beaten {said[-1:]}")
heal()
k = talk_event(RF, "paldea_champion")
settle(120)
if type(g.current_state).__name__ == "HallOfFameState":   # (shown on the clock: skipped to its end)
    g.current_state.skip += 10 ** 6
settle(400)
check(flags.get("pd_champion") and not flags.get("beat_paldea_champion") and getattr(g.current_state, "area_key", None) == LG, f"Champion: Geeta takes you down to the front ({getattr(g.current_state, 'area_key', None)}) {said[:1]}")
_hof = [r for r in flags.get("hall_of_fame_records") or [] if r.get("region") == "PALDEA"]
check(len(_hof) == 1 and _hof[0]["team"], f"your team in the Hall of Fame, on Geeta's register ({len(_hof)}: {[p['species'] for p in _hof[0]['team']] if _hof else None})")
st = g.current_state
check(talk(st, "Nemona") or talk(town(LG, beside(st, spot_of(st, "Nemona"))), "Nemona"), "Nemona's at the front")
check(flags.get("pd_nemona_ask") and "plaza" in heard().lower(), f"she asks for a battle in Mesagoza's plaza {said[-1:]}")
k = talk_event(MZ, "paldea_nemona_8")
cur = until(BATTLES, 900)
_t = team_of(cur)   # (F3: Serebii's team for a Quaxly player)
check(type(cur).__name__ in BATTLES and len(_t) == 6 and _t[:5] == [(745, 65), (706, 65), (982, 65), (968, 65), (923, 65)] and _t[5][1] == 66,
      f"Champion Nemona in the plaza ({k}): {_t}")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_nemona_champ"), f"Nemona beaten {said[-2:]}")
for _ in range(12):   # (F12 12-14, as in Scarlet: then back to your dorm room)
    settle(150)
    if flags.get("pd_nemona_dorm") and not _busy(g.current_state):
        break
for _ in range(8):   # (then Nemona at your door: the dorm's own scene)
    settle(150)
    if flags.get("pd_nemona_dorm_talk") and not _busy(g.current_state):
        break
check(flags.get("pd_nemona_dorm") and (getattr(g, "walk_town_room", None) or (None, None))[1] == "dorm"
      and flags.get("pd_nemona_dorm_talk") and "rivals for real" in heard().lower() and "flop onto the bed" in heard().lower(),
      f"after Nemona's battle: back to your dorm room {getattr(g, 'walk_town_room', None)} {said[-1:]}")
shot("p43_champion")
lap("the Champion")

AC = "PALDEA_ACADEMY"
PP = "PALDEA_ROUTE_1"
print("56) Path of Legends: Arven's battle at the lighthouse")
heal()
check(flags.get("pd_dondozo") and not flags.get("path_of_legends_complete"), "all five Herba Mystica; the path not yet ended")
k = talk_event(PP, "paldea_arven_lab", room="lighthouse", at=(7, 6))
fight([(820, 58), (949, 61), (934, 62), (952, 60), (91, 59), (943, 63)], "Arven at the lighthouse")
check(flags.get("path_of_legends_complete"), f"Path of Legends complete ({k}) {said[-2:]}")
heal()
lap("Arven")

print("57) Starfall Street: Clive (Clavell) at the doors, Penny in the schoolyard, the office, Penny's TM169")
check(all(flags.get(f) for f in ("pd_giacomo", "pd_mela", "pd_atticus", "pd_ortega", "pd_eri")), "all five Team Star squads beaten")


def walk_in(area, frm, to, n=400):
    """Open the map at frm, then stand on to (a zone scene starts on the tile you stand on): settle."""
    st = town(area, frm)
    settle(30)
    st = g.current_state
    st.player = tuple(to)
    settle(n)
    return g.current_state


walk_in(AC, (47, 72), (47, 65))   # (12-14: walking up to the doors, you're stopped two tiles under Clive and he speaks)
st = g.current_state
check(flags.get("pd_clive_met") and flags.get("pd_clive") and "after dark" in heard().lower()
      and type(st).__name__ not in BATTLES and tuple(st.player) == (47, 62),
      f"Clive at the doors: you stop under him, Cassiopeia waits in the schoolyard, no battle {getattr(st, 'player', None)} {said[-2:]}")
st = town(AC, beside(town(AC, (47, 62)), spot_of(g.current_state, "Clive") or (47, 60)))
check(talk(st, "Clive") and "schoolyard" in heard().lower(), f"Clive again: the schoolyard {said[-1:]}")
from src.world import night_tint as _nt   # (12-14: night falls with Clive's "after dark", in the schoolyard as in Scarlet)
_yd = town(AC, (59, 60), room="schoolyard"); settle(5)
check(flags.get("pd_star_night") and _nt.of_state(_yd) and not _nt.tint_for(g, AC, _tm[AC], "cafeteria"),
      f"night in the schoolyard (not the Cafeteria): {_nt.of_state(_yd)}")
heal()
said.clear()   # (fight() plays on through the schoolyard scene after Penny: her memory, the gather)
k = talk_event(AC, "paldea_penny", room="schoolyard", at=(59, 58))
fight([(197, 62), (136, 62), (134, 62), (135, 62), (470, 62), (700, 63)], "Penny, Cassiopeia")
check(flags.get("pd_penny"), f"Penny beaten ({k}) {said[-1:]}")
for _ in range(12):
    settle(200)
    if flags.get("pd_star_gather") and not _busy(g.current_state):
        break
_h = heard().lower()
check(flags.get("pd_star_memory") and "galar" in _h, f"her memory: the last call before Galar {said[:3]}")
check(flags.get("pd_star_gather") and "director clavell" in _h and "hello, penny" in _h and "star training" in _h,
      f"Clive is Clavell; the five bosses; the Star Training Centers {said[-4:]}")
check(flags.get("pd_star_dorm") and (getattr(g, "walk_town_room", None) or (None, None))[1] == "dorm" and "director's office" in _h,
      f"then back to your dorm room, and the Director's call {getattr(g, 'walk_town_room', None)} {said[-1:]}")
check(not flags.get("pd_star_night") and not _nt.tint_for(g, AC, _tm[AC], "schoolyard"), "morning again after the gathering")
k = talk_event(AC, "paldea_star_office", room="director", at=(7, 14))
settle(100)
cur = until(BATTLES, 900)
_t = team_of(cur)
check(type(cur).__name__ in BATTLES and _t == [(765, 60), (460, 60), (855, 60), (130, 60), (229, 60), (908, 61)],
      f"Director Clavell in his office ({k}): {_t} {type(cur).__name__} {said[-3:]}")
if type(cur).__name__ in BATTLES:
    win(cur)
    for _ in range(12):
        settle(200)
        if flags.get("pd_star_office") and not _busy(g.current_state):
            break
no_evolve()
_won = " ".join(__import__("src.world.story_events", fromlist=["EVENTS"]).EVENTS["paldea_star_office"]["battle"]["dialogue"]["player_won"]).lower()
# (the won lines play in the battle's outro, which win() skips: read them from the event)
check(flags.get("pd_star_office") and "starfall" in _won and "hacked" in _won,
      f"the Director's office: Penny owns up ({k}) {said[-2:]}")
_tm169 = story.inventory.get("TM169", 0)
said.clear()
walk_in(AC, (47, 70), (47, 72), n=200)   # (12-14, as in Scarlet: out of the Academy, Penny calls)
check(flags.get("pd_penny_call") and "school stairs" in heard().lower() and not flags.get("starfall_street_complete"),
      f"out of the Academy: Penny calls - meet at the school stairs {said[-2:]}")
walk_in(AC, (47, 112), (47, 106), n=600)   # (down at the stairs: she tells how "Hasta la vistar" began, runs up them)
check(flags.get("starfall_street_complete") and story.inventory.get("TM169", 0) == _tm169 + 1
      and "hasta la vista" in heard().lower() and "star" in heard().lower(),
      f"Penny at the school stairs: Hasta la vistar, TM169; Starfall Street complete {said[-3:]}")
shot("p44_starfall")
lap("Starfall Street")
gs_write_save(17)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
