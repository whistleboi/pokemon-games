"""Meal Powers (Paldea, Jordan 12-07: "Small buff, like Meal Powers"). Eat at a restaurant, cafe or sandwich shop and your
meal gives one short power, as Scarlet / Violet's meals do:

    encounter <TYPE>  wild Pokemon of that type turn up more (each wild pick redraws up to REDRAWS times for one)
    catch             Poke Balls work better (CATCH_MULT on the catch rate)
    exp               battles give more Exp. (EXP_MULT)

One meal at a time (a new one replaces the old), lasting STEPS steps on the walked maps. It costs money. The counter's
event: {"world": "meals", "meal": <kind>, "shop": "<name>"} - <kind> one of MENUS' keys; its menu is the kind's dishes.
story.meal = {"dish", "power", "type", "steps"} (saved with the story) or None."""
import random

STEPS = 500
REDRAWS = 2
CATCH_MULT = 1.5
EXP_MULT = 1.5
EVENT_HANDLES = ()

# (dish, price, power, type)  - our own dishes, each kind's own taste
MENUS = {
    "sandwich": [("Jambon-Beurre", 600, "exp", None), ("Veggie Sandwich", 600, "encounter", "GRASS"),
                 ("Fried Fillet Sandwich", 700, "encounter", "WATER"), ("Spicy Sandwich", 700, "encounter", "FIRE")],
    "cafe": [("Cafe Latte", 400, "catch", None), ("Fruit Tart", 500, "encounter", "FAIRY"),
             ("Herb Tea", 400, "encounter", "GRASS"), ("Espresso", 450, "exp", None)],
    "bakery": [("Seed Bread", 350, "encounter", "BUG"), ("Croissant", 350, "exp", None),
               ("Berry Bun", 400, "encounter", "GRASS")],
    "deli": [("Cured Ham Plate", 700, "encounter", "NORMAL"), ("Cheese Board", 650, "catch", None),
             ("Olive Mix", 500, "encounter", "GROUND")],
    "patisserie": [("Cream Puff", 500, "encounter", "FAIRY"), ("Chocolate Cake", 600, "exp", None),
                   ("Sugar Cookies", 450, "catch", None)],
    "seafood": [("Grilled Fish", 900, "encounter", "WATER"), ("Seafood Rice", 1100, "exp", None),
                ("Fried Squid", 900, "encounter", "DARK")],
    "spanish bar": [("Tapas Set", 900, "encounter", "FIRE"), ("Potato Omelette", 800, "encounter", "GROUND"),
                    ("Garlic Prawns", 950, "catch", None)],
    "sushi": [("Sushi Platter", 1200, "encounter", "WATER"), ("Spicy Roll", 1100, "encounter", "DRAGON"),
              ("Chef's Choice", 1500, "exp", None)],
    "chinese": [("Mapo Tofu", 1000, "encounter", "FIRE"), ("Dumplings", 900, "encounter", "FIGHTING"),
                ("Fried Rice", 900, "catch", None)],
    "french": [("Ratatouille", 1200, "encounter", "PSYCHIC"), ("Crepes", 1000, "encounter", "FAIRY"),
               ("Coq au Vin", 1400, "exp", None)],
    "family": [("Omelette Rice", 800, "encounter", "NORMAL"), ("Hamburg Steak", 900, "exp", None),
               ("Kids' Plate", 700, "catch", None), ("Curry Rice", 900, "encounter", "ELECTRIC")],
    # (Medali's Treasure Eatery, 12-10: its own menu, not the family restaurant's - Larry's grilled rice balls, the
    #  Normal Gym's town; ordering the secret menu is still the Gym Test's)
    # (Chic Kebab's carts, G3 12-14: Bulbapedia's two dishes and prices, their first Meal Power in ours)
    "kebab": [("Pinchitos", 1200, "exp", None), ("Grilled Rice Balls", 950, "encounter", "FAIRY")],
    "treasure eatery": [("Grilled Rice Balls", 900, "encounter", "NORMAL"), ("Treasure Paella", 1200, "exp", None),
                        ("Golden Croquettes", 1000, "catch", None), ("Lemon Fritters", 800, "encounter", "FLYING")],
}
# (Blueberry Academy's Cafeteria, G5 12-14: Bulbapedia's four dishes and their BP prices; each gives the first of its
#  Meal Powers that we have - Pizza's Teensy / Raid and Shake's Item Drop / Title aren't ours, so theirs are our picks)
MENUS["bb cafeteria"] = [("Academy Pizza", 50, "encounter", "NORMAL"), ("Academy Shake", 100, "catch", None),
                         ("Academy Fries", 50, "exp", None), ("Academy Special", 150, "catch", None)]
