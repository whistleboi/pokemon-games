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
Batch 2 (12-15): Pokemon that join after curry, item gifts, the Ingredients Sellers, the Master Dojo's fridge, the
Camping King's golden tools, the Gigantamix from Wild Area raids; map people: event() ({"world": "galar_curry", "who"}).
"""
import datetime
import math
import random as random_mod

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


def eat(game, ingredient, berries, cls, more=0.0):
    """Every Pokemon in your party eats: HP / status / PP by the rating, friendship, Exp. Returns the lines.
    more: the Exp. is that share greater (cooking with others: src/world/galar_camps.py)."""
    from src.pokemon import moves as movelib, items
    from src.world import levels
    story = game.story_manager
    lines = []
    cap = levels.xp_cap(story)
    share = exp_points(ingredient, berries) / 50.0 * CLASS_EXP[cls] * (1.0 + more)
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


# ---------------------------------------------------------------- batch 2 (12-15): after the curry, the sellers, the fridge
# Pokemon that join after curry (Bulbapedia): mainland routes with land encounters only - not the Wild Area, the Isle of
# Armor or the Crown Tundra; the chance by the rating; it needs a Poke / Great / Ultra Ball (used: the first of those you
# have); it comes with the Curry Mark. The game draws it from the area's hidden pool: here the route's own wild pool.
JOIN_CHANCE = (0.01, 0.05, 0.15, 0.20, 0.25)
JOIN_AREAS = {"GALAR_ROUTE_%d" % n for n in range(1, 11)} | {"GALAR_ROUTE_2_LAKESIDE"}
JOIN_BALLS = ("POKE_BALL", "GREAT_BALL", "ULTRA_BALL")
# Item gifts: a Pokemon of yours gives one at 1 / 2 / 3 / 4 / 5 % once its friendship is 80 / 130 / 180 / 220 / 255.
GIFT_AT = ((255, 0.05), (220, 0.04), (180, 0.03), (130, 0.02), (80, 0.01))
_R1 = ["CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "RAWST_BERRY", "ASPEAR_BERRY", "LEPPA_BERRY", "ORAN_BERRY", "PERSIM_BERRY"]
_R2 = ["LUM_BERRY", "SITRUS_BERRY", "FIGY_BERRY", "WIKI_BERRY", "MAGO_BERRY", "AGUAV_BERRY", "IAPAPA_BERRY"]
# The pools, Bulbapedia's per place (a Wild Area map holds several of its places: their lists together - ours), weights as
# the page gives them (most 10).
_BALLS = {"most": {"POTION": 10, "POKE_BALL": 10},
          "r6": {"POTION": 10, "POKE_BALL": 10, "GREAT_BALL": 5},
          "wn": {"SUPER_POTION": 10, "GREAT_BALL": 10},
          "r9": {"SUPER_POTION": 10, "HYPER_POTION": 10, "GREAT_BALL": 10, "ULTRA_BALL": 10},
          "r78": {"SUPER_POTION": 10, "HYPER_POTION": 5, "POKE_BALL": 5, "GREAT_BALL": 10, "ULTRA_BALL": 5},
          "glim": {"SUPER_POTION": 10, "HYPER_POTION": 5, "POKE_BALL": 10, "GREAT_BALL": 10}}
_VAL = {"most": {"TINY_MUSHROOM": 10, "BIG_MUSHROOM": 5}, "weald": {"TINY_MUSHROOM": 10, "BIG_MUSHROOM": 10, "BALM_MUSHROOM": 5},
        "glim": {"TINY_MUSHROOM": 5, "BIG_MUSHROOM": 10, "BALM_MUSHROOM": 5}, "r8": {"TINY_MUSHROOM": 5, "BIG_MUSHROOM": 10},
        "r9": {"BIG_MUSHROOM": 10, "PEARL": 5, "BIG_PEARL": 10, "STARDUST": 10, "STAR_PIECE": 10},
        "r7": {"TINY_MUSHROOM": 10, "BIG_MUSHROOM": 5, "BALM_MUSHROOM": 5}, "r6": {"TINY_MUSHROOM": 10, "BIG_MUSHROOM": 5, "RARE_BONE": 2},
        "wa": {"TINY_MUSHROOM": 10, "BIG_MUSHROOM": 5, "PEARL": 5, "BIG_PEARL": 2}, "none": {}}
_W5 = {"MIXED_MUSHROOMS", "BRITTLE_BONES", "FRESH_CREAM", "PACKAGED_CURRY"}
_ING = {   # (Bulbapedia's Itemlist: where each ingredient is a gift)
    "GALAR_ROUTE_1": "BREAD PASTA", "GALAR_ROUTE_2": "BREAD PASTA", "GALAR_ROUTE_2_LAKESIDE": "BREAD PASTA",
    "GALAR_ROUTE_3": "INSTANT_NOODLES PRECOOKED_BURGER", "GALAR_ROUTE_4": "INSTANT_NOODLES PRECOOKED_BURGER",
    "GALAR_ROUTE_5": "MIXED_MUSHROOMS", "GALAR_ROUTE_6": "SAUSAGES PACK_OF_POTATOES",
    "GALAR_ROUTE_7": "SPICE_MIX PACKAGED_CURRY", "GALAR_ROUTE_8": "BRITTLE_BONES SALAD_MIX FRESH_CREAM TIN_OF_BEANS",
    "GALAR_ROUTE_9": "TIN_OF_BEANS FRESH_CREAM PUNGENT_ROOT COCONUT_MILK", "GALAR_ROUTE_10": "BRITTLE_BONES FRESH_CREAM",
    "SLUMBERING_WEALD": "LARGE_LEEK", "GALAR_MINE": "SPICE_MIX", "GLIMWOOD_TANGLE": "TIN_OF_BEANS",
    "WILD_AREA": "TIN_OF_BEANS MIXED_MUSHROOMS PASTA FRIED_FOOD INSTANT_NOODLES PRECOOKED_BURGER",
    "WILD_AREA_NORTH": "TIN_OF_BEANS MIXED_MUSHROOMS BREAD PASTA BRITTLE_BONES PACK_OF_POTATOES SALAD_MIX FRIED_FOOD "
                       "SPICE_MIX PACKAGED_CURRY INSTANT_NOODLES PRECOOKED_BURGER"}
_PLACE = {"GALAR_ROUTE_6": ("r6", "r6"), "WILD_AREA_NORTH": ("wn", "most"), "GALAR_ROUTE_9": ("r9", "r9"),
          "GALAR_ROUTE_7": ("r78", "r7"), "GALAR_ROUTE_8": ("r78", "r8"), "GLIMWOOD_TANGLE": ("glim", "glim"),
          "SLUMBERING_WEALD": ("most", "weald"), "GALAR_ROUTE_10": ("r9", "none"), "WILD_AREA": ("most", "wa")}


def gift_pool(area):
    """{item: weight} for an area (Bulbapedia's Item gifts; an Isle / Tundra camp: the 'most locations' lists + Bread, Pasta)."""
    balls, val = _PLACE.get(area, ("most", "most"))
    pool = {b: 10 for b in _R1}
    if area in ("GALAR_ROUTE_7", "GALAR_ROUTE_8", "GALAR_ROUTE_9", "GALAR_ROUTE_10", "GLIMWOOD_TANGLE"):
        pool.update({b: 10 for b in _R2})
    pool.update(_BALLS[balls])
    pool.update(_VAL[val])
    ing = _ING.get(area) or ("BREAD PASTA" if str(area).startswith(("ISLE", "CROWN")) else "")
    for k in ing.split():
        pool[k] = 1 if k == "LARGE_LEEK" else 5 if k in _W5 else 10
    return pool


def gift(story, rng=random_mod):
    """After the curry: maybe one of your Pokemon brings you something. (name, item) given, or None."""
    for p in story.player_team:
        if not p or getattr(p, "is_egg", False):
            continue
        f = int(getattr(p, "friendship", 0) or 0)
        chance = next((c for at, c in GIFT_AT if f >= at), 0)
        if chance and rng.random() < chance:
            pool = gift_pool(story.current_area_key)
            keys = sorted(pool)
            item = rng.choices(keys, [pool[k] for k in keys])[0]
            story.add_item(item, 1)
            return p.display_name, item
    return None


def joiner(game, cls, rng=random_mod):
    """After the curry on a mainland route: maybe a wild Pokemon smelled it and joins you. Returns lines (or [])."""
    from src.pokemon.data import Pokemon, roll_size
    from src.world import levels, galar_marks
    story = game.story_manager
    area = story.current_area_key
    ball = next((b for b in JOIN_BALLS if story.inventory.get(b, 0) > 0), None)
    if area not in JOIN_AREAS or ball is None or rng.random() >= JOIN_CHANCE[cls]:
        return []
    a = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area, {})
    pool = game.loader.area_data.get(a.get("wild_pool_percentages") or "", {}) or {}
    if not pool:
        return []
    keys = sorted(pool)
    pid = int(rng.choices(keys, [float(pool[k]) for k in keys])[0])
    mon = Pokemon(game.loader.fetch_specific(pid), game.assets, size_mult=2.5)
    mon.level = max(1, int(levels.wild_level(game, area)))
    mon.current_hp = mon.get_max_hp()
    mon.caught_region, mon.caught_area, mon.caught_level, mon.caught_ball = story.get_current_region(), area, mon.level, ball
    mon.size = roll_size()
    mon.ribbons = list(getattr(mon, "ribbons", None) or []) + [galar_marks.mark_key("CURRY")]
    story.inventory[ball] -= 1
    if story.inventory[ball] <= 0:
        del story.inventory[ball]
    name = mon.display_name.upper()
    lines = ["Oh? A wild %s was drawn in by the smell of the curry!" % name,
             "%s seems to want to join you! It hopped into a %s." % (name, ball.replace("_", " ").title().replace("Poke", "Poke"))]
    story.catch_counts[str(mon.id)] = story.catch_counts.get(str(mon.id), 0) + 1
    if len([p for p in story.player_team if p]) < 6:
        story.player_team.append(mon)
    else:
        story.deposit_to_pc(mon)
        lines.append("%s was sent to the PC." % name)
    game.data.mark_seen(mon.id)
    game.data.add_pokemon(mon)
    return lines


