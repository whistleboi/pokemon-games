# Meal Powers (Paldea, 12-07; Jordan: "Small buff, like Meal Powers"): src/world/meals.py - a restaurant counter's menu
# (event {"world": "meals", "meal": kind}), one meal's power at a time for STEPS steps: Encounter (a type turns up more),
# Catching (catch rate x1.5) or Exp. Point (battle Exp. x1.5); saved with the story, on the HUD, worn down a step at a time.
#   bash dev/checks/run.sh paldea_meals
import json
import random
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.world import meals
from src.pokemon import catching
from src.pokemon.data import Pokemon as _P
fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story = g.story_manager
from src.world.seasons import species_types
TYPES = {"NORMAL", "FIRE", "WATER", "GRASS", "ELECTRIC", "ICE", "FIGHTING", "POISON", "GROUND", "FLYING", "PSYCHIC", "BUG",
         "ROCK", "GHOST", "DRAGON", "DARK", "STEEL", "FAIRY"}

print("1) the menus")
def _rows(d):
    return d[2] if isinstance(d[2], list) else [(d[2], d[3], 1)]


bad = [(k, d) for k, ds in meals.MENUS.items() for d in ds if d[1] <= 0 or not _rows(d) or any(
    p not in meals.NAMES or lv not in (1, 2) or (t is not None and t not in TYPES) or (p == "encounter" and not t) for p, t, lv in _rows(d))]
check(all(len(_rows(d)) == 3 for k in ("sandwich", "cafe", "seafood", "spanish bar", "sushi", "chinese", "french", "family", "kebab", "churros",
                                       "crepes", "ice cream", "treasure eatery") for d in meals.MENUS[k]),
      "Scarlet's thirteen menus: every dish three powers (sign-off 12-15, Bulbapedia's chain pages)")
check(meals.MENUS["family"][0] == ("Dry Curry", 1800, [("humungo", "FAIRY", 1), ("raid", "GROUND", 1), ("catch", "WATER", 1)]), "Barato's Dry Curry")
check(not bad and len(meals.MENUS) >= 11, f"{len(meals.MENUS)} kinds, every dish a power and a price ({bad[:2]})")
check(meals.menu("Spanish Bar") == meals.MENUS["spanish bar"] and meals.menu("restaurant") == meals.MENUS["family"]
      and meals.menu("nowhere") == meals.MENUS["family"], "a kind's menu, any case; an unknown kind the family one")

print("2) eating: it costs money, one meal at a time")
story.meal, story.money = None, 100
OLD = [("Cafe Latte", 400, "catch", None), ("Sushi Platter", 1200, "encounter", "WATER"), ("Hamburg Steak", 900, "exp", None),
       ("Grilled Fish", 900, "encounter", "WATER")]   # (one-power dishes: ours, as a bakery's)
check(not meals.eat(story, OLD[0]) and story.money == 100 and meals.active(story) is None, "too little money: nothing eaten")
story.money = 5000
check(meals.eat(story, OLD[0]) and story.money == 4600 and meals.catch_mult(g) == meals.CATCH_MULT
      and meals.exp_mult(g) == 1.0 and meals.type_power(g) is None, f"a Cafe Latte: Catching Power, $400 ({story.meal})")
meals.eat(story, OLD[1])
check(meals.type_power(g) == "WATER" and meals.catch_mult(g) == 1.0, "a second meal replaces the first: Encounter Power: Water")
check(meals.hud_line(story) == "Encounter Power: Water (%d steps)" % meals.STEPS, f"on the HUD ({meals.hud_line(story)!r})")

print("3) its steps wear it down")
story.meal["steps"] = 2
check(meals.on_step(g) is None and story.meal["steps"] == 1, "a step: one fewer")
worn = meals.on_step(g)
check(worn and "wore off" in worn and meals.active(story) is None and meals.hud_line(story) is None, f"the last step: worn off ({worn!r})")

print("4) the save keeps it")
meals.eat(story, OLD[2])
data = json.loads(json.dumps(story._serialize()))
check(data.get("meal", {}).get("power") == "exp", "saved")
story.meal = None
story.meal = data.get("meal") if isinstance(data.get("meal"), dict) else None
check(meals.exp_mult(g) == meals.EXP_MULT, "loaded: Exp. Point Power again")
story.meal = None

