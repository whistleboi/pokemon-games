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

# (dish, price, power, type): our own dishes, one power each (bakeries, delis and patisseries sell no meals in Scarlet)
MENUS = {
    "bakery": [("Seed Bread", 350, "encounter", "BUG"), ("Croissant", 350, "exp", None),
               ("Berry Bun", 400, "encounter", "GRASS")],
    "deli": [("Cured Ham Plate", 700, "encounter", "NORMAL"), ("Cheese Board", 650, "catch", None),
             ("Olive Mix", 500, "encounter", "GROUND")],
    "patisserie": [("Cream Puff", 500, "encounter", "FAIRY"), ("Chocolate Cake", 600, "exp", None),
                   ("Sugar Cookies", 450, "catch", None)],
}
# Scarlet's own menus (Paldea's sign-off 12-15; Bulbapedia's page for each chain and the Blueberry Academy Cafeteria): the
# dish, its price and its three Meal Powers - (power, type (None: every type), level).
MENUS.update({
    "family": [
        ("Dry Curry", 1800, [("humungo", "FAIRY", 1), ("raid", "GROUND", 1), ("catch", "WATER", 1)]),
        ("Chocolate-Vanilla Fruit Parfait", 1400, [("catch", "GROUND", 1), ("item", "DARK", 1), ("exp", "POISON", 1)]),
        ("Lemon Gelato", 900, [("item", "GHOST", 1), ("humungo", "ROCK", 1), ("exp", "NORMAL", 1)]),
        ("Caesar Salad", 1300, [("exp", "FLYING", 1), ("teensy", "NORMAL", 1), ("item", "FIRE", 1)]),
        ("Salisbury Steak with Fried Fixings", 1900, [("egg", None, 1), ("encounter", "FLYING", 1), ("catch", "FAIRY", 1)]),
    ],
    "kebab": [
        ("Pinchitos", 1200, [("item", "DARK", 1), ("teensy", "DRAGON", 1), ("exp", "ROCK", 1)]),
        ("Grilled Rice Balls", 950, [("encounter", "FAIRY", 1), ("teensy", "ELECTRIC", 1), ("egg", None, 1)]),
    ],
    "sandwich": [
        ("Zesty Sandwich", 1750, [("humungo", "PSYCHIC", 1), ("exp", "FIGHTING", 1), ("encounter", "WATER", 1)]),
        ("Jam Sandwich", 850, [("catch", "FIGHTING", 1), ("item", "PSYCHIC", 1), ("egg", None, 1)]),
        ("Tropical Sandwich", 1450, [("egg", None, 1), ("encounter", "FIGHTING", 1), ("catch", "DRAGON", 1)]),
        ("Marmalade Sandwich", 950, [("item", "FIGHTING", 1), ("catch", "ROCK", 1), ("egg", None, 1)]),
        ("Avocado Sandwich", 1200, [("exp", "DRAGON", 1), ("encounter", "ELECTRIC", 1), ("catch", "DARK", 1)]),
    ],
    "french": [
        ("Galette de la Maman", 3000, [("humungo", "DRAGON", 2), ("catch", "ELECTRIC", 1), ("raid", "FIRE", 1)]),
        ("Compote du Fils", 2800, [("egg", None, 2), ("exp", "FLYING", 1), ("encounter", "FAIRY", 1)]),
        ("Ratatouille du Grand-pere", 3600, [("item", "PSYCHIC", 2), ("encounter", "ICE", 1), ("catch", "ROCK", 1)]),
        ("Quiche de la Grand-mere", 3400, [("catch", "ICE", 2), ("exp", "FAIRY", 1), ("egg", None, 1)]),
        ("Pot-au-Feu de la Fille", 3800, [("teensy", "STEEL", 2), ("item", "FIRE", 1), ("exp", "FLYING", 1)]),
    ],
    "spanish bar": [
        ("Paella de Paldea", 1800, [("humungo", "DARK", 1), ("egg", None, 1), ("item", "WATER", 1)]),
        ("Fruit Punch", 950, [("catch", "PSYCHIC", 1), ("encounter", "FAIRY", 1), ("teensy", "WATER", 1)]),
        ("Escalivada", 1500, [("raid", "ICE", 1), ("encounter", "DRAGON", 1), ("exp", "PSYCHIC", 1)]),
        ("Potato Tortilla", 1600, [("item", "POISON", 1), ("humungo", "GRASS", 1), ("egg", None, 1)]),
        ("Klawf al Ajillo", 1500, [("catch", "ELECTRIC", 1), ("exp", "ROCK", 1), ("raid", "FAIRY", 1)]),
    ],
    "chinese": [
        ("Mapo Tofu", 1700, [("encounter", "FIRE", 1), ("item", "FLYING", 1), ("teensy", "PSYCHIC", 1)]),
        ("Annin Tofu", 900, [("egg", None, 1), ("raid", "GHOST", 1), ("teensy", "ICE", 1)]),
        ("Pickled Toedscool and Cucumber", 950, [("teensy", "GHOST", 1), ("egg", None, 1), ("item", "ROCK", 1)]),
        ("Pepper Steak", 1700, [("item", "POISON", 1), ("teensy", "GRASS", 1), ("egg", None, 1)]),
        ("Ramen", 1600, [("humungo", "GROUND", 1), ("catch", "NORMAL", 1), ("raid", "DARK", 1)]),
    ],
    "crepes": [
        ("Strawberry Chocolate Crepe", 950, [("raid", "WATER", 1), ("catch", "FAIRY", 1), ("egg", None, 1)]),
        ("Strawberry Whipped Cream Crepe", 950, [("exp", "GROUND", 1), ("humungo", "ICE", 1), ("encounter", "ELECTRIC", 1)]),
        ("Chocolate Banana Crepe", 900, [("egg", None, 1), ("encounter", "WATER", 1), ("teensy", "STEEL", 1)]),
    ],
    "cafe": [
        ("Spicy Potatoes", 1450, [("encounter", "DRAGON", 1), ("teensy", "DARK", 1), ("exp", "GRASS", 1)]),
        ("Alfajores", 950, [("raid", "PSYCHIC", 1), ("catch", "STEEL", 1), ("humungo", "DARK", 1)]),
        ("Lemon Soda", 900, [("teensy", "DARK", 1), ("egg", None, 1), ("exp", "WATER", 1)]),
        ("Coffee", 850, [("item", "WATER", 1), ("exp", "GRASS", 1), ("humungo", "STEEL", 1)]),
        ("Quesadilla", 1600, [("catch", "DRAGON", 1), ("egg", None, 1), ("teensy", "GRASS", 1)]),
    ],
    "seafood": [
        ("Seafood Pinchos", 1500, [("encounter", "WATER", 1), ("raid", "DARK", 1), ("exp", "GHOST", 1)]),
        ("Arroz con Leche", 950, [("item", "STEEL", 1), ("catch", "GRASS", 1), ("humungo", "GROUND", 1)]),
        ("Ceviche", 1300, [("humungo", "BUG", 1), ("exp", "FIGHTING", 1), ("item", "GROUND", 1)]),
        ("Smoked Fillet with Herbs", 1400, [("egg", None, 1), ("teensy", "GHOST", 1), ("exp", "FAIRY", 1)]),
        ("Seafood Pasta", 1600, [("teensy", "GRASS", 1), ("item", "ROCK", 1), ("raid", "FLYING", 1)]),
    ],
    "churros": [
        ("Churro", 850, [("exp", "PSYCHIC", 1), ("catch", "GROUND", 1), ("teensy", "FIRE", 1)]),
        ("Chocolate Churro", 950, [("encounter", "PSYCHIC", 1), ("item", "BUG", 1), ("raid", "NORMAL", 1)]),
        ("Cinnamon Churro", 900, [("catch", "DRAGON", 1), ("egg", None, 1), ("teensy", "GRASS", 1)]),
    ],
    "ice cream": [
        ("Mint Chocolate Ice Cream", 950, [("raid", "FAIRY", 1), ("humungo", "STEEL", 1), ("egg", None, 1)]),
        ("Fizzy Ice Cream", 900, [("exp", "NORMAL", 1), ("catch", "WATER", 1), ("humungo", "FIRE", 1)]),
        ("Strawberry Ice Cream", 900, [("egg", None, 1), ("exp", "WATER", 1), ("raid", "ROCK", 1)]),
        ("Mango Ice Cream", 900, [("teensy", "NORMAL", 1), ("raid", "DRAGON", 1), ("catch", "ELECTRIC", 1)]),
        ("Nacli Salt Ice Cream", 900, [("humungo", "ICE", 1), ("item", "GRASS", 1), ("catch", "DARK", 1)]),
        ("Teriyaki Ice Cream", 1150, [("item", "BUG", 1), ("raid", "FIGHTING", 1), ("egg", None, 1)]),
    ],
    "sushi": [
        ("Four-Piece Sushi (Flower Set)", 2000, [("catch", "STEEL", 1), ("exp", "BUG", 1), ("teensy", "DRAGON", 1)]),
        ("Four-Piece Sushi (Bird Set)", 2000, [("teensy", "ELECTRIC", 1), ("catch", "DRAGON", 1), ("raid", "GRASS", 1)]),
        ("Four-Piece Sushi (Wind Set)", 2000, [("item", "ROCK", 1), ("teensy", "ICE", 1), ("exp", "BUG", 1)]),
        ("Four-Piece Sushi (Moon Set)", 2000, [("exp", "FIGHTING", 1), ("raid", "GROUND", 1), ("egg", None, 1)]),
        ("Miso Soup", 900, [("humungo", "FLYING", 1), ("item", "WATER", 1), ("catch", "ICE", 1)]),
        ("Exclusive Four-Piece Sushi (Frost Set)", 4000, [("raid", "WATER", 2), ("egg", None, 1), ("item", "STEEL", 1)]),
        ("Exclusive Four-Piece Sushi (Graupel Set)", 4000, [("exp", "BUG", 2), ("teensy", "PSYCHIC", 1), ("raid", "ELECTRIC", 1)]),
        ("Exclusive Four-Piece Sushi (Hail Set)", 4000, [("item", "DRAGON", 2), ("egg", None, 1), ("teensy", "ELECTRIC", 1)]),
        ("Exclusive Four-Piece Sushi (Sleet Set)", 4000, [("humungo", "STEEL", 2), ("exp", "POISON", 1), ("raid", "ROCK", 1)]),
        ("Consomme", 3500, [("catch", "GHOST", 2), ("humungo", "WATER", 1), ("encounter", "FIRE", 1)]),
    ],
    "treasure eatery": [
        ("Mustard Rice Ball", 750, [("exp", "ROCK", 1), ("catch", "ICE", 1), ("humungo", "ELECTRIC", 1)]),
        ("Sweet Adzuki Bean Soup", 800, [("exp", "NORMAL", 1), ("item", "STEEL", 1), ("encounter", "POISON", 1)]),
        ("Homemade Umeboshi", 500, [("teensy", "FIRE", 1), ("exp", "GHOST", 1), ("egg", None, 1)]),
        ("Bitter Melon Stir-Fry", 950, [("item", "GROUND", 1), ("humungo", "GHOST", 1), ("encounter", "ROCK", 1)]),
        ("Soba Noodle Soup", 920, [("egg", None, 1), ("encounter", "FIRE", 1), ("raid", "GRASS", 1)]),
    ],
})
# (Blueberry Academy's Cafeteria: in BP, its powers for every type)
MENUS["bb cafeteria"] = [
    ("Academy Pizza", 50, [("teensy", None, 2), ("raid", None, 1)]),
    ("Academy Shake", 100, [("item", None, 2), ("title", None, 1)]),
    ("Academy Fries", 50, [("humungo", None, 2), ("exp", None, 1)]),
    ("Academy Special", 150, [("catch", None, 2), ("egg", None, 1), ("sparkling", None, 1)])]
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