# The Ingredients Sellers (Bulbapedia): their stock changes daily. Rolling Fields: three from the $150 pool, two or three
# from the $400, up to one from the $950; Hammerlocke Hills: three $400, two or three $950, up to one $2,200; Fields of
# Honor: four to six from those same three pools (ours: two, one or two, up to one... as the Hills, one fewer at times).
P150 = ["BREAD", "FRIED_FOOD", "INSTANT_NOODLES", "PASTA", "PRECOOKED_BURGER"]
P400 = ["MIXED_MUSHROOMS", "PACK_OF_POTATOES", "SALAD_MIX", "SAUSAGES", "SPICE_MIX", "TIN_OF_BEANS"]
P950 = ["BOBS_FOOD_TIN", "BACHS_FOOD_TIN", "BRITTLE_BONES", "COCONUT_MILK", "FRESH_CREAM", "PACKAGED_CURRY"]
P2200 = ["BOILED_EGG", "FRUIT_BUNCH", "MOOMOO_CHEESE", "SMOKE_POKE_TAIL"]
SELLERS = {"rolling": ((P150, 150), (P400, 400), (P950, 950)), "hills": ((P400, 400), (P950, 950), (P2200, 2200)),
           "honor": ((P400, 400), (P950, 950), (P2200, 2200))}