print("5) Encounter Power: its type turns up more")
mk = lambda pid: _P(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
pool = [mk(16), mk(19), mk(129)]   # (Pidgey, Rattata, Magikarp: one Water in three)
rng = random.Random(1)


def draw_many(n=300):
    return sum(1 for _ in range(n) if "WATER" in [str(t).upper() for t in meals.pick(g, lambda: rng.choice(pool)).types])


off = draw_many()
meals.eat(story, OLD[3])
on = draw_many()
check(on > off * 1.8, f"Water picks: {off} of 300 without, {on} of 300 with a Grilled Fish")
story.meal = None

print("6) Catching Power: the ball works better")
foe = mk(147)   # (Dratini: catch rate 45)
foe.level = 30; foe.current_hp = foe.get_max_hp()
c0 = catching.chance(g, foe, "POKE_BALL", hp=foe.get_max_hp(), max_hp=foe.get_max_hp())
meals.eat(story, OLD[0])
c1 = catching.chance(g, foe, "POKE_BALL", hp=foe.get_max_hp(), max_hp=foe.get_max_hp())
check(c1 > c0, f"a full-HP Dratini Lv30: {c0:.3f} -> {c1:.3f}")
story.money = 5000
meals.eat(story, meals.MENUS["family"][0])
check(meals.catch_mult(g, mk(129)) == meals.CATCH_LV[1] and meals.catch_mult(g, foe) == 1.0 and len(meals.powers(story)) == 3,
      "Dry Curry: Catching Power Lv. 1 for Water types only, its other two powers going too")
check(meals.hud_line(story) == "Dry Curry: 3 Meal Powers (%d steps)" % meals.STEPS, f"three powers on the HUD ({meals.hud_line(story)!r})")
story.meal = None

from src.world import paldea_sandwich as _swh
_swh.eat(story, {"powers": [{"power": p, "type": None, "level": 1} for p in ("egg", "catch", "exp")]})
check(meals.hud_line(story) == "Sandwich: 3 Meal Powers (%d steps)" % meals.STEPS, f"a picnic sandwich on the HUD (it crashed it, 12-15): {meals.hud_line(story)!r}")
story.meal = None

print("7) Artazon's sandwich shop: the counter's menu")
if "PALDEA_ARTAZON" not in json.load(open("assets/data/town_maps.json", encoding="utf-8")):   # (main has Meal Powers before Paldea's maps: skipped there)
    print("   skip  no Artazon on this branch")
else:
    story.money = 3000
    story.story_flags["paldea_version"] = "VIOLET"
    if not any(story.player_team or []):
        story.player_team = [mk(906)] + [None] * 5
    g.walk_towns = True
    t = town("PALDEA_ARTAZON", (0, 0), room="sandwich"); settle(150)
    t = g.current_state
    check(type(t).__name__ == "WalkTownState", f"in the shop ({type(t).__name__})")
    sp = next((k for k, o in (getattr(t, "people", None) or {}).items() for c in ([o] if isinstance(o, dict) else o)
               if isinstance(c, dict) and c.get("text") == "Every Wich Way"), None)
    check(sp is not None, "a clerk at the counter")
    if sp:
        said.clear(); t._talk(sp)
    pk = until(("PickListState",), 300)
    rows = getattr(pk, "choices", [])
    check(type(pk).__name__ == "PickListState" and len(rows) == len(meals.MENUS["sandwich"]) and "$" in rows[0][0],
          f"the menu: {len(rows)} sandwiches ({rows[:1]})")
    if type(pk).__name__ == "PickListState":
        pk.pick(1); settle(60)
    pk = until(("PickListState",), 300)   # (its powers read out, then EAT or back to the menu)
    if type(pk).__name__ == "PickListState":
        check("Egg Power Lv. 1" in heard() and len(pk.choices) == 2 and story.meal is None, f"its three powers first, nothing eaten yet {said[-1:]}")
        pk.pick(True); settle(60)
    check(len(meals.powers(story)) == 3 and story.money == 3000 - meals.MENUS["sandwich"][1][1] and "delicious" in heard(),
          f"a Jam Sandwich: three powers ({story.meal}, ${story.money}) {said[-2:]}")
    t = g.current_state
    if type(t).__name__ == "WalkTownState":
        import pygame as _pgm   # (the meal line on the walked maps, 12-15: in this shop, on a wide route, a one-power dish, none)
        _drew, _dc = [], meals.draw_corner
        meals.draw_corner = lambda *a, **k: _drew.append(_dc(*a, **k)) or _drew[-1]
        _full = story.meal
        for _nm, _st, _ml in (("shop", t, _full), ("route", None, _full), ("dish", None, {"dish": "Cafe Latte", "power": "catch", "type": None, "steps": 9}),
                              ("none", None, None)):
            if _st is None:
                _st = town("PALDEA_AREA_TWO", (102, 330)); settle(150); _st = g.current_state
            story.meal = _ml; _drew.clear(); _st.draw()
            _pgm.image.save(g.screen, "dev/checks/out/paldea_meal_line_%s.png" % _nm)
            _r = _drew[-1] if _drew else "never called"
            check((_r is None) if _ml is None else (hasattr(_r, "right") and _r.right <= 296 and _r.bottom <= g.height - 90 and len(meals.corner_rows(story)) == (5 if _ml is _full else 3)),
                  f"the meal line, {_nm}: {meals.corner_rows(story)} at {_r}")
        meals.draw_corner, story.meal = _dc, _full
        t = town("PALDEA_ARTAZON", (0, 0), room="sandwich"); settle(150); t = g.current_state
        n0 = story.meal["steps"]
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = t.player
            if t._open((x + d[0], y + d[1])):
                t.step(*d); settle(20)
                break
        check(story.meal["steps"] == n0 - 1, f"a step in town wears it down ({n0} -> {story.meal['steps']})")
    story.meal = None
print("8) the item stores: Delibird Presents and Chansey Supply, their shelves by badges and their own prices")
if "PALDEA_LEVINCIA" not in json.load(open("assets/data/town_maps.json", encoding="utf-8")):   # (main: no Levincia yet)
    print("   skip  no Levincia on this branch")
else:
    from src.states.systems import PokeMartState as _Mart
    _tm8 = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


    def _clerk(area, name):
        for r in (_tm8[area].get("rooms") or {}).values():
            for o in r.get("people", []):
                for c in (o if isinstance(o, list) else [o]):
                    if isinstance(c, dict) and c.get("text") == name:
                        return c
        return None


    dl, ch, sc = _clerk("PALDEA_LEVINCIA", "Delibird Presents"), _clerk("PALDEA_LEVINCIA", "Chansey Supply"), _clerk("PALDEA_LEVINCIA", "Sure Cans")
    check(dl and ch and (dl.get("event") or {}).get("stock") and (ch.get("event") or {}).get("stock"), "Levincia's Delibird Presents and Chansey Supply have shelves")
    check(sc and any(str(x).startswith("BANANA$") for x in (sc.get("event") or {}).get("stock") or []),   # (G9 12-15: its shelf)
          "Sure Cans: picnic ingredients on its shelf")
    story.current_area_key = "PALDEA_LEVINCIA"
    _had = list(story.badges.get("PALDEA", []))
    story.badges["PALDEA"] = []
    m = _Mart(g, g.current_state, stock=dl["event"]["stock"])
    got = m._shop_items()
    check("POKE_BALLS" in got and "HEAL_BALL" in got and "GREAT_BALL" not in got and "ZOOM_LENS" not in got and "METAL_COAT" in got
          and "RED_CARD" not in got, f"no badges: Poke Balls, Heal Balls, Levincia's Metal Coat; no Great Balls, Zoom Lens or postgame ({len(got)} items)")
    check(m._price("METAL_COAT") == 3000 and m._price("SHELL_BELL") == 20000, f"its own prices: Metal Coat ${m._price('METAL_COAT')}, Shell Bell ${m._price('SHELL_BELL')}")
    story.badges["PALDEA"] = ["BUG", "GRASS", "ELECTRIC", "WATER"]
    got = _Mart(g, g.current_state, stock=dl["event"]["stock"])._shop_items()
    check("GREAT_BALL" in got and "ZOOM_LENS" in got and "FIRE_STONE" in got and "ULTRA_BALL" not in got and "RED_CARD" not in got,
          "four badges: Great Balls, Zoom Lens, Fire Stones; not yet Ultra Balls or postgame")
    mc = _Mart(g, g.current_state, stock=ch["event"]["stock"])
    got = mc._shop_items()
    check("X_ATTACK" in got and "PROTEIN" in got and "PP_UP" not in got and mc._price("X_DEFENSE") == 2000,
          f"Chansey Supply: X items, vitamins from 3 badges, PP Up after the League; X Defense ${mc._price('X_DEFENSE')}")
    story.badges["PALDEA"] = _had
print(f"##### {len(fails)} failures")
