# The Battle Frontier's own rules and Emerald's Battle Tents (Hoenn G6b, 12-14; src/world/frontier_rules.py, frontier.py
# TENTS, hoenn_rom_tools/h_g6_tents.py): the Arena's three-turn judging, the Palace's Nature-picked moves, the Factory's
# rentals and swaps (in the Frontier's lobby), and the three Tents walked into and won (Lv 30, the prize, your team back).
# Glue after harness_head.py:
#   cat dev/checks/harness_head.py dev/checks/hoenn_rules_body.py > dev/checks/out/check_hoenn_rules.py
import json
from src.core.sprite_paths import char_sheet, char_at   # (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)
from collections import deque
from src.states.overworld import PlayState, CityState
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld.dungeon import DungeonState
from src.states.menus import StarterSelectionState as _SSS

fails = []
import os as _os
# (11-23, speed: half the suite's time went into drawing every frame - nothing here reads the screen but the pictures.
#  Draw one frame in DRAW_EVERY, and always while someone talks; HM_DRAW_EVERY=1 draws them all, as before.
#  11-25, the Checks branch's profile: no check here reads the screen between those, so the default draws only while
#  someone talks, on frames()'s last frame and where a check draws for itself (the deck pictures): 157 s -> 109 s.)
DRAW_EVERY = max(1, int(_os.environ.get("HM_DRAW_EVERY", "1000000")))
_drawn = [0]


def _draw(st, talking=False):
    _drawn[0] += 1
    if talking or _drawn[0] % DRAW_EVERY == 0:
        st.draw()


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _htm(key):
    """A TM key (11-17: one list in every region, so Hoenn's TMs are the same keys; kept so the checks read as before)."""
    return key


g.dungeon_routes = True; g.walk_towns = True
story.story_flags["hoenn_version"] = "OMEGA_RUBY"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_area = g.loader.area_data["STORY_PROGRESSION"]
import importlib.util as _u
_spec = _u.spec_from_file_location("emerald", "dev/builders/town_maps/emerald.py")
_em = _u.module_from_spec(_spec); _spec.loader.exec_module(_em)
BUILT = list(_em.HOENN)


def tap(st, n=600):
    for _ in range(n):
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible:
            st.dialogue_box.advance()
        else:
            return
        st.update(); st.draw()


def frames(n):
    for i in range(n):
        g.current_state.update()
        if i == n - 1:
            g.current_state.draw()
        else:
            _draw(g.current_state)


def open_map(key, came):
    story.current_area_key, story.last_area_key = key, came
    g.walk_town_pos = None
    st = CityState(g) if _area[key].get("area_type") == "town" else None
    if st is None or not isinstance(st, _WTS):
        st = PlayState(g); g.states["play"] = st
    g.change_state(st)
    frames(2)
    tap(g.current_state)
    return g.current_state


def _play(st, frames=1500):
    said = []
    for i in range(frames):
        s = g.current_state
        if s is not st:
            said.append("<" + type(s).__name__ + ">"); break
        sc = st.scenes if isinstance(st, _WTS) else st._scenes()
        talking = getattr(st, "npc_active", False) or (getattr(st, "dialogue_box", None) is not None and st.dialogue_box.visible)
        if talking:
            box = st.npc_dialogue if getattr(st, "npc_active", False) else st.dialogue_box
            t = " ".join(box.text_lines or [])
            if not said or said[-1] != t:
                said.append(t)
            if getattr(st, "npc_active", False):
                st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            else:
                st.dialogue_box.advance()
        st.update(); _draw(st, talking)
        if i > 60 and not sc.busy() and not talking and len(said) > 1:
            break
    return said
from src.states.battle import TrainerIntroState as _TIS
from src.states.systems.pick_list import PickListState as _PLS
from src.world import frontier as _fr
def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m); fails.append(m) if not c else None
def talk(st, at, face):
    st.player, st.facing, st.anim = at, face, 0
    st.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="", scancode=0)])
    said = []
    for _ in range(40):
        said += _play(st, 300)
        cur = g.current_state
        if isinstance(cur, _PLS):
            said.append("[" + cur.title + "]"); cur.pick(cur.choices[0][1]); continue
        if isinstance(cur, _TIS):
            return said, cur.next_state
        if cur is st and not (getattr(st, "npc_active", False) or st.dialogue_box.visible):
            break
    return said, None