def corner_rows(story):
    """The meal going, for the walked maps' left band: [the dish, its steps left, then each power]; [] with none."""
    m = active(story)
    if not m:
        return []
    return [str(m.get("dish", "Meal")), "%d steps left" % m["steps"]] + [
        power_name(p.get("power"), p.get("type"), p.get("level")) for p in powers(story)]


def draw_corner(game, screen, x, top, width=276):
    """The meal going, under the small map in the walked maps' left band (sign-off 12-15: only the old menu screens said it).
    Moved up, over the small map's foot, where a tall map leaves no room above the CAMERA button."""
    rows = corner_rows(game.story_manager)
    if not rows:
        return None
    import pygame
    font = game.assets.fonts["small"]
    lh = font.get_linesize() + 2
    h = lh * len(rows) + 14
    r = pygame.Rect(x, min(top, game.height - 100 - h), min(width, max(font.size(t)[0] for t in rows) + 24), h)
    shade = pygame.Surface(r.size, pygame.SRCALPHA)
    shade.fill((10, 14, 24, 215))
    screen.blit(shade, r.topleft)
    pygame.draw.rect(screen, (240, 150, 90), r, 2, border_radius=8)
    for i, t in enumerate(rows):
        while font.size(t)[0] > r.w - 20 and len(t) > 4:
            t = t[:-2].rstrip() + "."
        screen.blit(font.render(t, True, (250, 220, 110) if i == 0 else (235, 238, 245)), (r.x + 12, r.y + 7 + i * lh))
    return r


