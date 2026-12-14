# Sinnoh's canon gaps, part C (12-14): G9, Platinum's Battle Frontier - each facility's own rules (ROADMAP_SINNOH.md "Canon
# gaps"). Its own suite because it walks into the Frontier (a map load); sinnoh_gaps_b stays map-free.
#   bash dev/checks/run.sh sinnoh_gaps_c
from src.states.overworld import PlayState as _PS
from src.states.battle import TrainerIntroState as _TIS
from src.states.systems.pick_list import PickListState as _PLS
from src.world import frontier as _fr

fails = 0
g.dungeon_routes = True
g.walk_towns = True


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def tap(st, n=600):
    for _ in range(n):
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible:
            st.dialogue_box.advance()
        else:
            return
        st.update()


def frames(n):
    for i in range(n):
        g.current_state.update()
        if i == n - 1:
            g.current_state.draw()


def attendant(fac):
    """Into Sinnoh's Frontier from the Fight Area, to the floor with this facility's attendant."""
    story.current_area_key, story.last_area_key = "SINNOH_BATTLE_FRONTIER", "FIGHT_AREA"
    g.walk_town_pos = g.walk_town_room = None
    t = _PS(g); g.change_state(t)
    for i in range(t.run.n_floors):
        if t.run.index != i:
            t._warp(i, 1, 1)
        t.update()
        figs = [m for m in t.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("facility") == fac]
        if figs:
            return t, figs[0].payload
    return t, None


def run_counter(t, payload, pick=None):
    """Talk to the attendant and answer every list (the first row, or pick(state)); stops at the battle's intro."""
    t._get_route_callback(payload)()
    seen = []
    for _ in range(30):
        tap(g.current_state); frames(1)
        cur = g.current_state
        if isinstance(cur, _PLS):
            seen.append((cur.title, [c[0] if isinstance(c, tuple) else c for c in cur.choices]))
            first = cur.choices[0]
            cur.pick(pick(cur) if pick else (first[1] if isinstance(first, tuple) else first))
        elif hasattr(cur, "board_stop"):   # (the Battle Arcade's game board: stop it, on pick(state)'s square if given)
            cur.board_stop(pick(cur) if pick else None)
        elif isinstance(cur, _TIS):
            return seen, cur
    return seen, None


story.starting_region = "SINNOH"
g.live3d_headless = True
story.story_flags["received_starter_sinnoh"] = True
story.player_team = [mk(392), mk(395), mk(389)]
for _p in story.player_team:
    _p.level = 70
_own = [p.id for p in story.player_team]

print("G9-1: the Battle Factory - rentals, Lv 50, a swap after each win")
for _k in [k for k in story.story_flags if k.startswith("frontier_sfactory")]:
    story.story_flags.pop(_k)
t, pay = attendant("sfactory")
check(pay is not None and _fr.RULE_OF.get("sfactory") == "factory" and _fr.RULE_OF.get("jfactory") is None,
      "Sinnoh's Factory battles by the Factory's rules (Johto's keeps its own)")
seen, intro = run_counter(t, pay)
_room = seen.pop(0) if seen and seen[0][0] == "WHICH BATTLES?" else None
_lvl = seen.pop(0) if seen and seen[0][0] == "WHICH LEVEL?" else None
check(_room is not None and _room[1] == ["Single Battles", "Double Battles"] and _lvl is not None
      and [r.split(" -")[0] for r in _lvl[1]] == ["Level 50", "Open Level"],
      f"the Factory attendant asks: Single or Double Battles (G9-6), then Level 50 or Open Level (leftovers d) ({_room}, {_lvl})")
rent = story.story_flags.get("frontier_sfactory_rentals") or []
check(len(seen) == 3 and len(seen[0][1]) == 6 and len(seen[2][1]) == 4 and len(rent) == 3,
      f"choose 3 of the 6 rentals offered ({rent})")
b = intro.next_state if intro else None
lv = ({p.level for p in story.player_team if p} | {p.level for p in b.opponent_team}) if b else set()
check(b is not None and [p.id for p in story.player_team if p] == rent and b.battle_options.get("no_bag") and lv == {50},
      f"the battle: your rentals, not your own team, every Pokemon Lv 50 as Platinum's Level 50 room ({lv})")
foes = [p.id for p in b.opponent_team] if b else []
if b:
    b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)
