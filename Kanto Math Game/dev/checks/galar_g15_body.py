# Galar canon gaps, G15 batch 1 (12-15, ROADMAP_GALAR "Canon gaps"): Sword / Shield's curry - key ingredients, one to ten
# Berries, Bulbapedia's 151 kinds and rarity rules, the taste ratings, the Curry Dex; the Galar camp cooks it
# (src/world/galar_curry.py, src/states/galar_camp.py). Lean: no save.
#   bash dev/checks/run.sh galar_g15
import sys as _sysL
_sysL.path.insert(0, "dev/checks")
import cook_play_lib as _LB
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.world import galar_curry as gc

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.enter_region("GALAR")
story.story_flags.update({"starter_galar": 810, "galar_version": "SHIELD"})

print("1) the 151 curries (Bulbapedia's table)")
names = [gc.name_of(n) for n in range(1, 152)]
check(len(set(names)) == 151 and names[0] == "Curry" and names[6] == "Sausage Curry" and names[7] == "Spicy Sausage Curry"
      and names[149] == "Sour Burger-Steak Curry" and names[150] == "Gigantamax Curry", "numbered as the Curry Dex: 1 Curry ... 151 Gigantamax")
check(gc.kind(None, ["CHERI_BERRY"]) == (2, "Spicy Curry") and gc.kind("SAUSAGES", ["PECHA_BERRY", "PECHA_BERRY"]) == (10, "Sweet Sausage Curry"),
      "the ingredient names it, the Berries' strongest flavour its taste")
check(gc.kind("BREAD", ["CHERI_BERRY", "CHESTO_BERRY"])[1] == "Toast Curry", "a tie at the top: plain")
check(gc.kind("GIGANTAMIX", ["CHERI_BERRY"])[0] == 151, "Gigantamix: the Gigantamax Curry")
check(all(g.assets.get_item_image(k) is not None for k in gc.KEYS), "Shield's icons for all 25 ingredients")
from src.pokemon import items as _it
check(all(_it.known(k) for k in gc.KEYS), "...and they're items")

print("2) rarity: friendship and Exp.")
check(gc.friendship(["ORAN_BERRY", "SITRUS_BERRY"]) == 2 and gc.friendship(["STARF_BERRY"]) == 15, "half the Berries' rarity, rounded up")
check(gc.exp_points("MOOMOO_CHEESE", ["ORAN_BERRY"]) == 25 and gc.exp_points("GIGANTAMIX", ["STARF_BERRY", "STARF_BERRY"]) == 50,
      "6 x ingredient + Berries, at most 50")
check([gc.rating(s, 6) for s in (0, 2, 3, 5, 6)] == [0, 1, 2, 3, 4], "the taste ratings")

print("3) cooking at a Galar camp")
from src.pokemon.data import Pokemon
p = Pokemon(g.loader.fetch_specific(812), g.assets, size_mult=3.125); p.level = 30; p.current_hp = 1; p.status = "PAR"
p.pp = {"TACKLE": 0}
story.player_team = [p]
story.inventory.update({"SAUSAGES": 1, "PECHA_BERRY": 3})
from src.states.galar_camp import GalarCampState
here = g.current_state
c = GalarCampState(g, here)
g.change_state(c)
c.show_berries()
pl = g.current_state
check(type(pl).__name__ == "PickListState" and pl.title == "KEY INGREDIENT", "first, the key ingredient")
pl.pick("SAUSAGES")
for _ in range(2):
    g.current_state.pick("PECHA_BERRY")
g.current_state.pick("cook")
check(story.inventory.get("SAUSAGES", 0) == 0 and story.inventory.get("PECHA_BERRY") == 1 and c.phase == "COOK",
      "the ingredient and two Berries go in the pot")
for _k in range(3):   # (Shield's three stages, played well: fan, stir, heart)
    c.dialogue_box.callback()
    _LB.cook_play(c)