def dish_powers(dish):
    """A MENUS row's powers as they read: ["Egg Power Lv. 1", ...]."""
    if isinstance(dish[2], list):
        return [power_name(p, t, lv) for p, t, lv in dish[2]]
    return [power_name(dish[2], dish[3])]


def menu(kind):
    kind = str(kind or "family").lower()
    return MENUS.get(kind) or MENUS.get(KINDS.get(kind, "family"))


def eat(story, dish, bp=False):
    """Buy and eat dish (a MENUS row): True if paid for (in BP when bp). The power replaces any meal going."""
    name, price = dish[0], dish[1]
    if bp:
        from src.world import battle_points as bpl
        if bpl.bp(story) < price:
            return False
        bpl.add_bp(story, -price)
    elif int(getattr(story, "money", 0) or 0) < price:
        return False
    else:
        story.money -= price
    if isinstance(dish[2], list):   # (Scarlet's dishes: three powers, as a sandwich's)
        story.meal = {"dish": name, "powers": [{"power": p, "type": t, "level": lv} for p, t, lv in dish[2]], "steps": STEPS}
    else:
        story.meal = {"dish": name, "power": dish[2], "type": dish[3], "steps": STEPS}
    return True


def event(state, ev, lines, show):
    """A restaurant's counter: pick a dish, pay, eat - its power for the next STEPS steps."""
    from src.world.kalos_story import _pick
    story = state.game.story_manager
    dishes = menu(ev.get("meal"))
    shop = ev.get("shop") or "the counter"
    bp = str(ev.get("meal") or "").lower() in BP_KINDS

    def cost(d):
        return "%d BP" % d[1] if bp else "$%d" % d[1]

    def menu_page(say=()):
        if bp:
            from src.world import battle_points as bpl
            head = "MENU  (%d BP)" % bpl.bp(story)
        else:
            head = "MENU  ($%d)" % int(getattr(story, "money", 0) or 0)
        _pick(state, list(say), head, [("%s  %s" % (d[0], cost(d)), i) for i, d in enumerate(dishes)], chose)

    def chose(i):   # (its powers first, then buy it or look on)
        if i is None:
            return show(["Come back when you're hungry!"])
        d = dishes[i]
        _pick(state, ["%s, %s: %s." % (d[0], cost(d), ", ".join(dish_powers(d)))], d[0].upper(),
              [("EAT  %s" % cost(d), True), ("BACK TO THE MENU", False)], lambda yes: done(d) if yes else menu_page())

    def done(d):
        old = active(story)
        if not eat(story, d, bp):
            return show(["You don't have enough %s for the %s." % ("BP" if bp else "money", d[0])])
        out = ["You ate the %s! It was delicious." % d[0],
               "%s for the next %d steps!" % (", ".join(dish_powers(d)), STEPS)]
        if old:
            out.insert(1, "(It replaced your %s's power.)" % old.get("dish", "meal"))
        show(out)
    menu_page(lines or ["Welcome to %s! What would you like?" % shop])