import random
from src.states.battle import TrainerBattleState
from src.world import frontier_rules as fr
def mon(pid, level, moves, nature=None):
    p = mk(pid); p.level = level; p.moves = list(moves); p.current_hp = p.get_max_hp()
    if nature: p.nature = nature
    return p
frontier = _fr
_own_team = list(story.player_team)
print("1) the Arena and the Palace in battle")
story.level_cap_mode = "NONE"; story.current_area_key = "HOENN_BATTLE_FRONTIER"
print("1) Arena: three turns, then the judges")
story.player_team = [mon(66, 15, ["KARATE-CHOP"]), mon(25, 50, ["THUNDERBOLT"])]
b = TrainerBattleState(g, [mon(143, 50, ["SPLASH"]), mon(19, 30, ["TACKLE"])], trainer_class="YOUNGSTER", trainer_name="T",
                       options=frontier.RULES["arena"])
g.change_state(b); drive(b, 400)
seen = []
for t in range(3):
    b.chosen_move = "KARATE-CHOP"; b.resolve_turn(True); seen += drive(b, 2500)
check(any("judges' decision" in s for s in seen), "the referee calls the judges after turn 3")
check(any("SNORLAX lost the judgment" in s for s in seen) and b.current_opponent_idx == 1, "Snorlax (Splash) loses the judgment, Rattata comes out")
check(b.player_pokemon is story.player_team[0] and b.player_hp > 0, "Machop stays in")
print("2) Arena: no switching, no bag")
b.phase = "MENU"; seen = []
b.open_party_menu(); seen += drive(b, 300)
check(any("one on one" in s for s in seen), "switch refused: " + str(seen[-1:]))
print("3) Palace: style picks follow the Nature")
moves = ["TACKLE", "SWORDS-DANCE", "THUNDER-WAVE"]
check([fr.style_of(g, m) for m in moves] == ["attack", "defense", "support"], "styles: " + str([fr.style_of(g, m) for m in moves]))
story.player_team = [mon(25, 50, moves, "SASSY")]
b = TrainerBattleState(g, [mon(19, 50, moves, "GENTLE")], trainer_class="YOUNGSTER", trainer_name="T", options=frontier.RULES["palace"])
g.change_state(b); drive(b, 400)
rng = random.Random(1); c = {"attack": 0, "defense": 0, "support": 0, None: 0}
for _ in range(2000):
    m = fr.pick(b, b.player_pokemon, rng); c[fr.style_of(g, m) if m else None] += 1
print("    Sassy above half:", c)
check(1650 < c["attack"] < 1850, "Sassy attacks ~88% above half")
b.player_hp = 1; b.player_pokemon.current_hp = 1
c = {"attack": 0, "defense": 0, "support": 0, None: 0}
for _ in range(2000):
    m = fr.pick(b, b.player_pokemon, rng); c[fr.style_of(g, m) if m else None] += 1
print("    Sassy at low HP:", c)
check(1050 < c["support"] < 1270, "Sassy supports ~58% at low HP")
b.player_hp = b.player_max_hp; b.player_pokemon.current_hp = b.player_hp
b.phase = "MENU"; seen = []
b.open_move_menu(); seen += drive(b, 50)
check(any("decided to use" in s or "incapable" in s for s in seen), "FIGHT: it picks its own move: " + str(seen[:2]))
check(b.phase == "BATTLE" and b.chosen_move in moves + ["SPLASH"], "then the sum (phase %s, move %s)" % (b.phase, b.chosen_move))
foe = [b._ai_choose(b.opponent_pokemon, b.player_pokemon) for _ in range(300)]
check(sum(fr.style_of(g, m) == "defense" for m in foe) > 150, "Gentle foe mostly defends above half")
b.player_hp = 10; b.player_pokemon.current_hp = 10
lines = fr.turn_end(b)
check(lines == ["PIKACHU began growling deeply!"], str(lines))
check(fr.turn_end(b) == [], "said once")
print("4) facilities get the rules")
info = frontier.next_trainer(g, "arena"); check(info.get("battle_options", {}).get("arena"), "arena trainer")
info = frontier.next_trainer(g, "palace"); check(info.get("battle_options", {}).get("palace"), "palace trainer")
check("Mind, Skill and Body" in " ".join(frontier.intro_lines(g, "arena")), "the attendant explains")
story.player_team = _own_team
print("2) the Factory's rentals, in the Frontier")
for _k in [k for k in story.story_flags if k.startswith("frontier_")]:
    story.story_flags.pop(_k)