check([p.id for p in story.player_team if p] == _own and _fr.wins(g, "sfactory") == 1, "after the battle: your own team back, 1 win")
seen, intro = run_counter(g.current_state, pay)
rent2 = story.story_flags.get("frontier_sfactory_rentals") or []
check([s[0] for s in seen] == ["TAKE WHICH? (CANCEL: KEEP YOURS)", "GIVE WHICH?"] and rent2[:1] == foes[:1] and rent2[1:] == rent[1:],
      f"after a win: swap one rental for one of the beaten Trainer's ({rent2})")
b = intro.next_state if intro else None
if b:
    b.player_won = False; b.continue_after_starter_loss(); frames(1); tap(g.current_state)
check(not story.story_flags.get("frontier_sfactory_rentals") and [p.id for p in story.player_team if p] == _own and _fr.wins(g, "sfactory") == 0,
      "a loss: the streak ends and the rentals go back")
story.story_flags["frontier_sfactory_wins"] = _fr.goal(g, "sfactory")
_th = _fr.next_trainer(g, "sfactory")
check(_th["name"] == "Factory Head Thorton" and _th["levels"] == [50] * len(_th["team"]) and _th["battle_options"].get("flat_level") == 50,
      f"Factory Head Thorton at the end of the streak, at Lv 50 too ({_th['team']})")

print("G9-2: the Battle Hall - one Pokemon, a type picked each battle, Ranks 1-10, Argenta")
from src.world import frontier_hall as _hall
check([_hall.foe_level(50, 1, 0), _hall.foe_level(50, 10, 0), _hall.foe_level(30, 1, 0), _hall.foe_level(50, 10, 16)] == [29, 42, 14, 50],
      "Platinum's level formula: Lv 50 meets Lv 29 at Rank 1 and Lv 42 at Rank 10; never above yours")
for _k in [k for k in story.story_flags if k.startswith("frontier_shall")]:
    story.story_flags.pop(_k)
t, pay = attendant("shall")
_pick_t = lambda cur: next(c[1] for c in cur.choices if isinstance(c, tuple) and c[1] in ("FIRE", 392)) if cur.title != "x" else None
seen, intro = run_counter(t, pay, _pick_t)
b = intro.next_state if intro else None
_foe = b.opponent_team[0] if b and b.opponent_team else None
_ft = [str(x).upper() for x in (g.assets.movesets.get(str(_foe.id), {}).get("types") or [])] if _foe else []
check([s[0] for s in seen] == ["ENTER WHICH POKEMON?", "BATTLE WHICH TYPE?"] and len(seen[1][1]) == 17
      and b is not None and [p.id for p in story.player_team if p] == [392] and len(b.opponent_team) == 1
      and "FIRE" in _ft and _foe.level == _hall.foe_level(70, 1, 0),
      f"enter one Pokemon, pick a type of the 17: one on one against a Fire Pokemon at Lv {_hall.foe_level(70, 1, 0)} ({_ft}, Lv {_foe.level if _foe else None})")
if b:
    b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)
check([p.id for p in story.player_team if p] == _own and _hall.rank(g, "FIRE") == 2 and _fr.wins(g, "shall") == 1,
      f"a win: your team back, Fire up to Rank 2 ({_hall.ranks(g)})")
seen, intro = run_counter(g.current_state, pay, _pick_t)
check([s[0] for s in seen] == ["BATTLE WHICH TYPE?"] and any("Fire  (Rank 2" in r for r in seen[0][1]),
      f"the next battle: straight to the type list, Fire at Rank 2 ({[r for r in seen[0][1] if r.startswith('Fire')]})")
b = intro.next_state if intro else None
if b:
    b.player_won = False; b.continue_after_starter_loss(); frames(1); tap(g.current_state)
check(not story.story_flags.get("frontier_shall_ranks") and _fr.wins(g, "shall") == 0 and [p.id for p in story.player_team if p] == _own,
      "a loss: the streak and the Ranks start over")
for _ in range(10):
    _hall.win(g, "ICE")
