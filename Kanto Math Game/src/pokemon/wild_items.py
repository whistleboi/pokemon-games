"""Wild held items and egg moves (12-13, Jordan's canon-gap cards), from the games' own lists
(assets/data/egg_moves_wild_items.json, made by dev/builders/import_egg_moves_wild_items.py).

Wild held items: a wild Pokemon may hold its species' item - the common one 50% of the time, the uncommon 5%, the
rare 1%; one that lists the same item in all three always holds it (Gen 3 on). Caught, it keeps the item and the Bag
gets its copy (an item ours can't hold - a Nugget, Stardust - just goes in the Bag) (a held item's copy is the Bag's: bag.py on_pokemon_select_hold). Like natures, the roll comes from the
Pokemon's species and genes, so nothing more is drawn from random. Hooked where a wild Pokemon is first met:
variants.for_new (wild battles, the walked maps' Pokemon) and hordes.make.

Egg moves: an Egg knows the egg moves either parent knows (Gen 6 on), on top of its level-1 moves; hatched, it keeps
them (breeding.make_egg).
"""
import json
import os
import zlib

COMMON, UNCOMMON, RARE = 50, 5, 1   # (percent: Gen 3 on)
BOOSTED = (60, 20, 5)   # (the lead has Compound Eyes or Super Luck: src/pokemon/field_abilities.py, 12-13)
_DATA = None


def _data():
    global _DATA
    if _DATA is None:
        path = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "egg_moves_wild_items.json")
        try:
            with open(path, encoding="utf-8") as f:
                _DATA = json.load(f)
        except OSError:
            _DATA = {}
    return _DATA


def _species(game, mon):
    """The species id its lists are under (a regional form uses its species' lists)."""
    try:
        from src.pokemon.evolution import base_id   # (a form id: the species it's a form of)
        return str(base_id(mon))
    except (TypeError, ValueError, AttributeError):
        return str(getattr(mon, "id", 0))


# The Paradox Pokemon (Scarlet and Violet's ancient and future ones, their DLC's too): a wild one holds Booster Energy 5% of
# the time (Bulbapedia's Booster Energy page; src/states/battle_paradox.py uses it). Not in the games' lists the json came from.
PARADOX = frozenset(list(range(984, 996)) + [1005, 1006, 1009, 1010, 1020, 1021, 1022, 1023])
PARADOX_ITEMS = {"common": None, "uncommon": "BOOSTER_ENERGY", "rare": None}


def table(game, mon):
    """{"common", "uncommon", "rare"} for its species, or {}."""
    own = (_data().get("wild_items") or {}).get(_species(game, mon)) or {}
    if not own and int(getattr(mon, "id", 0) or 0) in PARADOX:
        return dict(PARADOX_ITEMS)
    return own


def roll(game, mon, boost=False):
    """The item a wild one of this species holds, or None (from its species and genes: nothing drawn from random)."""
    t = table(game, mon)
    if not t:
        return None
    if t.get("common") and t.get("common") == t.get("uncommon") == t.get("rare"):
        return t["common"]
    ivs = getattr(mon, "ivs", None) or {}
    key = f"held:{getattr(mon, 'id', 0)}:" + ",".join(str(int(ivs.get(k, 15))) for k in sorted(ivs))
    n = zlib.crc32(key.encode()) % 100
    shares = BOOSTED if boost else (COMMON, UNCOMMON, RARE)
    for slot, share in zip(("common", "uncommon", "rare"), shares):
        if n < share:
            return t.get(slot)
        n -= share
    return None


def give(game, mon):
    """A newly met wild Pokemon: maybe its species' item (once; never over an item it already holds)."""
    if mon is None or mon.__dict__.get("_wild_rolled"):
        return mon
    mon._wild_rolled = True
    if getattr(mon, "held_item", None):
        return mon
    from src.pokemon import field_abilities   # (the lead's Compound Eyes / Super Luck: more often, 12-13)
    item = roll(game, mon, boost=field_abilities.item_boost(game))
    if item:
        mon.held_item = item
        mon._wild_held = item
    return mon


def on_caught(game, mon):
    """Caught: it keeps the item it held in the wild, and the Bag gets its copy."""
    item = mon.__dict__.pop("_wild_held", None) if mon is not None else None
    if not item or getattr(mon, "held_item", None) != item:
        return
    from src.pokemon import items as itemlib
    game.story_manager.add_item(item)
    if not itemlib.holdable(item):   # (one our Pokemon can't hold - a Nugget, a Stardust: it goes in the Bag)
        mon.held_item = None


def egg_moves(game, mon):
    """The egg moves its species can be born knowing."""
    return list((_data().get("egg_moves") or {}).get(_species(game, mon)) or [])


def inherited(game, egg, parents):
    """The egg moves this Egg gets: those in its list that either parent knows (Gen 6 on)."""
    can = egg_moves(game, egg)
    known = [str(m).upper() for p in parents if p is not None for m in (getattr(p, "moves", None) or [])]
    return [m for m in can if m in known]