st = open_map("HOENN_BATTLE_FRONTIER", "HOENN_SS_TIDAL")
fl = None
for i in range(1, 12):
    while len(st.run.floors) <= i:
        st.run.enter_floor(len(st.run.floors))
    st.run.enter_floor(i); frames(1)
    figs = [m for m in st.run.floor.movers if getattr(m, "kind", "") == "figure" and (m.payload or {}).get("facility") == "factory"]
    if figs:
        fl = i; break
own = [p.id for p in story.player_team if p]
st._get_route_callback(figs[0].payload)()
picks = []
for _ in range(20):
    tap(g.current_state); frames(1)
    cur = g.current_state
    if isinstance(cur, _PLS):
        picks.append([c[0] if isinstance(c, tuple) else c for c in cur.choices]); cur.pick(cur.choices[0][1] if isinstance(cur.choices[0], tuple) else cur.choices[0])
    elif isinstance(cur, _TIS):
        break
cur = g.current_state
rent = story.story_flags.get("frontier_factory_rentals")
check(len(picks) == 3 and len(picks[0]) == 6 and len(picks[2]) == 4 and len(rent or []) == 3, f"choose 3 of 6 rentals ({rent})")
b = cur.next_state if isinstance(cur, _TIS) else None
check(b is not None and [p.id for p in story.player_team if p] == rent and b.battle_options.get("rental") == rent and b.battle_options.get("no_bag"),
      f"the battle: your rentals, not your team ({[p.id for p in story.player_team if p]})")
lv = {p.level for p in story.player_team if p} | {p.level for p in b.opponent_team}
check(len(lv) == 1, f"rentals as strong as the foes ({lv})")
foes = [p.id for p in b.opponent_team]
b.player_won = True; b.exit_battle(); frames(1); tap(g.current_state)
check([p.id for p in story.player_team if p] == own and _fr.wins(g, "factory") == 1, "after the battle: your own team back, 1 win")
st = g.current_state
st._get_route_callback(figs[0].payload)()
seen = []
for _ in range(20):
    tap(g.current_state); frames(1)
    cur = g.current_state
    if isinstance(cur, _PLS):
        seen.append(cur.title); cur.pick(cur.choices[0][1])
    elif isinstance(cur, _TIS):
        break
rent2 = story.story_flags.get("frontier_factory_rentals")
check(seen == ["TAKE WHICH? (CANCEL: KEEP YOURS)", "GIVE WHICH?"] and rent2[0] == foes[0] and rent2[1:] == rent[1:], f"after a win: swap one for the beaten team's ({seen}, {rent2})")
b = g.current_state.next_state
b.player_won = False; b.continue_after_starter_loss(); frames(1); tap(g.current_state)
check(not story.story_flags.get("frontier_factory_rentals") and [p.id for p in story.player_team if p] == own, "a loss: the rentals go back")
print("3) the Battle Tents")
own = [p.id for p in story.player_team if p]
for town, came, door, fac, item in (("SLATEPORT_CITY", "HOENN_ROUTE_109", "OUT:10,12", "tent_slateport", "FULL_HEAL"),
                                    ("VERDANTURF_TOWN", "HOENN_ROUTE_117", "OUT:3,7", "tent_verdanturf", "NEST_BALL"),
                                    ("FALLARBOR_TOWN", "HOENN_ROUTE_113", "OUT:8,7", "tent_fallarbor", "HYPER_POTION")):
    print("==", town)
    st = open_map(town, came)
    st._go("tent", door); frames(2)
    check(st.room == "tent", f"walked into the Tent ({st.room})")
    n0 = story.inventory.get(item, 0)
    for k in range(3):
        said, b = talk(st, (6, 6), (0, -1))
        if b is None:
            check(False, f"battle {k+1}: no battle ({said[-3:]})"); break
        lv = {p.level for p in b.opponent_team}
        mine = {p.level for p in story.player_team if p}
        kind = _fr.RULE_OF[fac]
        check(lv == {30} and (max(mine) <= 30 if kind == "factory" else b.battle_options.get("level_cap") == 30) and b.battle_options.get(kind if kind != "factory" else "rental"),
              f"battle {k+1}: Lv 30 by the {kind}'s rules ({lv}, {mine}, {sorted(b.battle_options)})")
        b.player_won = True; b.exit_battle(); frames(2)
        said = _play(g.current_state, 400)
        st = g.current_state
    check(story.inventory.get(item, 0) == n0 + 1 and _fr.wins(g, fac) == 0 and [p.id for p in story.player_team if p] == own,
          f"three wins: the prize ({item}), the streak resets, your own team ({said[-2:]})")
    opts = st._door_options("contest")
    check(any(o.get("text") == "Contest Hall" for o in opts), "the Contest Hall's option still there for the counter")