def _version_ok(story, k):
    v = str(story.story_flags.get("galar_version") or "SHIELD").upper()
    return not ((k == "BOBS_FOOD_TIN" and v != "SWORD") or (k == "BACHS_FOOD_TIN" and v == "SWORD"))


def today():
    return datetime.date.today().isoformat()


def stock(story, seller, day=None):
    """Today's [(item, price)] for a seller (the same all day: a roll seeded by the day and the seller)."""
    rng = random_mod.Random("%s:%s" % (day or today(), seller))
    (a, pa), (b, pb), (c, pc) = SELLERS[seller]
    take = lambda pool, n: rng.sample([k for k in pool if _version_ok(story, k)], n)   # noqa: E731
    out = [(k, pa) for k in take(a, 3 if seller != "honor" else rng.randint(2, 3))]
    out += [(k, pb) for k in take(b, rng.randint(2, 3))]
    out += [(k, pc) for k in take(c, rng.randint(0, 1))]
    return out


# The Master Dojo's refrigerator (after 100,000 W are given to Honey - G13's donations): up to five a day of these.
FRIDGE = ["SAUSAGES", "LARGE_LEEK", "FRUIT_BUNCH", "MOOMOO_CHEESE"]
FRIDGE_DAY, FRIDGE_MAX, FRIDGE_WATTS = "gl_fridge_day", 5, 100000