BP_KINDS = {"bb cafeteria"}   # (paid in BP, as at Blueberry)
KINDS = {"sandwich shop": "sandwich", "restaurant": "family"}


# Scarlet's ten Meal Powers (G9 12-15, Bulbapedia's Sandwich page): a sandwich (src/world/paldea_sandwich.py) gives three,
# each with a level 1-3 and a type (Egg Power has none). A shop's dish is one power at no type - every type - as before.
NAMES = {"egg": "Egg Power", "catch": "Catching Power", "exp": "Exp. Point Power", "item": "Item Drop Power",
         "raid": "Raid Power", "title": "Title Power", "sparkling": "Sparkling Power", "humungo": "Humungo Power",
         "teensy": "Teensy Power", "encounter": "Encounter Power"}
CATCH_LV = {1: 1.1, 2: 1.25, 3: 2.0}     # (Bulbapedia's bonuses by level)
EXP_LV = {1: 1.1, 2: 1.3, 3: 1.5}
FORCE_LV = {1: 0.5, 2: 0.75, 3: 1.0}     # (Encounter Power: the chance its type is forced)
ITEM_LV = {1: 0.25, 2: 0.5, 3: 1.0}      # (Item Drop Power: the chance of one more)
EGG_LV = {1: 1.25, 2: 1.5, 3: 2.0}       # (Egg Power: Eggs hatch this much faster; the basket fills faster too)
SIZE_LV = {"humungo": {1: (128, 255), 2: (160, 255), 3: (192, 255)}, "teensy": {1: (0, 127), 2: (0, 95), 3: (0, 63)}}


def power_name(power, typ=None, level=None):
    base = NAMES.get(power, str(power))
    if power == "encounter" and level is None and typ:   # (a shop's dish, as it always read)
        return "Encounter Power: %s" % str(typ).title()
    out = base + (": %s" % str(typ).title() if typ and power != "egg" else "")
    return out + (" Lv. %d" % level if level else "")


def active(story):
    m = getattr(story, "meal", None)
    return m if isinstance(m, dict) and int(m.get("steps", 0) or 0) > 0 else None


def powers(story):
    """The powers going: [{"power", "level", "type"}] - a sandwich's three, or a shop dish's one (level 2, every type)."""
    m = active(story)
    if not m:
        return []
    if isinstance(m.get("powers"), list):
        return [p for p in m["powers"] if isinstance(p, dict)]
    return [{"power": m.get("power"), "level": None, "type": m.get("type") if m.get("power") == "encounter" else None}]


def _types_of(game, mon):
    if mon is None:
        return []
    try:
        from src.world.seasons import species_types
        return [str(t).upper() for t in (getattr(mon, "types", None) or species_types(game, getattr(mon, "id", 0)) or [])]
    except Exception:  # noqa: BLE001
        return []


def level_of(game, power, mon=None):
    """The level of `power` going that applies to mon (its type, or a power for every type): 0 if none. A shop dish: 2."""
    best = 0
    story = getattr(game, "story_manager", None)
    if story is None:
        return 0
    types = None
    for p in powers(story):
        if p.get("power") != power:
            continue
        t = p.get("type")
        if t and power != "egg" and power != "encounter":
            if types is None:
                types = _types_of(game, mon)
            if mon is not None and str(t).upper() not in types:
                continue
            if mon is None:
                continue
        best = max(best, int(p.get("level") or 2))
    return best


def _shop(story, power):
    return any(p.get("power") == power and p.get("level") is None for p in powers(story))


def encounter_power(game):
    """The Encounter Power's type and level going, or None: (TYPE, level)."""
    for p in powers(game.story_manager):
        if p.get("power") == "encounter" and p.get("type"):
            return str(p["type"]).upper(), int(p.get("level") or 2)
    return None


def type_power(game):
    """The Encounter Power's type going, or None."""
    got = encounter_power(game)
    return got[0] if got else None


def catch_mult(game, mon=None):
    story = getattr(game, "story_manager", None)
    if story is None:
        return 1.0
    if _shop(story, "catch"):
        return CATCH_MULT
    lv = level_of(game, "catch", mon)
    return CATCH_LV.get(lv, 1.0)


EXP_CHARM = 1.5   # (the Exp. Charm, Ogre Oustin's first prize - Scarlet / Violet; 12-09: every battle's XP passes through here)


def exp_mult(game, mon=None):
    story = getattr(game, "story_manager", None)
    charm = EXP_CHARM if story is not None and (getattr(story, "inventory", None) or {}).get("EXP_CHARM", 0) > 0 else 1.0
    if story is not None and _shop(story, "exp"):
        return EXP_MULT * charm
    return EXP_LV.get(level_of(game, "exp", mon), 1.0) * charm


