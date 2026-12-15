"""Hisui's crafting (canon gaps G4, 12-14; Legends: Arceus's own recipes, materials and drops).

- Recipes: RECIPES, as Bulbapedia's Crafting page lists them (sources/hisui/bulba_text/PLA_DATA_12-14.md): what's made,
  from what, and how the recipe is had - a star rank, a mission or request done (our flags), or bought from Anvin at the
  Craftworks (PLA's prices). A recipe whose item isn't in our game yet (the Feather / Wing / Jet / Leaden / Gigaton Balls:
  G5's ancient balls) waits, unseen, till it is.
- Benches: the Craftworks and every camp ("craft" event); anywhere with the Crafting Kit (the Bag). Mission 3, "The Basics
  of Crafting": Anvin's first talk after the entry trial gives the kit, 20 Apricorns and 20 Tumblestones and the first two
  recipes (PLA: from Rei / Akari there).
- Materials: lying in the field (assets/data/hisui_materials.json "spots", from the file's placement item.bin), each
  back the next day (the real clock, as the day / night); dropped by wild Pokemon knocked out ("drops": the file's
  poke_drop_item, a regular and a rare item with their chances, alphas their own table); bought from Anvin (his
  materials) and Tuli's cart (plants and Berries, more after each mission).
"""
import datetime
import json
import os
import random

REGION = "HISUI"
KIT = "CRAFTING_KIT"
BASICS = "hi_craft_basics"                # (Mission 3 done: Anvin's lesson)
BOUGHT = "hi_recipe_"                     # (+ item: a recipe bought from Anvin)
TAKEN = "hi_mat_taken"                    # ({"day": ordinal, "spots": ["MAP:x,y", ...]}: materials picked up today)
NEAR = 3                                  # (a spot the map has no floor at: the nearest open tile within this)
ROCK_NEAR = 8                             # (one inside a rock face - PLA's ore deposits, the Iron Chunks: at its foot)