print("6) the Battle Dome (Hoenn G8): tournaments, the card, two of three, Tucker in the final")
import random as _rd
_rd.seed(11)
from src.world import frontier_rules as _R
for _k in [k for k in story.story_flags if k.startswith("frontier_")]:
    story.story_flags.pop(_k)
story.player_team = [mk(254), mk(260), mk(257)]
_three = [p.id for p in story.player_team]
st = open_map("HOENN_BATTLE_FRONTIER", "HOENN_SS_TIDAL")
_dr = st.rooms.get("dome") if hasattr(st, "rooms") else None
_br = None
for i in range(1, 12):
    while len(st.run.floors) <= i:
        st.run.enter_floor(len(st.run.floors))
    st.run.enter_floor(i); frames(1)
    figs = [m for m in st.run.floor.movers if getattr(m, "kind", "") == "figure" and (m.payload or {}).get("facility") == "dome"]
    if figs:
        break
check(bool(figs), "the Dome's attendant stands in its lobby")
_cards = []
_dc0 = _R.dome_card
_R.dome_card = lambda *a: _cards.append(_dc0(*a)) or _cards[-1]
st._get_route_callback(figs[0].payload)()
_said, _rows = [], []
for _ in range(30):
    cur = g.current_state
    if getattr(cur, "dialogue_box", None) is not None and cur.dialogue_box.visible:
        _said += list(cur.dialogue_box.text_lines or [])
    tap(cur); frames(1)
    cur = g.current_state
    if isinstance(cur, _PLS):
        _rows.append([c[1] for c in cur.choices]); cur.pick(cur.choices[-1][1])
    elif isinstance(cur, _TIS):
        break
_R.dome_card = _dc0
_br = _R.bracket(g, "dome")
_txt = " ".join(_said + [l for c in _cards for l in c])
check(_br and len(_br["slots"]) == 16 and sorted(p["seed"] for p in _br["slots"]) == list(range(1, 17))
      and [p["seed"] for p in _br["slots"]] == _R.SEED_AT and not any(p.get("tucker") for p in _br["slots"]),
      f"a tournament of 16, Emerald's bracket, no Tucker in the first ({[p['seed'] for p in (_br or {}).get('slots', [])]})")
check("first round" in _txt and "Their Pokemon:" in _txt and "Which two" in _txt and "Welcome to the Battle Dome" in _txt,
      f"the attendant explains, then the opponent's card ({_said[:8]})")
b = cur.next_state if isinstance(cur, _TIS) else None
check(_rows == [[0, 1, 2], [0, 1]] and b is not None and b.battle_options.get("team_only") == [2, 1] and b.battle_options.get("no_bag"),
      f"you pick two of your three ({_rows}, {getattr(b, 'battle_options', None)})")
check(b is not None and [p.id for p in story.player_team] == [_three[2], _three[1]] and len(b.opponent_team) == 2,
      f"the battle: your two against their two ({[p.id for p in story.player_team]}, {len(getattr(b, 'opponent_team', []))})")
b.player_won = True; b.exit_battle(); frames(1)
_after = _play(g.current_state, 300)
check([p.id for p in story.player_team] == _three and _fr.wins(g, "dome") == 1 and _R.bracket(g, "dome")["round"] == 1
      and sum(_R.bracket(g, "dome")["alive"]) == 8, f"after the round: your three back, 8 left in the quarterfinals ({_after[:2]})")
