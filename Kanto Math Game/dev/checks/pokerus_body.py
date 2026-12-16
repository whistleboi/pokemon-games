# Pokerus and Pokemon-Amie in every region (12-13, Jordan's canon-gap cards): src/pokemon/pokerus.py; Amie from the
# MENU (src/states/systems/home_menu.py).
#   bash dev/checks/run.sh pokerus
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import random
from src.pokemon import pokerus, items as itemlib

print("1) caught 3 in 65,536 at a wild battle's start, never twice")
story.player_team = [mk(25), mk(1), mk(4), mk(7)]
check(abs(pokerus.CHANCE - 3 / 65536) < 1e-12, "the games' odds")
rng = random.Random(1)
hits = sum(1 for _ in range(400000) if rng.random() < pokerus.CHANCE)
check(5 <= hits <= 35, f"about 18 in 400,000 ({hits})")
random.seed(5); random.random(); want = random.random()
random.seed(5); random.random()
for _ in range(1000):
    pokerus.maybe_catch(g)
check(random.random() == want, "its own roller: nothing drawn from the game's random")
class _Always(random.Random):
    def random(self):
        return 0.0
story.player_team = [mk(25), mk(1), mk(4), mk(7)]   # (a fresh party: the 1000 real rolls above infect one about 1 run in 20)
mon = pokerus.maybe_catch(g, _Always(2))
check(mon is not None and pokerus.state(mon) == "INFECTED" and 1 <= mon.pokerus["days"] <= 4, f"infected for 1-4 days ({getattr(mon, 'pokerus', None)})")
mon.pokerus = pokerus.CURED
check(not pokerus.infect(mon), "cured: can't catch it again")
egg = mk(25); egg.is_egg = True
check(not pokerus.infect(egg), "an Egg can't")

print("2) spread to party neighbours after a battle")
story.player_team = [mk(25), mk(1), mk(4), mk(7)]
pokerus.infect(story.player_team[1], days=2)
got = pokerus.spread(g, _Always(3))
check({id(p) for p in got} == {id(story.player_team[0]), id(story.player_team[2])}, "to the ones on either side")
check(pokerus.state(story.player_team[3]) is None, "not the one two places away (this battle)")
src = open("src/states/battle.py", encoding="utf-8").read()
check("_pkrs.spread(self.game)" in src and "_pkrs.maybe_catch(game)" in src, "hooked: a wild battle's start, every battle's end")

print("3) cured when its days are up (party only), then still doubling")
story.player_team = [mk(25)]
p = story.player_team[0]
pokerus.infect(p, days=2)
day = p.pokerus["since"]
pokerus.tick(g, day + 1)
check(pokerus.state(p) == "INFECTED" and p.pokerus["days"] == 1, "a day on: still infected")
pokerus.tick(g, day + 2)
check(pokerus.state(p) == pokerus.CURED, "its days up: cured")

print("4) double effort points, infected or cured")
foe = 66   # (Machop: 1 Attack)
a, b, c = mk(25), mk(25), mk(25)
pokerus.infect(b, days=3); c.pokerus = pokerus.CURED
ga, gb, gc = (itemlib.gain_battle_evs(g, x, foe) for x in (a, b, c))
check(gb.get("ATTACK") == 2 * ga.get("ATTACK", 0) and gc.get("ATTACK") == gb.get("ATTACK") and ga.get("ATTACK"),
      f"{ga} -> infected {gb}, cured {gc}")
c.held_item = "MACHO_BRACE"
check(itemlib.gain_battle_evs(g, c, foe).get("ATTACK") == 4 * ga["ATTACK"], "with a Macho Brace: four times")

print("5) saved, evolves with it, on the summary, the nurse says so")
p = mk(25); pokerus.infect(p, days=3)
back = story._load_pokemon(dict(story._pokemon_record(p)), g.loader)
check(back.pokerus == p.pokerus, "saved and loaded")
q = mk(25); q.pokerus = pokerus.CURED
check(story._load_pokemon(dict(story._pokemon_record(q)), g.loader).pokerus == pokerus.CURED, "cured, saved")
import re as _re
_kept = _re.search(r'for attr in \(("level".*?)\):', open("src/states/systems/evolution_scene.py", encoding="utf-8").read(), _re.S)
check(_kept and '"pokerus"' in _kept.group(1), "evolving keeps it")
story.player_team = [p]
check(any("Pokerus" in x for x in pokerus.nurse_lines(story)), "the nurse mentions it")
story.player_team = [q]
check(not pokerus.nurse_lines(story), "not once it's cured")
from src.ui import theme
from src.states.systems import PokemonDetailState
said = []
real = theme.shadow_text
theme.shadow_text = lambda s, t, *a, **k: (said.append(str(t)), real(s, t, *a, **k))[1]
try:
    story.player_team = [p]
    sm = PokemonDetailState(g, p, g.current_state); g.change_state(sm); sm.show_tab("INFO"); sm.draw()
finally:
    theme.shadow_text = real
check("Pokerus" in said and "Infected (PKRS)" in said, "the summary's Pokerus row")

print("6) Pokemon-Amie from the MENU, in any region")
from src.states.systems import home_menu
from src.states.amie import AmieState
for region, area in (("KANTO", "KANTO_ROUTE_1"), ("PALDEA", None)):
    story.enter_region(region)
    pl = kanto(area or story.current_area_key, came=story.current_area_key)
    names = [e[0] for e in home_menu.entries_for(pl)]
    check("AMIE" in names, f"{region}: AMIE in the MENU")
    cb = dict((e[0], e[1]) for e in home_menu.entries_for(pl))["AMIE"]
    cb()
    check(isinstance(g.current_state, AmieState), f"{region}: it opens Pokemon-Amie")
story.player_team = []
check("AMIE" not in [e[0] for e in home_menu.entries_for(pl)], "no Pokemon: no AMIE")
story.enter_region("KANTO")

print(f"##### {fails} failures")