# (item made, {material: n}, how its recipe is had: "flag:<story flag>" / "rank:<stars>" / "buy:<$>")
RECIPES = [
    ("POKE_BALLS", {"APRICORN": 1, "TUMBLESTONE": 1}, "flag:" + BASICS),          # (Mission 2's - our lesson)
    ("GREAT_BALL", {"APRICORN": 1, "IRON_CHUNK": 1, "TUMBLESTONE": 1}, "rank:3"),
    ("ULTRA_BALL", {"APRICORN": 1, "IRON_CHUNK": 2, "TUMBLESTONE": 2}, "rank:6"),
    ("FEATHER_BALL", {"APRICORN": 1, "SKY_TUMBLESTONE": 1}, "rank:2"),
    ("WING_BALL", {"APRICORN": 1, "SKY_TUMBLESTONE": 1, "IRON_CHUNK": 1}, "rank:5"),
    ("JET_BALL", {"APRICORN": 1, "SKY_TUMBLESTONE": 2, "IRON_CHUNK": 2}, "rank:8"),
    ("HISUI_HEAVY_BALL", {"APRICORN": 1, "BLACK_TUMBLESTONE": 1}, "rank:1"),   # (PLA's own Heavy Ball: S11)
    ("LEADEN_BALL", {"APRICORN": 1, "BLACK_TUMBLESTONE": 1, "IRON_CHUNK": 1}, "rank:4"),
    ("GIGATON_BALL", {"APRICORN": 1, "BLACK_TUMBLESTONE": 2, "IRON_CHUNK": 2}, "rank:7"),
    ("POKESHI_DOLL", {"WOOD": 3}, "flag:hi_rq18_task"),                            # (Request 18 taken)
    ("SMOKE_BOMB", {"CASTER_FERN": 1, "SOOTFOOT_ROOT": 1}, "flag:hi_kleavor_calmed"),   # (Mission 7 done)
    ("SCATTER_BANG", {"POP_POD": 1, "CASTER_FERN": 1}, "flag:hi_m8"),              # (Mission 8: Arezu's, before the Mirelands)
    ("STICKY_GLOB", {"SPOILED_APRICORN": 1, "BALL_OF_MUD": 1, "CASTER_FERN": 1}, "buy:20000"),
    ("STAR_PIECE", {"RED_SHARD": 3, "BLUE_SHARD": 3, "GREEN_SHARD": 3, "STARDUST": 1}, "buy:10000"),
    ("MUSHROOM_CAKE", {"SPRINGY_MUSHROOM": 1, "CAKE_LURE_BASE": 1}, "flag:hi_rq6_done"),
    ("HONEY_CAKE", {"DAZZLING_HONEY": 1, "CAKE_LURE_BASE": 1}, "buy:1000"),
    ("GRAIN_CAKE", {"HEARTY_GRAINS": 1, "CAKE_LURE_BASE": 1}, "buy:1000"),
    ("BEAN_CAKE", {"PLUMP_BEANS": 1, "CAKE_LURE_BASE": 1}, "buy:1000"),
    ("SALT_CAKE", {"CRUNCHY_SALT": 1, "CAKE_LURE_BASE": 1}, "buy:1000"),
    ("POTION", {"ORAN_BERRY": 1, "MEDICINAL_LEEK": 1}, "flag:" + BASICS),          # (Mission 4's - with the lesson here)
    ("SUPER_POTION", {"POTION": 1, "PEP_UP_PLANT": 1}, "rank:2"),
    ("HYPER_POTION", {"SUPER_POTION": 1, "VIVICHOKE": 1}, "rank:4"),
    ("MAX_POTION", {"SITRUS_BERRY": 1, "KINGS_LEAF": 1}, "rank:6"),
    ("FULL_RESTORE", {"MAX_POTION": 1, "FULL_HEAL": 1}, "rank:8"),
    ("REMEDY", {"BUGWORT": 2}, "buy:1000"),
    ("FINE_REMEDY", {"REMEDY": 1, "PEP_UP_PLANT": 1}, "buy:3000"),
    ("SUPERB_REMEDY", {"FINE_REMEDY": 1, "VIVICHOKE": 1}, "buy:6000"),
    ("OLD_GATEAU", {"PLUMP_BEANS": 1, "DAZZLING_HONEY": 1, "SOOTFOOT_ROOT": 1, "CAKE_LURE_BASE": 1}, "rank:2"),   # (PLA:
    #  Taeko at the Brava Arena - she isn't in our Mirelands; ours: the Mirelands' rank)
    ("JUBILIFE_MUFFIN", {"HEARTY_GRAINS": 2, "HOPO_BERRY": 2, "RAZZ_BERRY": 1, "CAKE_LURE_BASE": 1}, "flag:hi_rq48_done"),
    ("FULL_HEAL", {"CHERI_BERRY": 1, "PECHA_BERRY": 1, "RAWST_BERRY": 1, "ASPEAR_BERRY": 1}, "buy:5000"),
    ("REVIVE", {"VIVICHOKE": 1, "MEDICINAL_LEEK": 2}, "rank:1"),
    ("MAX_REVIVE", {"REVIVE": 1, "KINGS_LEAF": 2}, "buy:25000"),
    ("MAX_ETHER", {"LEPPA_BERRY": 1, "PEP_UP_PLANT": 2}, "buy:5000"),
    ("MAX_ELIXIR", {"MAX_ETHER": 1, "PEP_UP_PLANT": 2}, "buy:25000"),
    ("STEALTH_SPRAY", {"HOPO_BERRY": 1, "BUGWORT": 3}, "flag:hi_m8"),             # (Rei / Akari, before the Mirelands)
    ("AUX_POWER", {"SWORDCAP": 2, "PEP_UP_PLANT": 1}, "buy:1500"),
    ("AUX_GUARD", {"IRON_BARKTONGUE": 2, "PEP_UP_PLANT": 1}, "buy:1500"),
    ("DIRE_HIT", {"DIRESHROOM": 2, "CANDY_TRUFFLE": 1}, "buy:4000"),
    ("AUX_EVASION", {"DOPPEL_BONNETS": 2, "CANDY_TRUFFLE": 1}, "buy:8000"),
    ("AUX_POWERGUARD", {"AUX_POWER": 1, "AUX_GUARD": 1, "KINGS_LEAF": 1}, "buy:16000"),
    ("SWAP_SNACK", {"CANDY_TRUFFLE": 1, "SOOTFOOT_ROOT": 1, "SPRINGY_MUSHROOM": 1, "HOPO_BERRY": 1}, "flag:hi_rq54_done"),
    ("CHOICE_DUMPLING", {"CASTER_FERN": 3, "DIRESHROOM": 1, "SWORDCAP": 1, "HEARTY_GRAINS": 2}, "rank:4"),   # (PLA: a
    #  Galaxy member above Clamberclaw Cliffs; ours: the Highlands' rank)
    ("TWICE_SPICED_RADISH", {"SAND_RADISH": 2, "CRUNCHY_SALT": 2, "PLUMP_BEANS": 2, "KINGS_LEAF": 2}, "flag:hi_rq80_done"),
]
BY_ITEM = {r[0]: r for r in RECIPES}

