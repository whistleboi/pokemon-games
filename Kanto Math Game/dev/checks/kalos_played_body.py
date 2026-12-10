# Kalos's battles played as a player would (11-30, Region Checklist "Battles fought turn by turn in a check"; Kanto's
# kanto_played / Johto's johto_played made Kalos's): every battle here is fought turn by turn - each turn the first move
# and the right answer to the sum (kanto_maps' _fight) - not won by setting the result:
#   1. the eight Gym Leaders, each from their Gym's lobby: X's team, then the badge
#   2. the Elite Four and Diantha in a row (the League's lobby), then the title
#   3. a story trainer on a walked map (Kiloude's rival), a double battle (the Battle Maison's doubles) and a wild battle
#   4. Jordan's own Kalos saves (slots 5 and 11 of the main folder: copies, read only - saves stay out of git): Continue
#      lands on the walked map, and every Kalos place each had visited is still reachable through today's gates
#   bash dev/checks/run.sh kalos_played
import json
import pygame
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.states.overworld.gym_lobby import GymLobbyState
from src.pokemon.data import Pokemon

_km = open("dev/checks/kanto_maps_body.py", encoding="utf-8").read()
exec(_km[_km.index("def _fight(b, n=8000):"):_km.index("# ---- the Hall of Fame")])   # (a battle fought as a player would)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
story.enter_region("KALOS")
flags.update({"received_starter_kalos": True, "kalos_version": "X", "move_offer_kalos": True, "starter_kalos": 650})
AREAS = g.loader.area_data["STORY_PROGRESSION"]


def ace(pid=150):
    a = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
    a.level = 100
    a.moves = ["ICE-BEAM", "PSYCHIC", "THUNDERBOLT", "FLAMETHROWER"]   # (Ice first: nothing is immune to it)
    if hasattr(a, "recalculate_stats"):
        a.recalculate_stats()
    a.heal_full()
    return a


def team():
    story.player_team = [ace(), ace(), ace()]


def play(start):
    """From a battle's start (its intro, or the battle): fight it turn by turn. Returns (who, [(species, level)], asked, won)."""
    cur = start
    b = getattr(cur, "next_state", None) or cur
    if g.current_state is not b:
        g.change_state(b)
    who = getattr(b, "trainer_name", None) or getattr(b, "trainer_class", "wild")
    foes = [(int(p.id), int(p.level)) for p in (getattr(b, "opponent_team", None) or [getattr(b, "opponent_pokemon", None)]) if p]
    asked = 0
    for _round in range(8):
        asked += _fight(b)
        st = g.current_state
        if type(st).__name__ == "PokemonPartyMenuState" and getattr(st, "context", None) == "forced_switch":
            _out = [p for p in (getattr(b, "p_slots", None) or [getattr(b, "player_pokemon", None)]) if p]   # (a double battle: both out)
            nxt = next((i for i, p in enumerate(story.player_team) if p and p.current_hp > 0 and not any(p is o for o in _out)), None)   # (Checks 12-02: a double's faint picked the one still out - refused, the battle stalled)
            if nxt is None:
                break
            st.on_select(nxt)
            if g.current_state is not b:
                g.change_state(b)
            continue
        break
    if g.current_state is b and getattr(b, "player_won", False) and hasattr(b, "catch_no"):
        b.catch_no()   # (a wild one beaten: "Catch it?" - NO, as a player passing it by)
        for _ in range(200):
            if g.current_state is not b:
                break
            if b.dialogue_box.visible:
                b.dialogue_box.is_finished = True
                b.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            b.update()
    won = bool(getattr(b, "player_won", False)) and g.current_state is not b
    return who, foes, asked, won


def lobby_battle(area, progress):
    story.current_area_key = area
    flags[f"gym_progress_{area}"] = progress
    from src.states.overworld import gym_lobby as _gl
    flags[_gl.minigames.done_flag(area)] = True   # (the Gym's own game, won: the Leader's battle is next - our part is the battle)
    g.transitioning = False
    lobby = GymLobbyState(g)
    lobby.challenge_gym()
    return g.current_state