for _n in range(3):   # (the rest of the first tournament, then the second: Tucker the 2nd seed, met in the final)
    _fr.next_trainer(g, "dome"); _fr.after_battle(g, "dome", True)
check(not _R.bracket(g, "dome") and story.story_flags.get("frontier_dome_titles") == 1, "four rounds won: a tournament won")
for _n in range(3):
    _ti = _fr.next_trainer(g, "dome")
    _b2 = _R.bracket(g, "dome")
    if _n == 0:
        _tk = next(p for p in _b2["slots"] if p.get("tucker"))
        check(_tk["seed"] == 2, f"the 2nd tournament: Dome Ace Tucker, seed 2 ({_tk['seed']})")
    _fr.after_battle(g, "dome", True)
_ti = _fr.next_trainer(g, "dome")
_card = _R.dome_card(g, "dome", _ti)
check(_fr.brain_next(g, "dome") and _ti["name"] == "Dome Ace Tucker" and len(_ti["team"]) == 2 and set(_ti["team"]) <= {260, 373, 6}
      and _ti["held_items"]["373"] == "LUM_BERRY" and _ti["movesets"]["260"] == ["SURF", "EARTHQUAKE", "ICE-BEAM", "COUNTER"]
      and len(_ti["team_evs"]) == 2 and "final" in _card[0] and "Dome Ace" in _card[2],
      f"the final: Tucker, two of his Silver three with Emerald's sets ({_ti['team']}, {_card[:3]})")
_won = _fr.after_battle(g, "dome", True)
check(story.story_flags.get("frontier_dome_silver") and _fr.goal(g, "dome") == _R.DOME_AGAIN and any("third tournament" in l for l in _won),
      f"Tucker beaten: the Silver Tactics Symbol; next, Tucker in the final of the third ({_won})")
_s = _R.style(g, ["SWORDS-DANCE", "FLAMETHROWER", "SURF", "ICE-BEAM", "PROTECT", "EARTHQUAKE"])
check(_R.style(g, ["EXPLOSION", "TACKLE"]) == "Willing to risk total disaster at times." and _s == "Uses many popular moves." or _s,
      f"the card's style line from the moves, Emerald's table ({_s})")
story.player_team = [mk(254), mk(260)]
check(_fr.rule_problem(g, "dome") and "three" in _fr.rule_problem(g, "dome")[0], "two Pokemon can't enter: the Dome takes three")
story.player_team = _own_team
print("7) the Battle Pike (Hoenn G8b): three paths, eight events, no healing between rooms, Lucy after two passes")
_rd.seed(4)
for _k in [k for k in story.story_flags if k.startswith("frontier_")]:
    story.story_flags.pop(_k)
story.player_team = [mk(254), mk(260), mk(257), mk(25)]
for _p in story.player_team:
    _p.level = 60; _p.current_hp = _p.get_max_hp()
st = open_map("HOENN_BATTLE_FRONTIER", "HOENN_SS_TIDAL")
figs = []
for i in range(1, 12):
    while len(st.run.floors) <= i:
        st.run.enter_floor(len(st.run.floors))
    st.run.enter_floor(i); frames(1)
    figs = [m for m in st.run.floor.movers if getattr(m, "kind", "") == "figure" and (m.payload or {}).get("facility") == "pike"]
    if figs:
        break
check(bool(figs), "the Pike's attendant stands in its lobby")
_doors = []
_pd0 = _R.pike_doors
_R.pike_doors = lambda game, rng=_rd: (_doors.append(_pd0(game, rng)) or ([ "single", "none", "wild"], 0, _R.PIKE_HINTS[1][0]))
_said = []
def _walk_in(pick):
    st = g.current_state
    st._get_route_callback(figs[0].payload)()
    rows = None
    for _ in range(40):
        cur = g.current_state
        if getattr(cur, "dialogue_box", None) is not None and cur.dialogue_box.visible:
            _said.extend(cur.dialogue_box.text_lines or [])
        if isinstance(cur, _PLS):
            rows = [c[0] for c in cur.choices]; cur.pick(pick)
            pick = None
            continue
        if isinstance(cur, (_TIS,)) or type(cur).__name__ == "WildBattleState":
            return rows, cur
        tap(cur); frames(1)
        if rows is not None and not isinstance(g.current_state, _PLS) and not getattr(g.current_state, "dialogue_box", None):
            break
    return rows, g.current_state