# Anvin's materials (the Craftworks, PLA's prices: items.MATERIALS) and Tuli's cart (from Mission 8; more from 10, 11, 12)
ANVIN_STOCK = ["APRICORN", "TUMBLESTONE", "BLACK_TUMBLESTONE", "SKY_TUMBLESTONE", "IRON_CHUNK", "CAKE_LURE_BASE",
               "SPRINGY_MUSHROOM", "DAZZLING_HONEY", "HEARTY_GRAINS", "PLUMP_BEANS", "CRUNCHY_SALT", "CASTER_FERN",
               "SOOTFOOT_ROOT", "POP_POD"]
TULI_STOCK = [("hi_m8", ["ORAN_BERRY", "CHERI_BERRY", "CHESTO_BERRY", "PECHA_BERRY", "NANAB_BERRY", "HOPO_BERRY",
                         "MEDICINAL_LEEK", "VIVICHOKE", "BUGWORT", "SWORDCAP", "IRON_BARKTONGUE"]),
              ("hi_m10", ["RAWST_BERRY", "ASPEAR_BERRY", "PINAP_BERRY", "PEP_UP_PLANT", "DIRESHROOM", "CANDY_TRUFFLE"]),
              ("hi_m11", ["SITRUS_BERRY", "LEPPA_BERRY", "RAZZ_BERRY", "DOPPEL_BONNETS"]),
              ("hi_m12", ["SAND_RADISH", "KINGS_LEAF"])]
TULI_PRICE = {"ORAN_BERRY": 80, "CHERI_BERRY": 120, "CHESTO_BERRY": 120, "PECHA_BERRY": 120, "RAWST_BERRY": 120,
              "ASPEAR_BERRY": 120, "SITRUS_BERRY": 800, "LEPPA_BERRY": 800}   # (Berries the item tables price otherwise)


# ---- recipes
def _ball(key):
    from src.pokemon import catching
    return key == catching.POKE or key in catching.BALLS


def exists(item):
    """Is the item in our game (else its recipe waits)?"""
    from src.pokemon import items
    if str(item).endswith("_BALL") or item == "POKE_BALLS":   # (a ball: only one the catch knows)
        return _ball(item)
    return items.known(item)


def icon_key(item):
    """The key whose picture an item has (the Poke Ball count; Legends: Arceus's balls are drawn from "la..." icons)."""
    if item == "POKE_BALLS":
        return "POKE_BALL"
    if item in ("FEATHER_BALL", "WING_BALL", "JET_BALL", "LEADEN_BALL", "GIGATON_BALL", "HISUI_HEAVY_BALL"):
        return "LA" + item.replace("HISUI_", "")
    return item


def label(item):
    from src.pokemon import forms
    return "POKE BALL" if item == "POKE_BALLS" else forms.item_label(item).upper()


def unlocked(story, item):
    r = BY_ITEM.get(item)
    if not r or not exists(item):
        return False
    how = r[2]
    if how.startswith("flag:"):
        return bool(story.story_flags.get(how[5:]))
    if how.startswith("rank:"):
        from src.world import hisui_story
        return hisui_story.rank(story) >= int(how[5:]) and bool(story.story_flags.get(BASICS))
    return bool(story.story_flags.get(BOUGHT + item))


def known_recipes(story):
    return [r[0] for r in RECIPES if unlocked(story, r[0])]


def for_sale(story):
    """Anvin's recipes not bought yet: [(item, price)] (once the Craftworks is open)."""
    if not story.story_flags.get(BASICS):
        return []
    return [(r[0], int(r[2][4:])) for r in RECIPES if r[2].startswith("buy:") and exists(r[0])
            and not story.story_flags.get(BOUGHT + r[0])]


def have(story, item):
    if item == "POKE_BALLS":
        return int(getattr(story, "balls_left", 0) or 0)
    return int((story.inventory or {}).get(item, 0) or 0)


