# Hisui's battles played as a player would (12-02, Region Checklist "Battles fought turn by turn in a check"; Kalos's
# kalos_played made this): each battle fought turn by turn - each turn the first move and the right answer to the sum
# (kanto_maps' _fight) - not won by setting the result:
#   1. the story's trainers from the walked maps' own battle data: Irida (Grandtree Arena), Gaeric (a double), Sabi (a
#      double, three Pokemon), Volo at the temple (six)
#   2. a Noble walked up to on its map (Ursaluna at Ursa's Ring): fought down, calmed
#   3. a wild Hisui Pokemon on its route
#   bash dev/checks/run.sh hisui_played
import json
import pygame
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.pokemon.data import Pokemon

_km = open("dev/checks/kanto_maps_body.py", encoding="utf-8").read()
exec(_km[_km.index("def _fight(b, n=8000):"):_km.index("# ---- the Hall of Fame")])   # (a battle fought as a player would)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "HISUI"
story.enter_region("HISUI")
flags.update({"received_starter_hisui": True, "hi_joined": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_sp = g.loader.area_data["STORY_PROGRESSION"]
OPEN_T = set('.",s')


def ace(pid=150):
    a = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
    a.level = 100
    a.moves = ["ICE-BEAM", "PSYCHIC", "THUNDERBOLT", "FLAMETHROWER"]
    if hasattr(a, "recalculate_stats"):
        a.recalculate_stats()
    a.heal_full()
    return a


def team():
    story.player_team = [ace(), ace(), ace()]


def play(start):
    """From a battle's start: fight it turn by turn. Returns (who, [(species, level)], asked, won)."""
    cur = start
    b = getattr(cur, "next_state", None) or cur
    if g.current_state is not b:
        g.change_state(b)
    who = getattr(b, "trainer_name", None) or getattr(b, "trainer_class", "wild")
    foes = [(int(p.id), int(p.level)) for p in (getattr(b, "opponent_team", None) or [getattr(b, "opponent_pokemon", None)]) if p]
    asked = 0
    for _round in range(10):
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
        b.catch_no()
        for _ in range(200):
            if g.current_state is not b:
                break
            if b.dialogue_box.visible:
                b.dialogue_box.is_finished = True
                b.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            b.update()
    won = bool(getattr(b, "player_won", False)) and g.current_state is not b
    return who, foes, asked, won


def battle_of(key, name, room=None):
    m = _tm[key]["rooms"][room] if room else _tm[key]
    return next(c["event"]["battle"] for o in m["people"] for c in (o if isinstance(o, list) else [o])
                if c.get("text") == name and ((c.get("event") or {}).get("battle")))


def start(key, b):
    from src.states.overworld.common import _start_event_battle
    story.current_area_key = key
    t_info = dict(b, _intro_lines=["..."])
    st = _start_event_battle(g, key, t_info, None)
    g.change_state(st)
    settle(5)
    return g.current_state


print("1) the story's trainers, from the walked maps' own battle data")
for key, name, room in (("GRANDTREE_ARENA", "Irida", None), ("AVALUGGS_LEGACY", "Warden Gaeric", None),
                        ("SNOWPOINT_TEMPLE_TOP", "Warden Sabi", None)):
    team()
    b = battle_of(key, name, room)
    cur = start(key, b)
    bb = getattr(cur, "next_state", None) or cur
    dbl = type(bb).__name__ == "DoubleBattleState"
    who, foes, asked, won = play(cur)
    check(won and asked >= 1 and [s for s, _ in foes] == [int(x) for x in b["team"]] and (dbl == bool(b.get("double"))),
          f"{name} ({key}): {foes} fought over {asked} turns{' - a double battle' if dbl else ''}")
team()
vb = next(c["event"]["battle"] for o in _tm["TEMPLE_OF_SINNOH_SKY"]["people"] for c in (o if isinstance(o, list) else [o])
          if c.get("text") == "Volo" and (c.get("event") or {}).get("battle") and len(c["event"]["battle"]["team"]) == 6)
story.player_team = [ace(), ace(), ace(), ace(), ace(), ace()]
who, foes, asked, won = play(start("TEMPLE_OF_SINNOH_SKY", vb))
check(won and len(foes) == 6, f"Volo at the temple: six Pokemon over {asked} turns ({foes})")

print("2) a Noble walked up to on its map, fought down")
team()
flags.update({"hi_calaba_task": True})
bx, by = _tm["URSAS_RING"]["boss_spot"]
_art = _tm["URSAS_RING"]["art"]
nx, ny = next((bx + dx, by + dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)) if _art[by + dy][bx + dx] in OPEN_T)
walked("URSAS_RING", (nx, ny))
go(bx - nx, by - ny)
cur = until(("WildBattleState", "DodgeState"), 300)
if type(cur).__name__ == "DodgeState":   # (canon gaps G7: the Noble's opening dodge, on the arena - dodged)
    cur.dodge.press(cur.dodge.way); cur.dodge.ended -= 10 ** 4; cur.update()
    cur = until(("WildBattleState",), 300)
noble = bool(getattr(cur, "noble", None))
who, foes, asked, won = play(cur)
check(noble and won and flags.get("hi_ursaluna_calmed"), f"Calaba's Ursaluna: a Noble battle fought over {asked} turns, calmed ({foes})")

print("3) a wild Hisui Pokemon on its route")
team()
from src.states.battle import WildBattleState   # noqa: E402
story.current_area_key = "HORSESHOE_PLAINS"
mon = Pokemon(g.loader.fetch_specific(399), g.assets)
mon.level = 5
mon.current_hp = mon.get_max_hp()
w = WildBattleState(g, mon, "HORSESHOE_PLAINS")
who, foes, asked, won = play(w)
check(asked >= 1 and int(getattr(w, "opponent_hp", 1) or 0) <= 0 and g.current_state is not w,
      f"a wild Bidoof on Horseshoe Plains: fainted over {asked} turn(s), back on the map ({type(g.current_state).__name__})")

print("4) the temple after the credits: a way up and a way down (Journal lane's walk-check)")
def lift(key, name):
    return [c for o in _tm[key]["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == name]
up, down = lift("TEMPLE_OF_SINNOH", "Temple steps"), lift("TEMPLE_OF_SINNOH_SKY", "Way down")
check(up and up[0]["event"]["travel"] == "TEMPLE_STAIRWAY" and up[0]["condition"] == ["hi_credits"]
      and down and down[0]["event"]["travel"] == "TEMPLE_OF_SINNOH" and down[0]["condition"] == ["hi_credits"],
      "after the credits: the summit's guard takes you up the steps, the sky temple's brings you down")
print(f"##### {len(fails)} failures")