check("ICE" not in _hall.open_types(g) and len(_hall.open_types(g)) == 16, "a type beaten at Rank 10 can't be picked again")
_hall.reset(g)
story.story_flags["frontier_shall_wins"] = _fr.goal(g, "shall")
_ar = _fr.next_trainer(g, "shall")
check(_ar["name"] == "Hall Matron Argenta" and len(_ar["team"]) == 1 and _ar["levels"] == [70]
      and _hall.band(_hall.bst(g, _ar["team"][0])) == _hall.band(_hall.bst(g, 392)) and _ar["battle_options"].get("hall_mon") == 0,
      f"Hall Matron Argenta: one Pokemon of your Pokemon's base-stat band, at your level ({_ar['team']}, Lv {_ar['levels']})")
story.story_flags.pop("frontier_shall_wins", None)

print("G9-3: the Battle Castle - Castle Points, no healing between battles, rentals, a look at the foe")
from src.world import frontier_castle as _cas
for _k in [k for k in story.story_flags if k.startswith("frontier_scastle")]:
    story.story_flags.pop(_k)
story.player_team[0].held_item = "LEFTOVERS"
_plan = []


def _castle_pick(cur):
    rows = [c[1] if isinstance(c, tuple) else c for c in cur.choices]
    want = _plan.pop(0) if _plan and cur.title.split(" -")[0] in ("BATTLE CASTLE", "RENT WHICH ITEM?", "WHICH POKEMON?", "RANK UP WHICH?") else None
    return want if want in rows else rows[0]


_plan[:] = ["see", "up", "rent", "SITRUS_BERRY", 0, "go"]
t, pay = attendant("scastle")
seen, intro = run_counter(t, pay, _castle_pick)
b = intro.next_state if intro else None
_titles = [s[0] for s in seen]
check(_titles[:3] == ["ENTER POKEMON 1 OF 3", "ENTER POKEMON 2 OF 3", "ENTER POKEMON 3 OF 3"] and _titles[3] == "BATTLE CASTLE - 10 CP"
      and _cas.cp(g) == 1 and b is not None,
      f"enter three; Darach's 10 CP; a look at the foe (1), foes +5 levels (3), a Sitrus Berry (5): 1 CP left ({_titles[3:]})")
_mine = [p for p in story.player_team if p]
check(b is not None and [p.id for p in _mine] == _own and {p.level for p in _mine} == {50}
      and [p.held_item for p in _mine] == ["SITRUS_BERRY", None, None] and {p.level for p in b.opponent_team} == {55}
      and b.battle_options.get("no_bag"),
      f"the battle: your three at Lv 50, holding only what you rented; the foes Lv 55 ({[p.held_item for p in _mine]})")
if b:
    _m = b.game.story_manager.player_team
    _m[0].current_hp = _m[0].get_max_hp(); _m[1].current_hp = (_m[1].get_max_hp() * 3) // 4; _m[2].current_hp = 0
    b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)
_t = story.player_team
check(_cas.cp(g) == 1 + 43 and _t[0].held_item == "LEFTOVERS" and _t[2].current_hp == 1 and 0 < _t[1].current_hp < _t[1].get_max_hp()
      and _cas.rentals(g).get("392") == "SITRUS_BERRY",
      f"a win: Platinum's CP (7 + 6 + 1 for the three, 8 for few PP, 21 for the stronger foes = 43); no healing - the fainted one "
      f"gets up with 1 HP; your own held items back, the rental kept ({_cas.cp(g)} CP)")
_plan[:] = ["HP", 2, "rank", "recovery", "go"]
seen, intro = run_counter(g.current_state, pay, _castle_pick)
check([s[0] for s in seen][:2] == ["BATTLE CASTLE - 44 CP", "WHICH POKEMON?"] and _t[2].current_hp == _t[2].get_max_hp()
      and _cas.cp(g) == 34 and _cas.ranks(g)["recovery"] == 1,
      f"the next battle: restore a Pokemon's HP for 10 CP; Recovery Rank 2 costs 100 - not yet ({_cas.cp(g)} CP)")
b = intro.next_state if intro else None
if b:
    b.player_won = False; b.continue_after_starter_loss(); frames(1); tap(g.current_state)
check(_cas.cp(g) == 0 and not story.story_flags.get("frontier_scastle_items") and _fr.wins(g, "scastle") == 0,
      "a loss: Castle Points, Ranks and rentals are gone")
story.story_flags["frontier_scastle_cp"] = 300
check(_cas.rank_up(g, "item") and _cas.rank_up(g, "item") and not _cas.rank_up(g, "item") and _cas.cp(g) == 50
      and _cas.rank_up(g, "info") and _cas.cp(g) == 0,
      "Rank ups at Platinum's prices: Item 100 then 150, Info 50")
