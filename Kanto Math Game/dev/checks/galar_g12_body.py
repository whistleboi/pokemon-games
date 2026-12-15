# Galar canon gaps, G12 batch 1 (12-15, ROADMAP_GALAR "Canon gaps"): Dynamax Level 0-10 (+50% HP, +5% a level, saved),
# Dynamax Candy (the Bag; won Max Raids), trainers' Pokemon at Level 10, Honey's Max Soup at the Master Dojo (gives or
# takes the Gigantamax Factor; Urshifu's takes Max Honey). Lean: a fresh Shield game, no save.
#   bash dev/checks/run.sh galar_g12
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.pokemon import dynamax
from src.world import galar_dynamax as gdx

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
F = story.story_flags
F.update({"starter_galar": 810, "galar_version": "SHIELD"})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def mk(pid, lv=50):
    from src.pokemon.data import Pokemon
    q = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=3.125)
    q.level = lv
    q.current_hp = q.get_max_hp()
    return q


print("1) Dynamax Level and HP")
p = mk(6)
base = p.get_max_hp()
check(p.dynamax_level == 0, "a new Pokemon: Dynamax Level 0")
p._dynamax = "dmax"
check(p.get_max_hp() == int(base * 1.5), f"Level 0 Dynamaxed: +50% HP ({p.get_max_hp()} / {base})")
p.dynamax_level = 10
check(p.get_max_hp() == base * 2, "Level 10: double")
p.dynamax_level = 4
check(p.get_max_hp() == int(base * 1.7) and dynamax.base_hp(p) == base, "Level 4: +70%; its own HP kept for HP-share effects")
del p._dynamax
rec = story._pokemon_record(p)
q = story._load_pokemon(rec, g.loader)
check(rec.get("dlevel") == 4 and q.dynamax_level == 4, "the Dynamax Level is saved")

print("2) Dynamax Candy")
story.player_team = [p, mk(890, 60)]
story.inventory["DYNAMAX_CANDY"] = 2
from src.states.systems.bag import BagState
bag = BagState(g, g.current_state); g.change_state(bag)
bag.on_pokemon_select_dynamax_candy(0); settle(3)
check(p.dynamax_level == 5 and story.inventory.get("DYNAMAX_CANDY") == 1, "+1 Dynamax Level, a candy used")
bag = BagState(g, g.current_state); g.change_state(bag)
bag.on_pokemon_select_dynamax_candy(1); settle(3)
check(story.inventory.get("DYNAMAX_CANDY") == 1 and story.player_team[1].dynamax_level == 0, "not for Eternatus")
p.dynamax_level = 10
check(not dynamax.can_raise(p), "not past 10")
check([dynamax.raid_candy(s) for s in (1, 3, 5)] == [1, 2, 3], "won Max Raids give Dynamax Candy by stars")

print("3) a trainer's Pokemon Dynamaxes at Level 10")
from src.states.battle import WildBattleState
foe = mk(143)
b = WildBattleState(g, foe, story.current_area_key); g.change_state(b); settle(5)
fb = foe.get_max_hp()
b.dynamax(foe)
check(foe.get_max_hp() == fb * 2, f"the foe's Dynamax: twice its HP ({foe.get_max_hp()} / {fb})")
from src.states.battle_gimmicks import end_dynamax
end_dynamax(foe)
check(foe.get_max_hp() == fb and "_dmax_lv_battle" not in foe.__dict__, "back to normal afterwards")

print("4) Honey's Max Soup")
_h = [c for t in ("ISLE_OF_ARMOR",) for m in [_tm[t]] for r in [m] + [v for v in (m.get("rooms") or {}).values() if isinstance(v, dict)]
      for o in r.get("people", []) for c in (o if isinstance(o, list) else [o])
      if isinstance(c, dict) and isinstance(c.get("event"), dict) and c["event"].get("world") == "galar_dynamax"]
check(len(_h) == 1 and "gl_ioa_soup" in _h[0].get("condition", []), "Honey in the Dojo, once the Isle's Max Soup is made")
char, pika, urs = mk(6), mk(25), mk(892, 70)
story.inventory.update({"MAX_MUSHROOMS": 7, "MAX_HONEY": 0})
check(not gdx.cook(g, pika)[0] and story.inventory["MAX_MUSHROOMS"] == 7, "not for Pikachu")
check(gdx.cook(g, char)[0] and char.gmax_factor and story.inventory["MAX_MUSHROOMS"] == 4, "Charizard gains the Factor: three Mushrooms")
check(gdx.cook(g, char)[0] and not char.gmax_factor and story.inventory["MAX_MUSHROOMS"] == 1, "and loses it with another bowl")
story.inventory["MAX_MUSHROOMS"] = 3
check(not gdx.cook(g, urs)[0] and story.inventory["MAX_MUSHROOMS"] == 3, "Urshifu's needs a Max Honey")
story.inventory["MAX_HONEY"] = 1
check(gdx.cook(g, urs)[0] and urs.gmax_factor and story.inventory["MAX_HONEY"] == 0, "with it: Urshifu can Gigantamax")

print(f"##### {len(fails)} failures")
