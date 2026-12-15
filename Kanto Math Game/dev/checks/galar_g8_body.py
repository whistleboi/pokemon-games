# Galar canon gaps, G8 (12-15, ROADMAP_GALAR "Canon gaps"): Alcremie - the seven Sweets, Milcery's spin (Bulbapedia's rule:
# the hour, the direction, the length), its 63 looks (FORM_MAP 8101-8162, Everlasting X's art), Hammerlocke's Strawberry
# Sweet back, and the three Battle Cafes' daily battles with their prizes. Lean: a fresh Shield game, no save.
#   bash dev/checks/run.sh galar_g8
import json
import os
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import galar_sweets as gs
from src.pokemon.data import Pokemon
from src.pokemon import items as itemlib

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
flags = story.story_flags
flags.update({"starter_galar": 810, "galar_version": "SHIELD"})
inv = story.inventory
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def mon(pid, lv=30, form="normal"):
    p = Pokemon(g.loader.fetch_specific(pid, form=form), g.assets, size_mult=3.125)
    p.level = lv
    return p


def people(m):
    ns = sorted((y, x) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N")
    return [((x, y), c) for (y, x), o in zip(ns, m["people"]) for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


print("1) the spin rule")
_rule = [(12, True, 3, "VANILLA_CREAM"), (12, False, 3, "RUBY_CREAM"), (22, True, 3, "MATCHA_CREAM"),
         (22, False, 8, "MINT_CREAM"), (22, True, 8, "LEMON_CREAM"), (22, False, 3, "SALTED_CREAM"),
         (12, False, 8, "RUBY_SWIRL"), (12, True, 8, "CARAMEL_SWIRL"), (19, True, 12, "RAINBOW_SWIRL"),
         (19, False, 12, "RAINBOW_SWIRL"), (19, True, 3, "MATCHA_CREAM"), (6, True, 3, "VANILLA_CREAM"), (5, True, 3, "MATCHA_CREAM")]
_bad = [(h, c, s, w, gs.cream_for(h, c, s)) for h, c, s, w in _rule if gs.cream_for(h, c, s) != w]
check(not _bad, f"all nine creams by Bulbapedia's spin rule ({_bad})")

print("2) the 63 looks")
fm = g.loader.area_data.get("FORM_MAP", {})
_al = {k: v for k, v in fm.items() if v.get("id") == 869}
check(len(_al) == 62 and all(8101 <= int(k) <= 8162 for k in _al) and all(v.get("plain") for v in _al.values()),
      f"62 looks besides plain Alcremie, FORM_MAP 8101-8162 ({len(_al)})")
check(gs.form_id("VANILLA_CREAM", "STRAWBERRY_SWEET") == 869 and gs.form_id("RUBY_CREAM", "BERRY_SWEET") == 8108
      and gs.form_id("RAINBOW_SWIRL", "RIBBON_SWEET") == 8162, "form ids: cream x 7 + sweet")
_miss = [f"{d}/{i}.png" for i in range(8101, 8163) for d in ("sprites/pokemon", "sprites/pokemon/back", "sprites/pokemon/shiny",
         "sprites/pokemon/back/shiny", "sprites/icons", "dungeon/followers", "dungeon/followers/shiny")
         if not os.path.exists(f"assets/graphics/{d}/{i}.png")]
check(not _miss, f"every look's art: front, back, shiny, icon, follower ({_miss[:4]})")
a = mon(869, form="ruby_cream_berry")
_plain = mon(869)
check(a.form == "ruby_cream_berry" and a.display_name.upper() == "ALCREMIE", f"a look by its form, named plain Alcremie ({a.form}, {a.display_name})")
import pygame as _pg
check(_pg.image.tobytes(a.image, "RGBA") != _pg.image.tobytes(_plain.image, "RGBA"), "its own art, not plain Alcremie's")
_r1, _r2 = g.loader.fetch_specific(869, form="ruby_cream_berry"), g.loader.fetch_specific(869)
check(_r1.get("stats") == _r2.get("stats") and _r1.get("types") == _r2.get("types"), "the same stats and type as plain Alcremie")

print("3) a Sweet and the spin")
check(all(itemlib.describe(s) for s in gs.SWEETS), "the seven Sweets have their descriptions")
from src.states.systems.bag import BagState
story.player_team.append(mon(868, 25))
slot = len(story.player_team) - 1
inv["LOVE_SWEET"] = 1
bag = BagState(g, g.current_state)
g.change_state(bag)
bag.selected_item = "LOVE_SWEET"
bag.on_pokemon_select(slot)
sp = g.current_state
check(type(sp).__name__ == "_Spin", f"a Sweet on Milcery: the spin ({type(sp).__name__})")
sp.update(); sp.draw()
sp.finish(False, 3.0, hour=12)
ev = g.current_state
check(type(ev).__name__ == "EvolutionState" and ev.evolution_id == 869 and ev.next_form == "ruby_cream_love"
      and inv.get("LOVE_SWEET") == 0, f"anticlockwise, 3 s, midday: Ruby Cream with a Love Sweet; the Sweet used ({getattr(ev, 'next_form', None)})")
story.player_team.append(mon(25, 25))
inv["STAR_SWEET"] = 1
bag = BagState(g, g.current_state); g.change_state(bag)
bag.selected_item = "STAR_SWEET"
said.clear()
bag.on_pokemon_select(len(story.player_team) - 1)
check(type(g.current_state).__name__ == "BagState" and inv.get("STAR_SWEET") == 1, "on anything else: no effect, the Sweet kept")

print("4) Hammerlocke's Strawberry Sweet")
hl = _tm["HAMMERLOCKE"]
_sw = [(at, c) for at, c in people(hl) if (c.get("event") or {}).get("gift_item") == {"STRAWBERRY_SWEET": 1}]
check(len(_sw) == 1 and _sw[0][0] == (113, 23), f"an item ball southwest of the station's statue ({[a for a, _ in _sw]})")

print("5) the Battle Cafes")
for town_, room in (("MOTOSTOKE", "restaurant"), ("HAMMERLOCKE", "store"), ("WYNDON", "cafe")):
    m = _tm[town_]["rooms"][room]
    cm = [c for _, c in people(m) if c.get("text") == "Cafe Master"]
    check(len(cm) == 1 and (cm[0].get("event") or {}).get("world") == "galar_sweets", f"{town_}'s Battle Cafe: its Cafe Master")
i = gs.battle_info(story, "motostoke")
check(i["team"] == [415] and i["levels"] == [10] and not (i.get("battle_options") or {}).get("double"),
      "Motostoke before the Water Badge: Dwight's Combee, one on one")
story.badges.setdefault("GALAR", []).append("WATER")
i = gs.battle_info(story, "motostoke")
check(i["team"] == [684, 868] and (i.get("battle_options") or {}).get("double"), f"after it: Swirlix and Milcery, a Double Battle ({i['team']})")
check(gs.battle_info(story, "hammerlocke")["team"] == [685, 8107] and gs.battle_info(story, "wyndon")["team"] == [685, 8149],
      "Bernard's Ruby Cream and Richard's Caramel Swirl Alcremie")
_lines = gs.after_battle(g, {"cafe": "wyndon"}, False)
check(not gs.done_today(story, "wyndon"), "a loss: try again today")
_b = dict(inv)
_lines = gs.after_battle(g, {"cafe": "wyndon"}, True)
_got = [k for k in inv if inv.get(k, 0) > _b.get(k, 0)]
check(gs.done_today(story, "wyndon") and len(_got) == 1 and _got[0] in gs.PRIZES_ALL + gs.CAFE_CANDY["wyndon"],
      f"a win: one prize from the list, the cafe done for today ({_got})")
import random as _r
_seen = {gs.prize("motostoke", _r.Random(i)) for i in range(400)}
check({"STRAWBERRY_SWEET", "LOVE_SWEET", "BERRY_SWEET", "CLOVER_SWEET", "FLOWER_SWEET", "EXP_CANDY_XS"} <= _seen
      and "EXP_CANDY_L" not in _seen and all(itemlib.describe(k) for k in _seen), "the prizes: five Sweets among them, each cafe's candies")
st = town("MOTOSTOKE", (8, 4), room="restaurant")
talk(st, "Cafe Master")
settle(40)
cur = g.current_state
check(type(cur).__name__ in ("TrainerIntroState", "DoubleBattleState") or "Battle" in type(cur).__name__,
      f"talking to Dwight starts the battle ({type(cur).__name__})")
_b = getattr(cur, "next_state", None) or cur
check(getattr(_b, "facility", {}).get("world") == "galar_sweets" and team_of(cur) == [(684, 24), (868, 24)],
      f"his team at Lv 24 ({team_of(cur)})")

print(f"##### {len(fails)} failures")
