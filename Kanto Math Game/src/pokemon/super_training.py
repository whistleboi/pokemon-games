"""Super Training (12-13, Jordan's canon-gap cards): X / Y's way to raise a Pokemon's base points (effort values),
in every region from the MENU (TRAINING), played as math (src/states/super_training.py).

- Core training, one regimen per stat in three levels, as in X / Y: clear one and the Pokemon gains 4 / 8 / 12 base
  points in that stat (doubled by Pokerus or a held Macho Brace), and a training bag may drop. Level 2 opens once
  level 1 of that stat is cleared, level 3 after level 2 (per save, as the games keep them).
- A regimen is a few timed math problems: level 1 three at 10 s (two right to clear), level 2 four at 8 s (three),
  level 3 five at 6 s (four).
- Training bags (kept in the Super Training case, not the Bag): a stat's bag S / M / L gives 4 / 8 / 12 base points
  at once; the Reset Bag clears all of a Pokemon's base points.
- Base points stay under the games' limits: 252 a stat, 510 in all (items.EV_STAT_CAP, items.EV_TOTAL).
"""
import random

STATS = ("HP", "ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")
LABEL = {"HP": "HP", "ATTACK": "Attack", "DEFENSE": "Defense", "SPATK": "Sp. Atk", "SPDEF": "Sp. Def", "SPEED": "Speed"}
LEVELS = {1: {"gain": 4, "problems": 3, "need": 2, "ms": 10000},
          2: {"gain": 8, "problems": 4, "need": 3, "ms": 8000},
          3: {"gain": 12, "problems": 5, "need": 4, "ms": 6000}}
BAG_GAIN = {"S": 4, "M": 8, "L": 12}
BAG_DROP = {1: 0.30, 2: 0.45, 3: 0.60}    # (the chance a cleared regimen leaves a bag)
RESET_BAG = "RESET_BAG"


def bag_key(stat, size):
    return f"{stat}_BAG_{size}"


def bag_name(key):
    if key == RESET_BAG:
        return "Reset Bag"
    stat, _, size = key.rpartition("_BAG_")
    return f"{LABEL.get(stat, stat)} Bag {size}"


def bags(story):
    """{bag key: how many} in the Super Training case."""
    return story.story_flags.setdefault("st_bags", {})


def cleared(story, stat):
    """The highest level of this stat's regimen cleared (0 if none)."""
    return int((story.story_flags.get("st_cleared") or {}).get(stat, 0))


def open_levels(story, stat):
    """The levels of this stat's regimen you can play."""
    return [lv for lv in LEVELS if lv <= cleared(story, stat) + 1]


def _mult(pokemon):
    from src.pokemon import pokerus
    m = 2 if getattr(pokemon, "held_item", None) == "MACHO_BRACE" else 1
    return m * (2 if pokerus.doubles(pokemon) else 1)


def add(pokemon, stat, n, doubled=True):
    """Add base points to a stat, under the 252 / 510 limits. Returns how many went in."""
    from src.pokemon import items as itemlib
    evs = pokemon.__dict__.setdefault("evs", {})
    n = n * (_mult(pokemon) if doubled else 1)
    room = min(itemlib.EV_STAT_CAP - int(evs.get(stat, 0)), itemlib.EV_TOTAL - sum(int(v) for v in evs.values()))
    got = max(0, min(n, room))
    if got:
        before = pokemon.get_max_hp()
        evs[stat] = int(evs.get(stat, 0)) + got
        if stat == "HP" and pokemon.current_hp > 0:
            pokemon.current_hp = min(pokemon.get_max_hp(), pokemon.current_hp + pokemon.get_max_hp() - before)
    return got


def full(pokemon, stat=None):
    """Can't take any more (in this stat, or at all)?"""
    from src.pokemon import items as itemlib
    evs = getattr(pokemon, "evs", None) or {}
    if sum(int(v) for v in evs.values()) >= itemlib.EV_TOTAL:
        return True
    return stat is not None and int(evs.get(stat, 0)) >= itemlib.EV_STAT_CAP


def finish(story, pokemon, stat, level, right, rng=None):
    """A regimen played: (cleared?, base points gained, bag dropped or None)."""
    rng = rng or random
    spec = LEVELS[level]
    if right < spec["need"]:
        return False, 0, None
    got = add(pokemon, stat, spec["gain"])
    done = story.story_flags.setdefault("st_cleared", {})
    done[stat] = max(int(done.get(stat, 0)), level)
    bag = None
    if rng.random() < BAG_DROP[level]:
        bag = RESET_BAG if rng.random() < 0.1 else bag_key(rng.choice(STATS), rng.choice("SML"[:level]))
        b = bags(story)
        b[bag] = int(b.get(bag, 0)) + 1
    return True, got, bag


def use_bag(story, pokemon, key):
    """(worked, line): a training bag on a Pokemon."""
    b = bags(story)
    if int(b.get(key, 0)) <= 0:
        return False, "You don't have that bag."
    who = getattr(pokemon, "display_name", "It").upper()
    if key == RESET_BAG:
        if not any(int(v) for v in (getattr(pokemon, "evs", None) or {}).values()):
            return False, f"{who} has no base points to reset."
        before = pokemon.get_max_hp()
        pokemon.evs = {}
        pokemon.current_hp = min(pokemon.current_hp, pokemon.get_max_hp()) if pokemon.get_max_hp() < before else pokemon.current_hp
        got_line = f"{who}'s base points were all reset!"
    else:
        stat, _, size = key.rpartition("_BAG_")
        got = add(pokemon, stat, BAG_GAIN[size])
        if not got:
            return False, f"{who}'s {LABEL[stat]} can't grow any more."
        got_line = f"{who} hit the bag! {LABEL[stat]} +{got} base points."
    b[key] = int(b[key]) - 1
    if b[key] <= 0:
        del b[key]
    return True, got_line
