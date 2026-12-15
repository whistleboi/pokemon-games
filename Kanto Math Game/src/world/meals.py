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


def power_name(power, typ=None):
    if power == "encounter":
        return "Encounter Power: %s" % str(typ or "").title()
    return {"catch": "Catching Power", "exp": "Exp. Point Power"}.get(power, str(power))


def active(story):
    m = getattr(story, "meal", None)
    return m if isinstance(m, dict) and int(m.get("steps", 0) or 0) > 0 else None


def type_power(game):
    m = active(game.story_manager)
    return m.get("type") if m and m.get("power") == "encounter" else None


def catch_mult(game):
    m = active(getattr(game, "story_manager", None))
    return CATCH_MULT if m and m.get("power") == "catch" else 1.0


EXP_CHARM = 1.5   # (the Exp. Charm, Ogre Oustin's first prize - Scarlet / Violet; 12-09: every battle's XP passes through here)


def exp_mult(game):
    story = getattr(game, "story_manager", None)
    m = active(story)
    charm = EXP_CHARM if story is not None and (getattr(story, "inventory", None) or {}).get("EXP_CHARM", 0) > 0 else 1.0
    return (EXP_MULT if m and m.get("power") == "exp" else 1.0) * charm


def pick(game, make):
    """A wild Pokemon from make(): with an Encounter Power going, redrawn up to REDRAWS times for one of its type."""
    mon = make()
    want = type_power(game)
    if not want or mon is None:
        return mon
    from src.world.seasons import species_types
    for _ in range(REDRAWS):
        if want in [str(t).upper() for t in (getattr(mon, "types", None) or species_types(game, getattr(mon, "id", 0)))]:
            return mon
        again = make()
        if again is None:
            return mon
        mon = again
    return mon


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
    return "%s (%d steps)" % (power_name(m["power"], m.get("type")), m["steps"]) if m else None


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