_rows, cur = _walk_in(1)   # (the middle path: nobody there)
check(_rows == ["The left path", "The middle path", "The right path"] and _R.pike_room(g, "pike") == 1
      and any("Welcome to the Battle Pike" in l for l in _said),
      f"three paths; the middle one empty: on to room 2 ({_rows}, room {_R.pike_room(g, 'pike')})")
_hp = [p.current_hp for p in _R.three(g)]
_rows, cur = _walk_in(0)   # (the left path: a Trainer)
b = cur.next_state if isinstance(cur, _TIS) else None
check(b is not None and b.battle_options.get("team_only") == [0, 1, 2] and b.battle_options.get("no_bag") and len(story.player_team) == 3,
      f"the left path: a Trainer, your first three only ({getattr(b, 'battle_options', None)})")
if b is not None:
    story.player_team[0].current_hp = 1
    b.player_won = True; b.exit_battle(); frames(1); _play(g.current_state, 300)
check(len(story.player_team) == 4 and story.player_team[0].current_hp == 1 and _R.pike_room(g, "pike") == 2,
      f"after it: your team back, not healed, room 3 next ({story.player_team[0].current_hp}, room {_R.pike_room(g, 'pike')})")
_rows, cur = _walk_in(2)   # (the right path: a wild Pokemon)
check(type(cur).__name__ == "WildBattleState" and cur.no_catch and cur.battle_options.get("no_bag") and len(story.player_team) == 3
      and _R.pike_room(g, "pike") == 3 and cur.opponent_pokemon.id in (336, 350, 356),
      f"the right path: a wild Pokemon you can't catch, the room already counted ({type(cur).__name__}, {getattr(cur, 'opponent_pokemon', None) and cur.opponent_pokemon.display_name})")
if type(cur).__name__ == "WildBattleState":
    cur.on_flee_complete(); frames(1)
check(len(story.player_team) == 4, "ran away: your whole team back")
_R.pike_doors = _pd0
_pd = [_R.pike_doors(g) for _ in range(40)]
check(all(len(d[0]) == 3 and d[0][d[1]] in dict(_R.PIKE_HINTS)[d[2]] and all(e not in dict(_R.PIKE_HINTS)[d[2]] for j, e in enumerate(d[0]) if j != d[1]) for d in _pd),
      "the lady's hint fits her path, and the other two can't be either of its events")
for p in _R.three(g):
    p.heal_full()
check(not any(_R.pike_doors(g)[0].count(k) for _ in range(30) for k in ("heal_some", "heal_all")),
      "no healing rooms when your three are all fully healed")
_st = _R.pike_status(g, "pike")
check(sum(1 for p in _R.three(g) if p.status) <= 1 and _st[0].startswith("Gentleman:"),
      f"the Gentleman's Timid Pokemon: a status on one of your three in the first passes ({_st})")
for _r in range(_R.PIKE_ROOMS * 2 + 3):   # (from room 4 of the 1st pass to the last room of the 3rd)
    story.story_flags["frontier_pike_pending"] = "single"
    _fr.after_battle(g, "pike", True)
_ti = _fr.next_trainer(g, "pike")
check(_fr.wins(g, "pike") == 2 and _fr.brain_next(g, "pike") and _ti["name"] == "Pike Queen Lucy" and _ti["team"] == [336, 213, 350]
      and _ti["held"] == ["QUICK_CLAW", "CHESTO_BERRY", "LEFTOVERS"] and _ti["team_moves"][1] == ["TOXIC", "SANDSTORM", "PROTECT", "REST"],
      f"two passes in a row: Lucy in the last room, her Emerald team ({_ti['name']}, {_ti['team']})")
story.story_flags["frontier_pike_pending"] = "brain"
_won = _fr.after_battle(g, "pike", True)
check(story.story_flags.get("frontier_pike_silver") and _fr.goal(g, "pike") == 10 and _R.pike_room(g, "pike") == 0 and _fr.wins(g, "pike") == 0,
      f"Lucy beaten: the Silver Luck Symbol, ten passes for the Gold ({_won})")
story.player_team = _own_team
print(f"##### {len(fails)} failures")
for m in fails:
    print("   FAIL " + m)
