# Alola's battles played as a player would (12-01, Region Checklist "Battles fought turn by turn in a check" and "League
# rematch played in a check"; Kalos's kalos_played made Alola's): every battle here is fought turn by turn - each turn
# the first move and the right answer to the sum (kanto_maps' _fight) - not won by setting the result. Alola has no Gym
# lobbies: its battles are the walked maps' own events, started as the map starts them (common._start_event_battle):
#   1. the four kahunas' grand trials (Hala, Olivia, Nanu, Hapu), their game's teams
#   2. every story Totem (Gumshoos / Raticate, Araquanid, Marowak, Lurantis, Togedemaru, Mimikyu, Kommo-o, Ribombee) and
#      Ultra Necrozma - aura and allies as the engine plays them
#   3. the Elite Four and Hau in a row, then their title-defense rematches (Lv. 66) and a challenger
#   4. a double battle (Aether's Lab B pair) and a wild battle
# (Old saves: Jordan has no Alola saves in the main folder - nothing to load; the checklist cell is n/a.)
#   bash dev/checks/run.sh alola_played
import json
import pygame
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.states.overworld import common as _cm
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
story.starting_region = "ALOLA"
story.enter_region("ALOLA")
flags.update({"received_starter_alola": True, "starter_alola": 722})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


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
    for _ in range(1500 if getattr(b, "is_many", False) else 0):   # (gap G9: an S.O.S. battle plays on to its end, offering
        if g.current_state is not b or b.phase == "MENU":                #  the catch as each one falls - LET IT GO)
            break
        if b.phase == "CATCH_OFFER":
            b.skip_offered()
        elif b.dialogue_box.visible:
            for _k in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                _l = g.ui_manager.unconsumed([pygame.event.Event(_k, button=1, pos=b.dialogue_box.rect.center)])
                if _l:
                    b.handle_events(_l)
        b.update()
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


def _battles(o):
    if isinstance(o, dict):
        if isinstance(o.get("battle"), dict) and o.get("flag"):
            yield o["flag"], o["battle"]
        for v in o.values():
            yield from _battles(v)
    elif isinstance(o, list):
        for v in o:
            yield from _battles(v)


def find(area, flag, name=None):
    return next(b for f, b in _battles(_tm[area]) if f == flag and (name is None or b.get("name") == name))


def fight(area, flag, battle):
    team()
    story.current_area_key = area
    g.transitioning = False
    return play(_cm._start_event_battle(g, area, dict(battle), flag + "_check"))


from src.world import story_events as _se   # noqa: E402
print("1) the four kahunas' grand trials")
KAHUNAS = [("IKI_TOWN", "al_grand_trial", _se.get("al_hala_trial")["battle"]),
           ("RUINS_OF_LIFE", "al_olivia_trial", find("RUINS_OF_LIFE", "al_olivia_trial")),
           ("MALIE_CITY", "al_nanu_grand_trial", find("MALIE_CITY", "al_nanu_grand_trial")),
           ("EXEGGUTOR_ISLAND", "al_hapu_grand", find("EXEGGUTOR_ISLAND", "al_hapu_grand"))]
for area, flag, b in KAHUNAS:
    who, foes, asked, won = fight(area, flag, b)
    check(won and asked >= len(b["team"]) and sorted(s for s, _l in foes) == sorted(b["team"]),
          f"{b['name']}: {b['team']} fought over {asked} turns ({foes})")

print("2) every story Totem, and Ultra Necrozma")
TOTEMS = [("VERDANT_CAVERN", "al_ilima_trial", None), ("BROOKLET_HILL", "al_lana_trial", None),
          ("WELA_VOLCANO_PARK", "al_kiawe_trial", None), ("LUSH_JUNGLE", "al_mallow_trial", None),
          ("MOUNT_HOKULANI", "al_sophocles_trial", None), ("THRIFTY_MEGAMART", "al_acerola_trial", None),
          ("VAST_PONI_CANYON", "al_kommoo_trial", None), ("SEAFOLK_VILLAGE", "al_mina_trial", None),
          ("MEGALO_TOWER", "al_ultra_necrozma", None)]
for area, flag, name in TOTEMS:
    b = find(area, flag, name)
    who, foes, asked, won = fight(area, flag, b)
    allies = [b["totem"].get(k, {}).get("id") for k in ("ally", "ally2") if b["totem"].get(k)]
    check(won and asked >= 1 and foes and foes[0][0] == b["team"][0],
          f"{b['name']} Lv. {b['levels'][0]}: fought over {asked} turns (allies it may call: {allies}; met {foes})")

print("3) the Elite Four and Hau in a row, then the title defenses")
team()
rows = []
for nm in ("molayne", "olivia", "acerola", "kahili"):
    b = find("ALOLA_POKEMON_LEAGUE", "al_e4_" + nm)
    for p in story.player_team:
        p.heal_full()
    rows.append((b, fight("ALOLA_POKEMON_LEAGUE", "al_e4_" + nm, b)))
hb = find("ALOLA_POKEMON_LEAGUE", "beat_alola_champion")
rows.append((hb, fight("ALOLA_POKEMON_LEAGUE", "beat_alola_champion", hb)))
check(all(r[3] and r[2] >= len(b["team"]) and sorted(s for s, _l in r[1]) == sorted(b["team"]) for b, r in rows),
      f"the Elite Four and Hau, each team fought turn by turn ({[(b['name'], r[2]) for b, r in rows]})")
flags["beat_alola_champion"] = True
re = []
for nm in ("molayne", "olivia", "acerola", "kahili"):
    b = find("ALOLA_POKEMON_LEAGUE", "al_e4r_" + nm)
    re.append((b, fight("ALOLA_POKEMON_LEAGUE", "al_e4r_" + nm, b)))
check(all(r[3] and min(l for _s, l in r[1]) >= 66 for b, r in re), f"the Elite Four's rematch teams at Lv. 66+, beaten ({[(b['name'], r[1][:1]) for b, r in re]})")
from src.world import alola_title as _at   # noqa: E402
ch = _at.challenger(story)
cb = ch.get("battle") if isinstance(ch, dict) and "battle" in ch else ch
if isinstance(cb, dict) and cb.get("team"):
    r = fight("ALOLA_POKEMON_LEAGUE", "al_title_check", cb)
    check(r[3] and r[2] >= 1, f"a title defense: {cb.get('name')} fought over {r[2]} turns ({r[1]})")
else:
    check(False, f"a title defense's challenger ({type(ch).__name__}: {str(ch)[:80]})")

print("4) a double battle and a wild battle")
db = find("AETHER_PARADISE", "al_a2_labb")
team()
story.current_area_key = "AETHER_PARADISE"
cur = _cm._start_event_battle(g, "AETHER_PARADISE", dict(db), "al_a2_labb_check")
bb = getattr(cur, "next_state", None) or cur
dbl = type(bb).__name__ == "DoubleBattleState"
who, foes, asked, won = play(cur)
check(dbl and won and asked >= 1, f"Aether's Lab B pair: a double battle ({type(bb).__name__}), over {asked} turns ({foes})")
team()
from src.states.battle import WildBattleState   # noqa: E402
story.current_area_key = "ALOLA_ROUTE_1"
w = WildBattleState(g, mk(734), "ALOLA_ROUTE_1")
who, foes, asked, won = play(w)
check(asked >= 1 and (int(getattr(w, "opponent_hp", 1) or 0) <= 0 or not w.battlers("opponent")) and g.current_state is not w,
      f"a wild Yungoos on Route 1: fainted over {asked} turn(s) ({type(g.current_state).__name__})")
print(f"\n##### {len(fails)} failures")
