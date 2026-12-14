# Wild held items and egg moves (12-13, Jordan's canon-gap cards): src/pokemon/wild_items.py, the games' lists in
# assets/data/egg_moves_wild_items.json (dev/builders/import_egg_moves_wild_items.py).
#   bash dev/checks/run.sh wild_items
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import json
import random
from src.pokemon import wild_items, variants, breeding, catching, items as itemlib
from src.pokemon.data import Pokemon
from src.world import hordes

D = json.load(open("assets/data/egg_moves_wild_items.json", encoding="utf-8"))
print("1) the games' lists")
check(len(D["egg_moves"]) > 350 and len(D["wild_items"]) > 200, f"{len(D['egg_moves'])} species' egg moves, {len(D['wild_items'])} species' items")
check(D["wild_items"]["25"]["uncommon"] == "LIGHT_BALL", "Pikachu: Light Ball (uncommon)")
check({"CHARM", "WISH", "YAWN"} <= set(D["egg_moves"]["133"]), "Eevee: Charm, Wish, Yawn")
movesdb = json.load(open("assets/data/moves.json", encoding="utf-8"))
bad = sorted({m for ms in D["egg_moves"].values() for m in ms if m not in movesdb})
check(not bad, f"every egg move is one of ours {bad[:5]}")
bad = sorted({i for t in D["wild_items"].values() for i in t.values() if i and not itemlib.known(i)})
check(not bad, f"every item is one of ours {bad[:5]}")

print("2) a wild one holds its item 50 / 5 / 1 percent, from its genes")
got = {"common": 0, "uncommon": 0, "rare": 0, None: 0}
sid = next(k for k, v in D["wild_items"].items() if v["common"] and v["uncommon"] and v["common"] != v["uncommon"])
m = mk(int(sid))
tab = D["wild_items"][sid]
for i in range(3000):
    m.ivs = {k: random.randint(0, 31) for k in Pokemon.IV_KEYS}
    it = wild_items.roll(g, m)
    got[None if it is None else next(s for s in ("common", "uncommon", "rare") if tab[s] == it)] += 1
check(1350 < got["common"] < 1650 and 90 < got["uncommon"] < 220 and got[None] > 1150,
      f"#{sid}: {got} of 3000")
random.seed(9); random.random(); want = random.random()
random.seed(9); random.random()
for i in range(200):
    wild_items.roll(g, m)
check(random.random() == want, "rolling draws nothing from random")
always = next((k for k, v in D["wild_items"].items() if v["common"] and v["common"] == v["uncommon"] == v["rare"]), None)
if always:
    check(all(wild_items.roll(g, mk(int(always))) == D["wild_items"][always]["common"] for _ in range(5)),
          f"#{always}: the same item in all three - always held")

print("3) met in the wild: given once; evolved: never; caught: kept, the Bag gets its copy")
p = mk(25)
p.ivs = next(iv for iv in ({k: random.randint(0, 31) for k in Pokemon.IV_KEYS} for _ in range(5000))
             if wild_items.roll(g, type("M", (), {"id": 25, "meta_id": 25, "ivs": iv})()) == "LIGHT_BALL")
variants.for_new(g, p, "VIRIDIAN_FOREST")
check(p.held_item == "LIGHT_BALL", f"a wild Pikachu met holding its Light Ball ({p.held_item})")
p.held_item = None
variants.for_new(g, p, "VIRIDIAN_FOREST")
check(p.held_item is None, "not given twice")
q = mk(25); q.ivs = dict(p.ivs)
variants.for_new(g, q, "VIRIDIAN_FOREST", wild=False)
check(q.held_item is None, "an evolved one: nothing")
p.held_item = "LIGHT_BALL"; p._wild_held = "LIGHT_BALL"
story.inventory.pop("LIGHT_BALL", None)
catching.after_catch(g, p, "POKE_BALL")
check(p.held_item == "LIGHT_BALL" and story.inventory.get("LIGHT_BALL") == 1, "caught: still holding it, its copy in the Bag")
n = mk(25); n.held_item = "NUGGET"; n._wild_held = "NUGGET"
story.inventory.pop("NUGGET", None)
catching.after_catch(g, n, "POKE_BALL")
check(n.held_item is None and story.inventory.get("NUGGET") == 1 if not itemlib.holdable("NUGGET") else True,
      "an item ours can't hold goes in the Bag")
story.enter_region("HOENN")
story.current_area_key = "HOENN_ROUTE_101"
area = story.get_current_area_data()
h = hordes.make(g, "HOENN_ROUTE_101", area, random.Random(1))
check(len(h) == 5 and all(x.__dict__.get("_wild_rolled") for x in h), "a horde's five are rolled too")
story.enter_region("KANTO")

print("4) egg moves from either parent")
mom, dad = mk(133), mk(133)
mom.gender, dad.gender = "F", "M"
mom.moves, dad.moves = ["TACKLE", "WISH"], ["YAWN", "TACKLE"]
egg = breeding.make_egg(g, mom, dad, rng=random.Random(4))
check("WISH" in egg.moves and "YAWN" in egg.moves and "WISH" in egg.move_pool, f"Eevee's Egg knows Wish (mother) and Yawn (father): {egg.moves}")
mom.moves, dad.moves = ["TACKLE"], ["TACKLE"]
egg = breeding.make_egg(g, mom, dad, rng=random.Random(4))
check(egg.moves == [], f"no egg moves known: none ({egg.moves})")
ditto = mk(132); ditto.moves = ["TRANSFORM"]
mom.moves = ["CHARM", "CURSE", "DETECT", "FLAIL", "WISH"]
egg = breeding.make_egg(g, mom, ditto, rng=random.Random(4))
check(len(egg.moves) == 4 and "WISH" in egg.moves, f"at most four, egg moves last ({egg.moves})")

print(f"##### {fails} failures")