def _take(story, item, n):
    if item == "POKE_BALLS":
        story.balls_left = max(0, have(story, item) - n)
    else:
        story.inventory[item] = have(story, item) - n
        if story.inventory[item] <= 0:
            story.inventory.pop(item, None)


def _give(story, item, n):
    if item == "POKE_BALLS":
        story.balls_left = have(story, item) + n
    else:
        story.add_item(item, n)


def can_make(story, item):
    """How many could be made now (0: a material short)."""
    r = BY_ITEM.get(item)
    if not r or not unlocked(story, item):
        return 0
    return min(have(story, k) // n for k, n in r[1].items())


def make(story, item, n=1):
    """Craft n (as many as the materials allow, up to n): how many made."""
    n = max(0, min(int(n), can_make(story, item)))
    if n:
        for k, m in BY_ITEM[item][1].items():
            _take(story, k, m * n)
        _give(story, item, n)
        c = story.story_flags.setdefault("hi_crafted", {})
        c[item] = int(c.get(item, 0)) + n
    return n


# ---- data
_DATA = None


def data():
    global _DATA
    if _DATA is None:
        p = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "hisui_materials.json")
        try:
            _DATA = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            _DATA = {"drops": {}, "spots": {}}
    return _DATA


# ---- Pokemon drops
def roll_drop(mon, rng=random):
    """What a wild Pokemon knocked out leaves: {item: n} (the file's table: the regular item at its chance, the rare one at
    its own; an alpha its own table)."""
    sid = getattr(mon, "id", None) or getattr(mon, "species_id", None)
    form = str(getattr(mon, "form", "") or "")
    d = data()["drops"]
    e = d.get("%s_%s" % (sid, form)) if form.isdigit() and form != "0" else None
    e = e or d.get(str(sid))
    if not e:
        return {}
    t = (e[1] if getattr(mon, "alpha", False) and e[1] else e[0]) or e[1]
    got = {}
    if t:
        for item, pct in ((t[0], t[1]), (t[2], t[3])):
            if item and rng.random() * 100 < pct:
                got[item] = got.get(item, 0) + 1
    return got


def drops(game, mons, rng=random):
    got = {}
    for p in mons:
        for k, n in roll_drop(p, rng).items():
            got[k] = got.get(k, 0) + n
    for k, n in got.items():
        game.story_manager.add_item(k, n)
    return got


# ---- the field
def _day():
    return datetime.date.today().toordinal()


def taken(story):
    t = story.story_flags.get(TAKEN)
    if not isinstance(t, dict) or t.get("day") != _day():
        t = {"day": _day(), "spots": []}
        story.story_flags[TAKEN] = t
    return t


def field(ds):
    """Each frame on a Hisui field map (src/world/hisui_field.py): today's materials lying about on this floor (those not
    picked up today), and the ones picked up since marked taken."""
    story = ds.game.story_manager
    key = str(getattr(ds, "area_key", "") or "")
    spots = data()["spots"].get(key)
    if not spots or getattr(ds.run, "index", 0) != 0:
        return
    f = ds.run.floor
    t = taken(story)
    mine = getattr(f, "_hisui_mats", None)
    if mine is not None and getattr(f, "_hisui_mats_day", None) == t["day"]:
        for at, (spot, item) in list(mine.items()):
            if f.items.get(at) != item:   # (picked up)
                mine.pop(at)
                from src.world import hisui_field_acts   # (a tree's or ore deposit's: a Pokemon may leap out - G11b)
                hisui_field_acts.picked(ds, at, item)
                if spot not in t["spots"]:
                    t["spots"].append(spot)
        return
    if mine:   # (a new day: yesterday's left lying go, today's come)
        for at, (spot, item) in mine.items():
            if f.items.get(at) == item:
                f.items.pop(at)
    mine = {}
    gone = set(t["spots"])
    for xy, item in spots.items():
        spot = "%s:%s" % (key, xy)
        if spot in gone:
            continue
        x, y = (int(v) for v in xy.split(","))
        at = _open(ds, x, y)
        if at is not None:
            f.items[at] = item
            mine[at] = (spot, item)
    f._hisui_mats, f._hisui_mats_day = mine, t["day"]


def _open(ds, x, y):
    f = ds.run.floor
    reach = NEAR if (0 <= x < f.w and 0 <= y < f.h and f.walkable(x, y)) else ROCK_NEAR
    for r in range(reach + 1):
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                t = (x + dx, y + dy)
                if max(abs(dx), abs(dy)) != r or not (0 <= t[0] < f.w and 0 <= t[1] < f.h):
                    continue
                if f.walkable(*t) and t not in f.exits and t not in f.items and t not in f.tm_spots:
                    return t
    return None


