"""Curry as Sword / Shield cook it (Galar canon gap G15, batch 1, 12-15 - Bulbapedia's "Curry").

- Up to ten Berries (at least one) and at most one key ingredient. The ingredient names the curry (24 of them, or none:
  plain curry; the Gigantamix makes the Gigantamax Curry, whatever the Berries); the Berries' strongest flavour gives its
  taste - Spicy, Dry, Sweet, Bitter or Sour (a tie for the top, or no flavour: plain - ours, the page doesn't say).
  6 tastes x 25 = 150 kinds, + the Gigantamax Curry = the Curry Dex's 151, numbered as Bulbapedia's table.
- Rarity (Bulbapedia's table): friendship gained = half the Berries' total rarity, rounded up; Exp. = 6 x the ingredient's
  rarity + the Berries' total, at most 50 - here that many fiftieths of a level, scaled by the taste rating (the page's
  multiplier isn't given: ours).
- The taste rating (Koffing, Wobbuffet, Milcery, Copperajah, Charizard Class) from how the cooking went: HP 1/4, 1/2,
  then full with status cured, then PP too.
- The Curry Dex: each kind's best rating, where, when and with whom it was first cooked (story flag "gl_curry_dex").
"""
import datetime
import math

FLAVOURS = ("SPICY", "DRY", "SWEET", "BITTER", "SOUR")
TASTE_WORD = {None: "", "SPICY": "Spicy ", "DRY": "Dry ", "SWEET": "Sweet ", "BITTER": "Bitter ", "SOUR": "Sour "}
# (key ingredient, its curry's word, rarity) in the Curry Dex's order
INGREDIENTS = [
    ("SAUSAGES", "Sausage", 2), ("BOBS_FOOD_TIN", "Juicy", 3), ("BACHS_FOOD_TIN", "Rich", 3),
    ("TIN_OF_BEANS", "Bean Medley", 2), ("BREAD", "Toast", 1), ("PASTA", "Pasta", 1),
    ("MIXED_MUSHROOMS", "Mushroom Medley", 2), ("SMOKE_POKE_TAIL", "Smoked-Tail", 4), ("LARGE_LEEK", "Leek", 4),
    ("FANCY_APPLE", "Apple", 4), ("BRITTLE_BONES", "Bone", 3), ("PACK_OF_POTATOES", "Plenty-of-Potato", 2),
    ("PUNGENT_ROOT", "Herb Medley", 3), ("SALAD_MIX", "Salad", 2), ("FRIED_FOOD", "Fried-Food", 1),
    ("BOILED_EGG", "Boiled-Egg", 4), ("FRUIT_BUNCH", "Tropical", 4), ("MOOMOO_CHEESE", "Cheese-Covered", 4),
    ("SPICE_MIX", "Seasoned", 2), ("FRESH_CREAM", "Whipped-Cream", 3), ("PACKAGED_CURRY", "Decorative", 3),
    ("COCONUT_MILK", "Coconut", 3), ("INSTANT_NOODLES", "Instant-Noodle", 1), ("PRECOOKED_BURGER", "Burger-Steak", 1)]
GIGANTAMIX, GIGANTAMIX_RARITY = "GIGANTAMIX", 10
KEYS = [k for k, _w, _r in INGREDIENTS] + [GIGANTAMIX]
RARITY = dict([(k, r) for k, _w, r in INGREDIENTS] + [(GIGANTAMIX, GIGANTAMIX_RARITY)])
_BR = {1: "CHERI CHESTO PECHA RAWST ASPEAR LEPPA ORAN PERSIM", 2: "LUM SITRUS FIGY WIKI MAGO AGUAV IAPAPA",
       3: "POMEG KELPSY QUALOT HONDEW GREPA TAMATO",
       5: "OCCA PASSHO WACAN RINDO YACHE CHOPLE KEBIA SHUCA COBA PAYAPA TANGA CHARTI KASIB HABAN COLBUR BABIRI CHILAN ROSELI",
       10: "LIECHI GANLON SALAC PETAYA APICOT KEE MARANGA", 15: "LANSAT", 20: "ENIGMA MICLE CUSTAP JABOCA ROWAP",
       30: "STARF"}