def pick(game, make):
    """A wild Pokemon from make(): with an Encounter Power going, redrawn for one of its type (a shop dish: up to REDRAWS
    times; a sandwich's: at its level's chance, up to 12 draws)."""
    mon = make()
    want = encounter_power(game)
    if not want or mon is None:
        return mon
    typ, lv = want
    shop = _shop(game.story_manager, "encounter")
    if not shop and random.random() >= FORCE_LV.get(lv, 0.5):
        return mon
    for _ in range(REDRAWS if shop else 12):
        if typ in _types_of(game, mon):
            return mon
        again = make()
        if again is None:
            return mon
        mon = again
    return mon


def pick_id(game, draw):
    """As pick, for a pool that draws species numbers (a town's grass): draw() -> an id."""
    import types as _t
    got = pick(game, lambda: (lambda i: _t.SimpleNamespace(id=int(i)) if i else None)(draw()))
    return getattr(got, "id", None)


def size_roll(game, mon=None, rng=None):
    """A size for a Pokemon caught now: Humungo / Teensy Power for its type pull it big or small (Scarlet's ranges)."""
    from src.pokemon.data import roll_size, _SIZE_RNG
    for power in ("humungo", "teensy"):
        lv = level_of(game, power, mon)
        if lv:
            lo, hi = SIZE_LV[power][lv]
            return (rng or _SIZE_RNG).randint(lo, hi)
    return roll_size(rng)


def extra_shiny_rolls(game, mon):
    """Sparkling Power for its type: this many more shiny rolls (its level)."""
    return level_of(game, "sparkling", mon)


def extra_mark_rolls(game, mon):
    """Title Power for its type: this many more mark rolls."""
    return level_of(game, "title", mon)


def on_step(game):
    """One step walked: the meal wears down. The line to show when it wears off, else None."""
    story = game.story_manager
    m = active(story)
    if not m:
        return None
    m["steps"] = int(m["steps"]) - 1
    if m["steps"] <= 0:
        story.meal = None
        return "Your %s's power wore off." % m.get("dish", "meal")
    return None


def hud_line(story):
    m = active(story)
    if not m:
        return None
    if isinstance(m.get("powers"), list):   # (three powers: too long for the corner)
        return "%s: %d Meal Power%s (%d steps)" % (m.get("dish", "Meal"), len(m["powers"]), "" if len(m["powers"]) == 1 else "s", m["steps"])
    return "%s (%d steps)" % (power_name(m["power"], m.get("type")), m["steps"])


def menu(kind):
    kind = str(kind or "family").lower()
    return MENUS.get(kind) or MENUS.get(KINDS.get(kind, "family"))


def eat(story, dish, bp=False):
    """Buy and eat dish (a MENUS row): True if paid for (in BP when bp). The power replaces any meal going."""
    name, price, power, typ = dish
    if bp:
        from src.world import battle_points as bpl
        if bpl.bp(story) < price:
            return False
        bpl.add_bp(story, -price)
    elif int(getattr(story, "money", 0) or 0) < price:
        return False
    else:
        story.money -= price
    story.meal = {"dish": name, "power": power, "type": typ, "steps": STEPS}
    return True


def event(state, ev, lines, show):
    """A restaurant's counter: pick a dish, pay, eat - its power for the next STEPS steps."""
    from src.world.kalos_story import _pick
    story = state.game.story_manager
    dishes = menu(ev.get("meal"))
    shop = ev.get("shop") or "the counter"
    bp = str(ev.get("meal") or "").lower() in BP_KINDS

    def done(i):
        if i is None:
            return show(["Come back when you're hungry!"])
        d = dishes[i]
        old = active(story)
        if not eat(story, d, bp):
            return show(["You don't have enough %s for the %s." % ("BP" if bp else "money", d[0])])
        out = ["You ate the %s! It was delicious." % d[0],
               "%s for the next %d steps!" % (power_name(d[2], d[3]), STEPS)]
        if old:
            out.insert(1, "(It replaced your %s's power.)" % old.get("dish", "meal"))
        show(out)
    if bp:
        from src.world import battle_points as bpl
        rows = [("%s  %d BP  - %s" % (d[0].upper(), d[1], power_name(d[2], d[3])), i) for i, d in enumerate(dishes)]
        head = "MENU  (%d BP)" % bpl.bp(story)
    else:
        rows = [("%s  $%d  - %s" % (d[0].upper(), d[1], power_name(d[2], d[3])), i) for i, d in enumerate(dishes)]
        head = "MENU  ($%d)" % int(getattr(story, "money", 0) or 0)
    _pick(state, list(lines or ["Welcome to %s! What would you like?" % shop]), head, rows, done)