def fridge(story, rng=random_mod):
    """Take what's in the fridge today: [(item, n)] (empty once taken today, or before the 100,000 W)."""
    from src.world import galar_dojo
    if galar_dojo.donated(story) < FRIDGE_WATTS or story.story_flags.get(FRIDGE_DAY) == today():
        return []
    story.story_flags[FRIDGE_DAY] = today()
    got = {}
    for _ in range(rng.randint(1, FRIDGE_MAX)):
        k = rng.choice(FRIDGE)
        got[k] = got.get(k, 0) + 1
    for k, n in got.items():
        story.add_item(k, n)
    return sorted(got.items())


# The Camping King (East Lake Axewell): all 151 in the Curry Dex -> golden cooking things (a look: the camp's pot and
# ladle drawn gold, flag "gl_curry_gold").
GOLD = "gl_curry_gold"
GIGANTAMIX_CHANCE = 0.1   # (a won Wild Area Max Raid; Bulbapedia gives no rate - ours)


def raid_gigantamix(story, rng=random_mod):
    if story.current_area_key not in ("WILD_AREA", "WILD_AREA_NORTH") or rng.random() >= GIGANTAMIX_CHANCE:
        return []
    story.add_item(GIGANTAMIX, 1)
    return ["You found a Gigantamix in the den!"]


def label(k):
    from src.pokemon import forms
    return {"BOBS_FOOD_TIN": "Bob's Food Tin", "BACHS_FOOD_TIN": "Bach's Food Tin",
            "SMOKE_POKE_TAIL": "Smoke-Poke Tail"}.get(k) or forms.item_label(k)


def event(state_, ev, lines, show):
    from src.world import galar_jobs
    game = state_.game
    story = game.story_manager
    who = ev.get("who")
    say = lambda ls: galar_jobs._say(state_, ls)   # noqa: E731
    if who in SELLERS:
        def buy(v):
            if v is None:
                return say(["Ingredients Seller: Give us another visit tomorrow!"])
            k, price = v
            if story.money < price:
                return say(["Ingredients Seller: That's $%d - you're a bit short, I'm afraid." % price])
            if not story.has_room(k):
                return say(["(Your Bag can't hold any more %s.)" % label(k)])
            story.money -= price
            story.add_item(k, 1)
            say(["Ingredients Seller: And here you are! Cook up something scrummy, won't you?",
                 "You got a %s! ($%d left.)" % (label(k), story.money)])
        rows = [("%s  $%s" % (label(k).upper(), format(p, ",")), (k, p)) for k, p in stock(story, who)]
        return galar_jobs._pick(state_, "INGREDIENTS  ($%s)" % format(story.money, ","), rows, buy, list(lines or []) or [
            "Ingredients Seller: Love to cook? You've come to the right place! I've got all the finest ingredients right here!"]) or True
    if who == "fridge":
        got = fridge(story)
        if not got:
            from src.world import galar_dojo
            return show(["The refrigerator's empty... it hums quietly." if galar_dojo.donated(story) < FRIDGE_WATTS else
                         "You've already taken today's ingredients. More tomorrow!"])
        return show(["You opened the refrigerator..."] + ["You took %d %s!" % (n, label(k)) for k, n in got])
    if who == "king":
        n = len(dex(story))
        if n >= DEX_SIZE and not story.story_flags.get(GOLD):
            story.story_flags[GOLD] = True
            return show(["Camping King: All %d curries?! You're a true curry master!" % DEX_SIZE,
                         "Camping King: Take these golden cooking tools - your camp's pot and ladle shine gold now!"])
        if story.story_flags.get(GOLD):
            return show(["Camping King: That golden pot suits you, curry master!"])
        return show(["Camping King: I'm the Camping King! Cook every kind of curry - all %d - and come and see me!" % DEX_SIZE,
                     "Camping King: Your Curry Dex has %d so far." % n])
    return False


def menu_camp(state):
    """The MENU's CAMP on a walked Galar map outside the towns (a route menu with a camp: Shield's X-menu Camp), else None."""
    try:
        game = state.game
        if str(game.story_manager.get_current_region()).upper() != "GALAR" or not hasattr(state, "run"):
            return None
        if not any(i.get("action") == "CAMP" for i in (getattr(state, "area_data", None) or {}).get("route_menu", [])):
            return None
    except Exception:
        return None

    def go():
        if hasattr(state, "is_resuming"):
            state.is_resuming = True
        state.open_camp()
    return go