_cas.reset(g)
story.story_flags["frontier_scastle_wins"] = _fr.goal(g, "scastle")
_dr = _fr.next_trainer(g, "scastle")
check(_dr["name"] == "Castle Valet Darach" and _dr["levels"] == [50] * len(_dr["team"]) and _dr["battle_options"].get("level_cap") == 50,
      f"Castle Valet Darach at the end of the streak, at Lv 50 ({_dr['team']})")
story.story_flags.pop("frontier_scastle_wins", None)
story.player_team[0].held_item = None

print("G9-4: the Battle Arcade - the game board before each battle, Platinum's events by set")
from src.world import frontier_arcade as _arc
for _k in [k for k in story.story_flags if k.startswith("frontier_sarcade")]:
    story.story_flags.pop(_k)
story.player_team[0].held_item = "LEFTOVERS"
_land = []


def _arc_pick(cur):
    if hasattr(cur, "board_stop"):
        _boards.append(list(cur.cells))
        return _land.pop(0) if _land else None
    first = cur.choices[0]
    return first[1] if isinstance(first, tuple) else first


def _arc_win(b):
    if b:
        b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)


_boards = []
_land[:] = ["foe_poison"]
_arc_set1 = _arc.available(g)
t, pay = attendant("sarcade")
seen, intro = run_counter(t, pay, _arc_pick)
b = intro.next_state if intro else None
_mine = [p for p in story.player_team if p]
check(b is not None and len(_boards) == 1 and len(_boards[0]) == 16 and set(_boards[0]) <= set(_arc_set1)
      and "foe_poison" in _arc_set1 and "swap" in _arc_set1 and not {"foe_hp", "foe_level", "rain", "trick_room", "pass", "bp1"} & set(_arc_set1),
      f"enter three, then the board spins: Game 1 has only set 1's events - statuses, Berries, swap, no HP, levels, weather, BP ({sorted(_arc_set1)})")
check(b is not None and [p.id for p in _mine] == _own and {p.level for p in _mine} == {50} and [p.held_item for p in _mine] == [None] * 3
      and all(p.status == "poison" or {"POISON", "STEEL"} & set(p.types or []) for p in b.opponent_team)
      and any(p.status == "poison" for p in b.opponent_team),
      f"it stopped on Foes poisoned: your three at Lv 50 with their items put away; the foes start poisoned ({[p.status for p in b.opponent_team] if b else None})")
_arc_win(b)
check(story.player_team[0].held_item == "LEFTOVERS" and _fr.wins(g, "sarcade") == 1 and {p.level for p in story.player_team} == {70},
      "a win: your own items and levels back")
_land[:] = ["ally_berry"]
seen, intro = run_counter(g.current_state, pay, _arc_pick)
b = intro.next_state if intro else None
_held = [p.held_item for p in story.player_team]
check(b is not None and all(h in _arc.BERRIES[1] for h in _held) and len(_arc.rentals(g) if hasattr(_arc, "rentals") else story.story_flags.get("frontier_sarcade_items") or {}) == 3,
      f"Game 2, You get Berries: each of your three holds one of set 1-3's Berries ({_held})")
_arc_win(b)
_land[:] = ["rain"]
seen, intro = run_counter(g.current_state, pay, _arc_pick)
b = intro.next_state if intro else None
_wab = {str(getattr(p, "ability", "") or "").upper().replace("_", "-") for p in list(b.opponent_team) + list(story.player_team) if p} if b else set()
check(b is not None and b.battle_options.get("arcade_event") == "rain" and (b.weather == "RAIN" and b.weather_turns >= 99 or _wab & {"DRIZZLE", "DROUGHT", "SAND-STREAM", "SNOW-WARNING"}) and all(h in _arc.BERRIES[1] for h in [p.held_item for p in story.player_team]),
      f"Game 3, Rain: the whole battle in the rain (unless a weather ability changes it, as in Platinum); the Berries still held - they last the streak ({b.weather if b else None})")
_arc_win(b)
_land[:] = ["swap"]
seen, intro = run_counter(g.current_state, pay, _arc_pick)
b = intro.next_state if intro else None
_swapped = b is not None and [p.id for p in b.opponent_team] == _own and [p.id for p in story.player_team] != _own
_arc_win(b)
check(_swapped and [p.id for p in story.player_team] == _own and _fr.wins(g, "sarcade") == 4,
      "Game 4, Swap teams: you battle with the foe's Pokemon and they with yours; your own back afterwards")