# ---- events
def condition(story, arg):
    if arg == "basics":
        return bool(story.story_flags.get(BASICS))
    return False


def _stock(story):
    out = []
    for flag, goods in TULI_STOCK:
        if story.story_flags.get(flag):
            out += ["%s$%d" % (k, TULI_PRICE[k]) if k in TULI_PRICE else k for k in goods]   # (PLA's price)
    return out


def open_bench(game, back, kit=False):
    from src.states.systems.hisui_craft_screen import CraftState
    game.change_state(CraftState(game, back, kit=kit))


def event(state, ev, lines, show):
    """{"world": "hisui_craft", "craft": true} a bench; "anvin": Anvin's counter; "tuli": Tuli's cart."""
    game = state.game
    story = game.story_manager
    from src.states.overworld.common import _say_then
    out = list(lines or [])
    if ev.get("craft"):
        if not story.story_flags.get(BASICS):
            return show(out or ["A crafting bench. Anvin at the Craftworks shows how it's used."])
        return _say_then(state, out or ["A crafting bench."], lambda: open_bench(game, state))
    if ev.get("tuli"):
        goods = _stock(story)
        if not goods:
            return show(["Tuli: We're still unpacking the cart. Come back later!"])
        from src.states.systems.mart import PokeMartState
        return _say_then(state, out or ["Tuli: Berries and plants, fresh from the wilds!"],
                         lambda: game.change_state(PokeMartState(game, state, stock=goods)))
    if ev.get("anvin"):
        if not story.story_flags.get(BASICS):
            return _lesson(state, game, story, show)
        return _anvin_menu(state, game, story, show)
    return show(out)


def _lesson(state, game, story, show):
    """Mission 3, "The Basics of Crafting": the kit, 20 Apricorns, 20 Tumblestones, the Poke Ball and Potion recipes."""
    story.story_flags[BASICS] = True
    story.add_item(KIT, 1)
    story.add_item("APRICORN", 20)
    story.add_item("TUMBLESTONE", 20)
    story.add_item("ORAN_BERRY", 3)
    story.add_item("MEDICINAL_LEEK", 3)
    show(["Anvin: So you're the new recruit! Out there you'll make your own Poke Balls - let me show you.",
          "Anvin: One Apricorn, one Tumblestone, and a bit of work at the bench. Here - twenty of each to practise with.",
          "{player_name} got the Crafting Kit, 20 Apricorns and 20 Tumblestones! (Recipes: Poke Ball, Potion)",
          "Anvin: Any camp has a bench, and the kit works anywhere. I sell materials - and more recipes, as you go."])


def _anvin_menu(state, game, story, show):
    from src.states.systems.pick_list import PickListState

    def chose(v):
        if v == "craft":
            open_bench(game, state)
        elif v == "materials":
            from src.states.systems.mart import PokeMartState
            game.change_state(PokeMartState(game, state, stock=list(ANVIN_STOCK)))
        elif v == "recipes":
            _recipes(state, game, story, show)
        elif v == "goods":
            from src.states.systems.mart import PokeMartState
            game.change_state(PokeMartState(game, state))
    opts = [("CRAFT", "craft"), ("BUY MATERIALS", "materials"), ("BUY RECIPES", "recipes"), ("BUY GOODS", "goods")]
    game.change_state(PickListState(game, state, "Anvin's Craftworks", opts, chose))


def _recipes(state, game, story, show):
    from src.states.systems.pick_list import PickListState
    sale = for_sale(story)
    if not sale:
        return show(["Anvin: You've every recipe I've got!"])

    def chose(item):
        if not item:
            return
        cost = dict(sale)[item]
        if int(getattr(story, "money", 0) or 0) < cost:
            return show(["Anvin: The %s recipe's $%d - come back when you've got it." % (label(item).title(), cost)])
        story.money -= cost
        story.story_flags[BOUGHT + item] = True
        show(["Anvin: Here - the %s recipe. Try it at any bench!" % label(item).title()])
    opts = [("%s - $%d" % (label(k), c), k) for k, c in sale]
    game.change_state(PickListState(game, state, "Recipes", opts, chose))
