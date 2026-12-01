# Kalos's battles played as a player would (11-30, Region Checklist "Battles fought turn by turn in a check"; Kanto's
# kanto_played / Johto's johto_played made Kalos's): every battle here is fought turn by turn - each turn the first move
# and the right answer to the sum (kanto_maps' _fight) - not won by setting the result:
#   1. the eight Gym Leaders, each from their Gym's lobby: X's team, then the badge
#   2. the Elite Four and Diantha in a row (the League's lobby), then the title
#   3. a story trainer on a walked map (Kiloude's rival), a double battle (the Battle Maison's doubles) and a wild battle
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
            nxt = next((i for i, p in enumerate(story.player_team) if p and p.current_hp > 0 and p is not getattr(b, "player_pokemon", None)), None)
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
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))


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
team()
st = town("KILOUDE_CITY", near("KILOUDE_CITY", "maison_hall", "Receptionist: doubles"), room="maison_hall")
talk(st, "Receptionist: doubles")
settle(200)
cur = until(("TrainerIntroState", "TrainerBattleState", "DoubleBattleState"), 1500)
b = getattr(cur, "next_state", None) or cur
dbl = type(b).__name__ == "DoubleBattleState"
who, foes, asked, won = play(cur)
from src.world import frontier as _fr   # noqa: E402
check(dbl and won and _fr.wins(g, "kmaison2") >= 1,
      f"the Battle Maison's double battle, two foes at once, over {asked} turns ({foes})")
team()
from src.states.battle import WildBattleState   # noqa: E402
story.current_area_key = "KALOS_ROUTE_2"
w = WildBattleState(g, mk(661), "KALOS_ROUTE_2")
who, foes, asked, won = play(w)
fainted = int(getattr(w, "opponent_hp", 1) or 0) <= 0
check(asked >= 1 and fainted and g.current_state is not w,
      f"a wild Fletchling on Route 2: fainted over {asked} turn(s), back on the route ({type(g.current_state).__name__})")

print(f"##### {len(fails)} failures")