print("1) the eight Gym Leaders, turn by turn")
GYMS = ["SANTALUNE_CITY", "CYLLAGE_CITY", "SHALOUR_CITY", "COUMARINE_CITY", "LUMIOSE_CENTRICO", "LAVERRE_CITY", "ANISTAR_CITY", "SNOWBELLE_CITY"]
for area in GYMS:
    team()
    gym = AREAS[area]["gym"]
    ld = gym["leader"]
    before = list(story.badges.get("KALOS", []))
    who, foes, asked, won = play(lobby_battle(area, len(gym.get("trainers") or [])))
    got = [b for b in story.badges.get("KALOS", []) if b not in before]
    check(won and asked >= len(ld["team"]) and sorted(s for s, _l in foes) == sorted(ld["team"]) and ld.get("badge_reward") in got,
          f"{ld['name']}: X's {ld['team']} fought over {asked} turns, the {ld.get('badge_reward')} Badge ({foes})")

print("2) the Elite Four and Diantha, in a row")
flags.update({"beat_kalos_champion": False})
LEAGUE = AREAS["KALOS_POKEMON_LEAGUE"]["gym"]
members = LEAGUE["trainers"] + [LEAGUE["leader"]]
team()
rows = []
for i, m in enumerate(members):
    for p in story.player_team:
        p.heal_full()
    rows.append(play(lobby_battle("KALOS_POKEMON_LEAGUE", i)))
check(all(r[3] and r[2] >= 1 for r in rows) and [sorted(s for s, _l in r[1]) for r in rows] == [sorted(m["team"]) for m in members],
      f"all five fought turn by turn with X's teams ({[(r[0], r[2]) for r in rows]})")
check(story.is_region_champion("KALOS") or flags.get("beat_kalos_champion"), "Diantha beaten: Kalos's Champion")