c.dialogue_box.callback()   # (the last line said: the curry's ready)
check(c.result and c.result[0] == 10 and c.result[2] == 4, f"three stages played perfectly: Sweet Sausage Curry, Charizard Class ({c.result})")
check(p.current_hp == p.get_max_hp() and not p.status, "everyone healed and cured")
check(gc.dex(story).get("10", {}).get("best") == c.result[2] and gc.dex(story)["10"]["with"] == 812, "into the Curry Dex, with your Pokemon")
c.show_menu()
c.show_dex()
check(type(g.current_state).__name__ == "PickListState" and "1 / 151" in g.current_state.title, f"the Curry Dex: 1 / 151 ({g.current_state.title})")
g.current_state.draw(); pygame.image.save(g.screen, "dev/checks/out/galar_g15_dex.png")

print("4) batch 2: the walked map's Camp, the 3D stage")
import json, random
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def people(m):
    out = []
    for r in [m] + [v for v in (m.get("rooms") or {}).values() if isinstance(v, dict)]:
        for o in r.get("people", []):
            out += [c for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
    return out


def ev_of(area, **kw):
    return [c for c in people(_tm[area]) if isinstance(c.get("event"), dict) and c["event"].get("world") == "galar_curry"
            and all(c["event"].get(k) == v for k, v in kw.items())]


story.player_team = [p]
p.current_hp = p.get_max_hp()
st = walked("GALAR_ROUTE_3", (10, 10))
check(type(st).__name__ == "DungeonState", "Route 3 walked")
check(not any(i.get("action") == "CAMP" for i in st._figure_items()), "no one stands about as the camp on a walked Galar map")
from src.states.systems.home_menu import entries_for
st.menu_entries = getattr(st, "menu_entries", None) or []
_ent = [e for e in entries_for(st) if e[0] == "CAMP"]
check(len(_ent) == 1, "the MENU has CAMP (Shield's X menu)")
_ent[0][1]()
cs = g.current_state
check(type(cs).__name__ == "GalarCampState" and cs.map is st, "...which opens the Galar camp on this spot")
for _ in range(3):
    cs.update(); cs.draw()
_live = cs._live() is not None
from src.dungeon import live3d as _l3
check(all(_l3.prop(g, "gl_camp_" + n) is not None for n in ("tent01", "tent02", "pot", "firebase")), "Shield's tent, pot and firebase models")
if _live:
    check(cs.draw_stage(g.screen), "the 3D stage: the route's own ground, the tent, your team round the fire")
pygame.image.save(g.screen, "dev/checks/out/galar_g15_camp.png")
check(cs._curry_pic(10) is not None and cs._curry_pic(151) is not None, "Shield's curry pictures (Sausage; the Gigantamax: plain)")

print("5) after the curry: gifts and joiners")
pool = gc.gift_pool("GALAR_ROUTE_8")
check(pool.get("LUM_BERRY") == 10 and pool.get("BRITTLE_BONES") == 5 and pool.get("ULTRA_BALL") == 5 and "BIG_MUSHROOM" in pool,
      "Route 8's gift pool (Bulbapedia's lists and weights)")
check(gc.gift_pool("SLUMBERING_WEALD").get("LARGE_LEEK") == 1, "the Large Leek: the Weald, weight 1")


class _R:
    def __init__(self, v): self.v = v
    def random(self): return self.v
    def choices(self, keys, w): return [keys[0]]
    def randint(self, a, b): return a
    def choice(self, seq): return seq[0]


p.friendship = 255
before = dict(story.inventory)
got = gc.gift(story, _R(0.0))
check(got and story.inventory.get(got[1], 0) == before.get(got[1], 0) + 1, f"a friendly Pokemon brings an item ({got})")
p.friendship = 50
check(gc.gift(story, _R(0.0)) is None, "...not below 80 friendship")
story.current_area_key = "GALAR_ROUTE_3"
story.inventory["GREAT_BALL"] = 1
story.inventory.pop("POKE_BALL", None)
n0 = len([q for q in story.player_team if q])
lines = gc.joiner(g, 4, _R(0.0))
new = story.player_team[-1]
check(lines and len([q for q in story.player_team if q]) == n0 + 1 and "MARK_CURRY" in (new.ribbons or [])
      and new.caught_ball == "GREAT_BALL" and not story.inventory.get("GREAT_BALL"), f"a wild one joins, with the Curry Mark ({lines[:1]})")
check(gc.joiner(g, 4, _R(0.0)) == [], "...not without a ball")
story.inventory["POKE_BALL"] = 3
story.current_area_key = "WILD_AREA"
check(gc.joiner(g, 4, _R(0.0)) == [], "...not in the Wild Area")
story.current_area_key = "GALAR_ROUTE_3"
check(gc.joiner(g, 0, _R(0.5)) == [], "...a Koffing curry: 1% only")
story.player_team = [p]

print("6) the sellers, the fridge, the Camping King, the Gigantamix")
check(len(ev_of("WILD_AREA", who="rolling")) == 1 and len(ev_of("WILD_AREA_NORTH", who="hills")) == 1
      and len(ev_of("ISLE_OF_ARMOR", who="honor")) == 1, "three Ingredients Sellers (Rolling Fields, Hammerlocke Hills, Fields of Honor)")
check(len(ev_of("WILD_AREA", who="king")) == 1 and len(ev_of("ISLE_OF_ARMOR", who="fridge")) == 1, "the Camping King, the Dojo's fridge")
sk = gc.stock(story, "rolling", "2026-12-15")
check(sk == gc.stock(story, "rolling", "2026-12-15") and 5 <= len(sk) <= 7 and sum(1 for _k, pr in sk if pr == 150) == 3
      and all(k != "BOBS_FOOD_TIN" for k, _pr in sk), f"Rolling Fields: today's stock, the same all day; Shield's tins only ({sk})")
check(all(pr in (400, 950, 2200) for _k, pr in gc.stock(story, "hills")), "Hammerlocke Hills: $400 / $950 / $2,200")
_picks = []
import src.world.galar_jobs as gj
_real_pick = gj._pick
gj._pick = lambda s, title, rows, chose, lines=(): _picks.append((title, rows, chose))
story.money = 5000
gc.event(st, ev_of("WILD_AREA", who="rolling")[0]["event"], [], lambda ls: None)
k0, pr0 = _picks[-1][1][0][1]
had = story.inventory.get(k0, 0)
_picks[-1][2]((k0, pr0))
check(story.money == 5000 - pr0 and story.inventory.get(k0) == had + 1, "buy one: paid, in the Bag")
gj._pick = _real_pick
from src.world import galar_dojo as gd
F = story.story_flags
_said = []
F.pop(gc.FRIDGE_DAY, None)
gc.event(st, {"who": "fridge"}, [], _said.append)
check("empty" in " ".join(_said[-1]), "the fridge: empty before the 100,000 W")
F[gd.DONATED] = 100000
got = gc.fridge(story, _R(0.0))
check(got and got[0][0] in gc.FRIDGE and gc.fridge(story) == [], f"...then up to five a day ({got})")
gc.event(st, {"who": "king"}, [], _said.append)
check(not F.get(gc.GOLD) and "151" in " ".join(_said[-1]), "the Camping King: all 151 first")
for n in range(1, 152):
    gc.dex(story).setdefault(str(n), {"best": 0})
gc.event(st, {"who": "king"}, [], _said.append)
check(F.get(gc.GOLD), "...then the golden tools")
story.current_area_key = "WILD_AREA"
check(gc.raid_gigantamix(story, _R(0.0)) and story.inventory.get("GIGANTAMIX"), "a Wild Area raid can give a Gigantamix")
story.current_area_key = "GALAR_ROUTE_3"
check(gc.raid_gigantamix(story, _R(0.0)) == [], "...only in the Wild Area")
print(f"##### {len(fails)} failures")