check("pass" in _arc.available(g, 5, 2) and "pass" not in _arc.available(g, 5, 3) and "bp1" in _arc.available(g, 4, 1)
      and "bp3" in _arc.available(g, 7, 4) and "swap" not in _arc.available(g, 7, 7) and "trick_room" in _arc.available(g, 4, 1)
      and "trick_room" not in _arc.available(g, 5, 1),
      "Platinum's table: No battle on even games from set 5, 1 BP on odd games from set 4, 3 BP from set 7, no swap on the 7th, Trick Room in set 4 and 6+")
from src.world import battle_points as _bpm
_b0, _s0 = _bpm.bp(story), _arc.speed(g)
_arc.land(g, "bp3"); _arc.land(g, "speed_up")
check(_bpm.bp(story) == _b0 + 3 and _arc.speed(g) == _s0 - 1, "Get 3 BP; Speed up makes the board quicker for the rest of the streak")
_w0 = _fr.wins(g, "sarcade")
_ln = _arc.land(g, "pass")
check(_fr.wins(g, "sarcade") == _w0 + 1 and "No battle" in " ".join(_ln), "No battle: the game counts as a win")
story.story_flags["frontier_sarcade_wins"] = _fr.goal(g, "sarcade")
_dr = _fr.next_trainer(g, "sarcade")
check(_dr["name"] == "Arcade Star Dahlia" and _dr["levels"] == [50] * len(_dr["team"]) and "pass" not in _arc.available(g, 5, 2),
      f"Arcade Star Dahlia at the end of the streak, at Lv 50, and no skipping her ({_dr['name']})")
story.story_flags["frontier_sarcade_wins"] = 2
_arc.after_battle(g, False); _fr.after_battle(g, "sarcade", False)
check(not story.story_flags.get("frontier_sarcade_items") and not story.story_flags.get("frontier_sarcade_speed") and _fr.wins(g, "sarcade") == 0,
      "a loss: the streak's Berries, items and board speed are gone")
story.player_team[0].held_item = None

print("G9-5: the Battle Tower's Double and Multi Battle Rooms, Platinum's Stat Trainers as partners")
from src.world import frontier_tower as _tow
import random
for _k in [k for k in story.story_flags if k.startswith("frontier_stower")]:
    story.story_flags.pop(_k)
for _p in story.player_team:
    _p.heal_full()
_room = []


def _tow_pick(cur):
    rows = [c[1] if isinstance(c, tuple) else c for c in cur.choices]
    want = _room.pop(0) if _room else None
    return want if want in rows else rows[0]


_g4 = {t["name"] for t in _fr.data4(g)["trainers"]}
_room[:] = ["stower"]
t, pay = attendant("stower")
seen, intro = run_counter(t, pay, _tow_pick)
b = intro.next_state if intro else None
check(seen and seen[0][0] == "WHICH BATTLE ROOM?" and [r.split(" -")[0] for r in seen[0][1]] == ["Single Battle Room", "Double Battle Room", "Multi Battle Room"]
      and b is not None and not getattr(b, "partner_team", None) and len([p for p in b.opponent_team if p]) == 3,
      f"the Tower attendant asks which room; the Single room is as before, three on three ({seen[:1]})")
if b:
    b.player_won = False; b.continue_after_starter_loss(); frames(1); tap(g.current_state)
_room[:] = ["stower_double"]
seen, intro = run_counter(t, pay, _tow_pick)
b = intro.next_state if intro else None
check(b is not None and b.battle_options.get("double") is not None or (b is not None and "Double" in type(b).__name__),
      f"the Double room: a Double Battle ({type(b).__name__ if b else None})")
_dn = _fr.next_trainer(g, "stower_double")
check(b is not None and len([p for p in b.opponent_team if p]) == 4 and _fr.goal(g, "stower_double") > 10 ** 6
      and _dn["name"].split(" ")[-1] in {n.split(" ")[-1] for n in _g4} and len(_dn["team"]) == 4,
      f"four Pokemon a side, Platinum's Tower Trainers; no Palmer here - an endless streak, as in Platinum ({_dn['name']})")
if b:
    b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)