BERRY_RARITY = {b + "_BERRY": r for r, names in _BR.items() for b in names.split()}
MAX_BERRIES = 10
CLASSES = ("Koffing", "Wobbuffet", "Milcery", "Copperajah", "Charizard")
CLASS_EXP = (0.2, 0.4, 0.6, 0.8, 1.0)   # (ours)
CLASS_HP = (0.25, 0.5, 1.0, 1.0, 1.0)
DEX = "gl_curry_dex"
DEX_SIZE = 151


def berry_rarity(b):
    return BERRY_RARITY.get(b, 1)   # (a Berry the page doesn't list - Galar has none of them: 1)


def usable_berries(story):
    from src.pokemon.poffin import BERRIES
    return sorted(k for k, n in story.inventory.items() if n and (k in BERRY_RARITY or k in BERRIES) and k.endswith("_BERRY"))


def taste(berries):
    """The Berries' strongest flavour, or None (a tie at the top, or no flavour)."""
    from src.pokemon.poffin import BERRIES
    tot = {f: 0 for f in FLAVOURS}
    for b in berries:
        for f, v in (BERRIES.get(b) or {}).items():
            if f in tot:
                tot[f] += v
    top = max(tot.values())
    best = [f for f, v in tot.items() if v == top]
    return best[0] if top > 0 and len(best) == 1 else None


def kind(ingredient, berries):
    """(Curry Dex number, name)."""
    if ingredient == GIGANTAMIX:
        return 151, "Gigantamax Curry"
    t = taste(berries)
    row = 0 if ingredient is None else 1 + [k for k, _w, _r in INGREDIENTS].index(ingredient)
    word = "" if ingredient is None else dict((k, w) for k, w, _r in INGREDIENTS)[ingredient] + " "
    return row * 6 + 1 + (0 if t is None else 1 + FLAVOURS.index(t)), "%s%sCurry" % (TASTE_WORD[t], word)


def exp_points(ingredient, berries):
    return min(50, 6 * (RARITY.get(ingredient, 0) if ingredient else 0) + sum(berry_rarity(b) for b in berries))


def friendship(berries):
    return math.ceil(sum(berry_rarity(b) for b in berries) / 2)


def rating(score, most):
    """The taste rating (0 Koffing .. 4 Charizard) from score out of most."""
    share = score / max(1, most)
    return 4 if share >= 0.95 else 3 if share >= 0.75 else 2 if share >= 0.5 else 1 if share >= 0.25 else 0


def eat(game, ingredient, berries, cls):
    """Every Pokemon in your party eats: HP / status / PP by the rating, friendship, Exp. Returns the lines."""
    from src.pokemon import moves as movelib, items
    from src.world import levels
    story = game.story_manager
    lines = []
    cap = levels.xp_cap(story)
    share = exp_points(ingredient, berries) / 50.0 * CLASS_EXP[cls]
    for p in story.player_team:
        if not p or getattr(p, "is_egg", False):
            continue
        items.friend_gain(p, friendship(berries))
        if share > 0 and p.level < cap:
            old = p.level
            if p.gain_xp(max(1, math.ceil(p.xp_to_next * share)), cap):
                lines.append(f"{p.display_name.upper()} grew to Lv {p.level}!")
                lines.extend(movelib.learn_new_moves(game, p, old))
        top = p.get_max_hp()
        if CLASS_HP[cls] >= 1.0:
            p.current_hp = top
            p.cure_status()
        else:
            p.current_hp = min(top, p.current_hp + int(top * CLASS_HP[cls]))
        if cls >= 3:
            p.pp = {}
    return lines


def dex(story):
    return story.story_flags.setdefault(DEX, {})


def record(story, no, cls, partner=None, today=None):
    """Into the Curry Dex: a new kind (True), or a better rating for one already there."""
    d = dex(story)
    key = str(no)
    new = key not in d
    if new:
        d[key] = {"best": cls, "area": story.current_area_key, "date": today or datetime.date.today().isoformat(),
                  "with": partner}
    else:
        d[key]["best"] = max(int(d[key].get("best", 0)), cls)
    return new


def name_of(no):
    if no == 151:
        return "Gigantamax Curry"
    row, col = (no - 1) // 6, (no - 1) % 6
    t = None if col == 0 else FLAVOURS[col - 1]
    word = "" if row == 0 else INGREDIENTS[row - 1][1] + " "
    return "%s%sCurry" % (TASTE_WORD[t], word)
