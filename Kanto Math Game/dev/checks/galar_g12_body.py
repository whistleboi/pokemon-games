# Galar canon gaps, G12 batch 1 (12-15, ROADMAP_GALAR "Canon gaps"): Dynamax Level 0-10 (+50% HP, +5% a level, saved),
# Dynamax Candy (the Bag; won Max Raids), trainers' Pokemon at Level 10, Honey's Max Soup at the Master Dojo (gives or
# takes the Gigantamax Factor; Urshifu's takes Max Honey). Batch 2: the Dynamax Crystals (Mystery Gift, the Watchtower
# Lair), Max Mushrooms regrowing, the rival's / Mustard's Dynamax, the Summary's Dynamax Level bar. Lean: a fresh
# Shield game, no save.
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

print("5) the Dynamax Crystals")
import datetime
from types import SimpleNamespace
from src.states.overworld.route_encounters import RouteEncounters
day = [datetime.date(2026, 12, 15)]
gdx.TODAY = lambda: day[0]
story.inventory["DYNAMAX_BAND"] = 1
check(gdx.gift_rows(story) == [], "no Mystery Gift before you're Champion")
F["beat_galar_champion"] = True
check(gdx.gift_rows(story) != [], "the Rotomi's MYSTERY GIFT row once you are")
gdx.gift(story)
check(story.inventory.get("DYNAMAX_CRYSTAL_AND458") == 1, "the first gift: \u2605And458")
check("already" in gdx.gift(story)[0] and not story.inventory.get("DYNAMAX_CRYSTAL_AND15"), "one a day")
day[0] = datetime.date(2026, 12, 16)
gdx.gift(story)
check(story.inventory.get("DYNAMAX_CRYSTAL_AND15") == 1, "the next day: \u2605And15")
story.current_area_key = "MOTOSTOKE"
check(not gdx.use_crystal(g, "AND458")[0] and not gdx.crystal_raid(story), "not away from the Watchtower Lair")
story.current_area_key = "WILD_AREA"
from src.states.systems.bag import BagState
bag = BagState(g, g.current_state); g.change_state(bag)
story.inventory["DYNAMAX_CRYSTAL_SGR6913"] = 1
bag._use_field_item("DYNAMAX_CRYSTAL_SGR6913"); settle(3)
check(gdx.crystal_raid(story) == (5, "842-gmax"), f"the Bag's crystal at the Lair: G-Max Appletun on Shield ({gdx.crystal_raid(story)})")
_rs = SimpleNamespace(game=g, area_data=g.loader.area_data["STORY_PROGRESSION"]["WILD_AREA"], _raid_next=None,
                      _roll_raid_star=lambda *a: 1)
check(RouteEncounters.roll_raid(_rs) == (5, "842-gmax"), "the den's next raid is the crystal's")
gdx.crystal_done(story)
check(RouteEncounters.roll_raid(_rs) != (5, "842-gmax"), "caught: the den is its own again")
gdx.use_crystal(g, "AND458")
day[0] = datetime.date(2026, 12, 17)
check(gdx.crystal_raid(story) is None, "until midnight")
check(g.assets.get_item_image("DYNAMAX_CRYSTAL_AND458") is not None and g.assets.get_item_image("DYNAMAX_CANDY") is not None,
      "Shield's own icons for the crystals and the Candy")

print("6) Max Mushrooms regrow")
story.inventory["MAX_MUSHROOMS"] = 0
F.pop("gl_ioa_mushrooms", None)
from src.world import galar_curry as _gc
_mix, _gc.raid_gigantamix = _gc.raid_gigantamix, lambda story: []   # (12-21: a raid's now-and-then Gigantamix, G15, is not counted here)
check(gdx.raid_won(story) == [] and not story.inventory.get("MAX_MUSHROOMS"), "not before Mustard's trial")
F["gl_ioa_mushrooms"] = True
_got = [gdx.raid_won(story) for _ in range(3)]
check(_got[0] == [] and _got[1] == [] and _got[2] and story.inventory["MAX_MUSHROOMS"] == 1, "every third raid: a Max Mushroom")
_gc.raid_gigantamix = _mix

print("7) Isle trainers who Dynamax")
_court = _tm["ISLE_OF_ARMOR"]["rooms"]["court"]
_bs = [c["event"]["battle"] for o in _court["people"] for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and isinstance(c.get("event"), dict) and isinstance(c["event"].get("battle"), dict)]
_r3 = [x for x in _bs if x.get("name") in ("Klara", "Avery")]
_mu = [x for x in _bs if x.get("name") == "Mustard"]
check(_r3 and all((x.get("battle_options") or {}).get("foe_dynamax_slot") == 3 and x["team"][3] == 2023 for x in _r3),
      f"the rival's trial 3: Galarian Slowbro Dynamaxes ({len(_r3)} battles)")
check(len(_mu) == 2 and all((x.get("battle_options") or {}).get("foe_dynamax_slot") == 5 and x["team"][5] in (8004, 8005) for x in _mu),
      "Mustard's last battle: Urshifu Gigantamaxes")
check(dynamax.species(mk(8005, 75)) == dynamax.URSHIFU, "his Urshifu counts as Urshifu (the G-Max Factor)")

print("8) the Summary's Dynamax Level")
from src.states.systems.summary import PokemonDetailState as SummaryState
q = mk(6); q.dynamax_level = 7
story.player_team = [q]
s = SummaryState(g, q, g.current_state)
g.change_state(s); s.show_tab("INFO"); s.update(); s.draw()
pygame.image.save(g.screen, "dev/checks/out/galar_g12_summary.png")
check(True, "drawn (dev/checks/out/galar_g12_summary.png)")

print(f"##### {len(fails)} failures")