print("3) a story trainer, a double battle, a wild battle")
team()
flags.update({"beat_kalos_champion": True, "xy_home_champion": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def near(area, room, text):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and c.get("text") == text for c in (o if isinstance(o, list) else [o])):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


st = town("KILOUDE_CITY", (39, 4), face=(0, -1))
talk(st, "Rival")
cur = until(("TrainerIntroState", "TrainerBattleState"), 1500)
who, foes, asked, won = play(cur)
check(won and flags.get("xy_kiloude_rival_battled") and len(foes) == 6, f"Kiloude's rival on the walked map: six Pokemon over {asked} turns ({foes})")
story.player_team = [ace() for _ in range(4)]   # (Checks 12-02: the Maison's four foes are Lv 100 too - three of mine lost now and then side by side; four (the most it takes in: six never got to the battle room), two on the bench)
import random   # noqa: E402
random.seed(int(os.environ.get("KP_SEED", "5")))   # (Checks 12-07: the Maison's foes and every roll the same each run - four Lv 100s a side lost now and
                                                  #  then to the dice (hub's JOBS=6 run); KP_SEED= another seed to try)
st = town("KILOUDE_CITY", near("KILOUDE_CITY", "maison_hall", "Receptionist: doubles"), room="maison_hall")
talk(st, "Receptionist: doubles")
settle(200)
cur = until(("TrainerIntroState", "TrainerBattleState", "DoubleBattleState"), 1500)
b = getattr(cur, "next_state", None) or cur
dbl = type(b).__name__ == "DoubleBattleState"
who, foes, asked, won = play(cur)
from src.world import frontier as _fr   # noqa: E402
check(dbl and won and _fr.wins(g, "kmaison2") >= 1,
      f"the Battle Maison's double battle, two foes at once, over {asked} turns ({foes}; double {dbl}, won {won}, "
      f"Maison wins {_fr.wins(g, 'kmaison2')}, ended in {type(g.current_state).__name__} {getattr(b, 'phase', '')}, mine {[p.current_hp for p in story.player_team]})")
team()
from src.states.battle import WildBattleState   # noqa: E402
story.current_area_key = "KALOS_ROUTE_2"
w = WildBattleState(g, mk(661), "KALOS_ROUTE_2")
who, foes, asked, won = play(w)
fainted = int(getattr(w, "opponent_hp", 1) or 0) <= 0
check(asked >= 1 and fainted and g.current_state is not w,
      f"a wild Fletchling on Route 2: fainted over {asked} turn(s), back on the route ({type(g.current_state).__name__})")

print("4) Jordan's old Kalos saves (copies of the main folder's slots 5 and 11)")
import copy, os   # noqa: E401,E402
_main = (os.path.normpath(os.path.join(os.getcwd(), "..", "..", "..", "..", "Kanto Math Game")) if ".claude" in os.getcwd() else os.getcwd())
_new_game, _story0 = copy.deepcopy(g.data.data), g.story_manager
MAP_STATES = ("WalkTownState", "CityState", "DungeonState", "PlayState", "LiveDungeonState")
_tmj = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
for _slot in (5, 11):
    _p = os.path.join(_main, "game_data_%d.json" % _slot)
    if not os.path.exists(_p):
        print(f"   --   not found: {_p}")
        continue
    g.data.data = copy.deepcopy(json.load(open(_p, encoding="utf-8")))
    try:
        ok = g.load_game_data()
        story = g.story_manager
        settle(300)
        st = g.current_state
        if type(st).__name__ == "KalosVersionState":   # (a save from before the X / Y pick: Continue asks for it first)
            st.choose("X")
            for _ in range(400):
                if type(g.current_state).__name__ != "KalosVersionState":
                    break
                cur = g.current_state
                if getattr(getattr(cur, "dialogue_box", None), "visible", False):
                    cur.dialogue_box.advance()
                cur.update(); cur.draw()
            settle(300)
            st = g.current_state
        here = story.current_area_key
        check(ok and type(st).__name__ in MAP_STATES and story.player_team,
              f"slot {_slot}: Continue lands on the walked map ({here}, {type(st).__name__}, {len(story.player_team)} in the party, "
              f"Kalos badges {story.badges.get('KALOS')})")
        exec(open("dev/checks/reach_lib.py", encoding="utf-8").read())
        _keys = {k for k, v in AREAS.items() if str(v.get("region", "")).upper() == "KALOS" and k in _tmj}
        _had = {k[8:] for k, v in story.story_flags.items() if k.startswith("visited_") and v and k[8:] in _keys}
        _seen, _gyms = reach(here)
        _lost = sorted(_had - set(_seen))
        check(_had and not _lost, f"slot {_slot}: every Kalos place it had been to is still reachable from {here} ({len(_had)} visited; cut off: {_lost})")
    except Exception as ex:
        import traceback
        check(False, f"slot {_slot}: loading it crashed: {type(ex).__name__}: {ex} @ {traceback.extract_tb(ex.__traceback__)[-1].lineno}")
g.data.data = _new_game
g.story_manager = story = _story0

print("hidden items (X's own 151, xhidden.py): found on the walked maps")
_tm2 = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def _beside(m, spot):
    """An open tile beside a hidden spot and the step from it onto the spot."""
    x, y = spot
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        a, b = x + dx, y + dy
        if 0 <= b < len(m["art"]) and 0 <= a < len(m["art"][b]) and m["art"][b][a] in '."':
            return (a, b), (-dx, -dy)
    return None, None


for _area, _walk in (("SANTALUNE_CITY", "town"), ("KALOS_ROUTE_13", "route")):
    _m = _tm2[_area]
    _k, _item = next(iter(_m["hidden"].items()))
    _spot = tuple(map(int, _k.split(",")))
    _from, (_dx, _dy) = _beside(_m, _spot)
    _had = story.inventory.get(_item, 0)
    _st = town(_area, _from, face=(_dx, _dy)) if _walk == "town" else walked(_area, _from)
    go(_dx, _dy)
    settle(120)
    check(story.inventory.get(_item, 0) == _had + 1,
          f"{_area}: X's hidden {_item} at {_spot}, found by stepping onto it ({_had} -> {story.inventory.get(_item, 0)})")
    _again = story.inventory.get(_item, 0)
    _st = town(_area, _from, face=(_dx, _dy)) if _walk == "town" else walked(_area, _from)
    go(_dx, _dy)
    settle(120)
    check(story.inventory.get(_item, 0) == _again, f"{_area}: found once only")

print("6) Hyperspace Lumiose walked, and the post-game Mythicals (Jordan 12-01)")
_tm = _tm2.get("maps", _tm2)
story.badges.setdefault("KALOS", [])
if "VOLTAGE" not in story.badges["KALOS"]:
    story.badges["KALOS"].append("VOLTAGE")
st = town("LUMIOSE_SOUTH_WEST", near("LUMIOSE_SOUTH_WEST", None, "Hyperspace portal"))
talk(st, "Hyperspace portal")
cur = until(("WalkTownState", "CityState"), 1500)
settle(200)
check(story.current_area_key == "HYPERSPACE_LUMIOSE" and type(g.current_state).__name__ in ("WalkTownState", "CityState"),
      f"South Boulevard West's portal: walked into the Hyperspace hub ({story.current_area_key})")
from src.world import donuts as _dn   # noqa: E402
story.story_flags.pop(_dn.FLAG, None)
st = town("HYPERSPACE_LUMIOSE", near("HYPERSPACE_LUMIOSE", None, "Rift 1"))
talk(st, "Rift 1")
settle(60)
check(story.current_area_key == "HYPERSPACE_LUMIOSE", "a rift stays shut without a donut")
story.story_flags[_dn.FLAG] = _dn.bake(["PECHA_BERRY", "PECHA_BERRY", "PECHA_BERRY"])
talk(g.current_state, "Rift 1")
cur = until(("HyperspaceState",), 1500)
check(type(cur).__name__ == "HyperspaceState" and story.current_area_key == "HYPERSPACE_LUMIOSE_SOUTH_WEST"
      and (story.story_flags.get(_dn.RUN) or {}).get("theme") == "HYPERSPACE_VERDANT",
      f"a sweet donut opens Rift 1: the Verdant Rift laid over Hyperspace Lumiose ({type(cur).__name__}, {story.current_area_key})")
_c = (story.story_flags.get(_dn.RUN) or {}).get("core")
if _c:   # (12-01: the rift core - step beside it and the rift's cleared, the prize given, back to the hub)
    _had = story.inventory.get("PINAP_BERRY", 0)
    story.current_area_key = _c[0]
    g.dungeon_state = None
    _cs = PlayState(g); g.change_state(_cs); settle(10)
    _cs.run.player = (_c[1], _c[2] + 1) if _cs.run.floor.walkable(_c[1], _c[2] + 1) else (_c[1], _c[2])
    _cs.anim = 0
    _cs.update(); settle(5)
    check(story.inventory.get("PINAP_BERRY", 0) > _had and not story.story_flags.get(_dn.RUN),
          f"the rift core in {_c[0]}: reached, the prize (star berries), the visit over")
else:
    check(False, "the run has a core")
story.story_flags["beat_kalos_champion"] = True
for _area, _who, _pid in (("REFLECTION_CAVE", "Diancie", 719), ("PARFUM_PALACE", "Hoopa", 720), ("KALOS_ROUTE_18", "Volcanion", 721)):
    team()
    st = town(_area, near(_area, None, _who))
    talk(st, _who)
    cur = until(("WildBattleState",), 1500)
    foe = getattr(cur, "opponent_pokemon", None)
    check(type(cur).__name__ == "WildBattleState" and getattr(foe, "id", None) == _pid and getattr(cur, "victory_flag", None) == "xy_" + _who.lower(),
          f"{_area}: {_who} waits for the Champion, a battle you can catch it in ({type(cur).__name__}, {getattr(foe, 'id', None)})")

print(f"##### {len(fails)} failures")