check(_fr.wins(g, "stower_double") == 1 and _fr.wins(g, "stower") == 0, "a Double win counts for the Double room's own streak")
_room[:] = ["stower_multi", "riley"]
seen, intro = run_counter(t, pay, _tow_pick)
b = intro.next_state if intro else None
_rs = {s[0] for s in _tow.partner_sets(g)["riley"]}
_pt = list(getattr(b, "partner_team", None) or [])
check([s[0] for s in seen][-1:] == ["WHICH PARTNER?"] and [r.split(" -")[0] for r in seen[-1][1]] == ["Cheryl", "Mira", "Riley", "Marley", "Buck"],
      f"the Multi room: pick a partner - Platinum's five Stat Trainers ({seen[-1:]})")
check(b is not None and len(_pt) == 2 and {p.id for p in _pt} <= _rs and len({p.id for p in _pt}) == 2 and all(p.held_item for p in _pt)
      and len(getattr(b, "foe_teams", None) or []) == 2 and all(len(x) == 2 for x in b.foe_teams),
      f"Riley beside you with two of his own Tower Pokemon and items; two Trainers against you, two Pokemon each ({[(p.id, p.held_item) for p in _pt]})")
_ri = _tow.partner_info(g, random.Random(3))
check(len(_ri["team_moves"]) == 2 and all(len(m) == 4 for m in _ri["team_moves"])
      and all(m in g.assets.moves for ms in _ri["team_moves"] for m in ms) if hasattr(g.assets, "moves") else len(_ri["team_moves"]) == 2,
      f"each partner Pokemon with Platinum's four moves ({_ri['team_moves']})")
if b:
    b.player_won = False; b.continue_after_starter_loss(); frames(1); tap(g.current_state)
check(_fr.wins(g, "stower_multi") == 0 and _fr.wins(g, "stower_double") == 1, "a Multi loss ends only the Multi streak")
_p0 = list(story.player_team)
story.player_team = [_p0[0]]
check(_tow.rule_problem(g, "stower_double") is not None and _fr.rule_problem(g, "stower_double") is not None,
      "the Double room needs at least two Pokemon that can battle")
story.player_team = _p0
for _k in [k for k in story.story_flags if k.startswith("frontier_stower")]:
    story.story_flags.pop(_k)

print("G9-6: the Factory's Double Battles - three rentals of six, two out at a time, Lv 50")
for _k in [k for k in story.story_flags if k.startswith("frontier_sfactory")]:
    story.story_flags.pop(_k)
for _p in story.player_team:
    _p.heal_full()
_room2 = []


def _fd_pick(cur):
    rows = [c[1] if isinstance(c, tuple) else c for c in cur.choices]
    want = _room2.pop(0) if _room2 and cur.title in ("WHICH BATTLES?", "WHICH LEVEL?") else None
    return want if want in rows else rows[0]


_room2[:] = ["double", "sfactory_double"]
t, pay = attendant("sfactory")
seen, intro = run_counter(t, pay, _fd_pick)
b = intro.next_state if intro else None
_dr = story.story_flags.get("frontier_sfactory_double_rentals") or []
check([s[0] for s in seen][:5] == ["WHICH BATTLES?", "WHICH LEVEL?", "RENTAL 1 OF 3", "RENTAL 2 OF 3", "RENTAL 3 OF 3"] and len(seen[2][1]) == 6 and len(_dr) == 3,
      f"Double Battles: choose 3 of the 6 rentals offered ({_dr})")
check(b is not None and "Double" in type(b).__name__ and [p.id for p in story.player_team if p] == _dr
      and len([p for p in b.opponent_team if p]) == 3 and {p.level for p in story.player_team if p} | {p.level for p in b.opponent_team} == {50}
      and not story.story_flags.get("frontier_sfactory_rentals"),
      f"a Double Battle with your rentals against three, all Lv 50; the Single streak untouched ({type(b).__name__ if b else None})")
if b:
    b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)
check([p.id for p in story.player_team] == _own and _fr.wins(g, "sfactory_double") == 1 and _fr.goal(g, "sfactory_double") > 10 ** 6
      and story.story_flags.get("frontier_sfactory_double_swap"),
      "a win: your own team back, the Double streak at 1 (endless - Thorton battles in the Singles only), a swap offered next time")
_room2[:] = ["double", "sfactory_double"]
seen, intro = run_counter(t, pay, _fd_pick)
b = intro.next_state if intro else None
check([s[0] for s in seen][:3] == ["WHICH BATTLES?", "WHICH LEVEL?", "TAKE WHICH? (CANCEL: KEEP YOURS)"] and b is not None,
      f"the next Double battle: the swap, as in the Singles ({[s[0] for s in seen]})")
if b:
    b.player_won = False; b.continue_after_starter_loss(); frames(1); tap(g.current_state)
check(_fr.wins(g, "sfactory_double") == 0 and not story.story_flags.get("frontier_sfactory_double_rentals") and [p.id for p in story.player_team] == _own,
      "a loss: the streak over, the rentals handed back")
for _k in [k for k in story.story_flags if k.startswith("frontier_sfactory")]:
    story.story_flags.pop(_k)

print("Leftovers (d): the Factory's Open Level - Lv 100, its own streaks, Thorton in the Open singles")
for _p in story.player_team:
    _p.heal_full()
for _kind, _fac in (("single", "sfactory_open"), ("double", "sfactory_double_open")):
    _room2[:] = [_kind, _fac]
    t, pay = attendant("sfactory")
    seen, intro = run_counter(t, pay, _fd_pick)
    b = intro.next_state if intro else None
    _or = story.story_flags.get(f"frontier_{_fac}_rentals") or []
    _lvs = ({p.level for p in story.player_team if p} | {p.level for p in b.opponent_team if p}) if b else set()
    check(b is not None and len(_or) == 3 and [p.id for p in story.player_team if p] == _or and _lvs == {100}
          and ("Double" in type(b).__name__) == (_kind == "double") and not story.story_flags.get("frontier_sfactory_rentals"),
          f"{_fr.NAMES[_fac]}: three rentals, every Pokemon Lv 100, its own streak ({_lvs}, {type(b).__name__ if b else None})")
    if b:
        b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)
    check([p.id for p in story.player_team] == _own and _fr.wins(g, _fac) == 1 and _fr.wins(g, "sfactory") == 0
          and (_fr.goal(g, _fac) > 10 ** 6) == (_kind == "double"),
          f"{_fr.NAMES[_fac]}: a win counts there only ({_fr.wins(g, _fac)}; Thorton {'never' if _kind == 'double' else 'at ' + str(_fr.goal(g, _fac))})")
story.story_flags["frontier_sfactory_open_wins"] = _fr.goal(g, "sfactory_open")
_th = _fr.next_trainer(g, "sfactory_open")
check("Thorton" in _th["name"] and set(_th.get("levels") or []) == {100} and (_th.get("battle_options") or {}).get("flat_level") == 100,
      f"the Open Level's Thorton battles at Lv 100 ({_th['name']}, {_th.get('levels')})")
for _k in [k for k in story.story_flags if k.startswith("frontier_sfactory")]:
    story.story_flags.pop(_k)

# ---- 12-14 leftovers (b): Platinum's zone weather - D05R0104/0105 heavy snow (6) on Mt. Coronet's floors 3 and 5 only; R227
# and D16 (Stark Mountain's outside) volcanic ash (9): seasons "weather_floors", weather_fx map_fx
from src.world import seasons as _sea, weather_fx as _wfx
_wsv = (getattr(g, "weather_fx", True), getattr(g, "weather_spot", None))
g.weather_fx = True
_cor = {}
for _fi in range(10):
    g.weather_spot = ("MT_CORONET_BASE", _fi, (0, 0))
    _cor[_fi] = (_sea.area_weather(g, "MT_CORONET_BASE"), _wfx.shown(g, "MT_CORONET_BASE"))
_snowy = sorted(k for k, v in _cor.items() if v == ("SNOW", "SNOW"))
_clear = all(v == (None, None) for k, v in _cor.items() if k not in (3, 5))
check(_snowy == [3, 5] and _clear, f"Mt. Coronet: snow falls on its two snowy mountainsides only, as Platinum's zones ({_snowy}, {_clear})")
_ash = {k: (_wfx.map_fx(g, k, floor=0), _wfx.map_fx(g, k, floor=1)) for k in ("SINNOH_ROUTE_227", "STARK_MOUNTAIN")}
check(all(v == ("ASH", None) for v in _ash.values()), f"Route 227 and Stark Mountain's outside: ash falls, not inside the mountain ({_ash})")
g.weather_fx, g.weather_spot = _wsv

print(f"##### {fails} failures")
