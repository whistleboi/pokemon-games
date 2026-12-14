"""Feebas's daily tiles (Sinnoh G1, 12-13): Platinum keeps Feebas on four of the 528 water tiles of Mt. Coronet's
foggy B1F lake (our MT_CORONET_BASE floor 8), new ones each day at midnight; fishing one, half the bites are Feebas.
route_actions._fish_bite asks bite(); dungeon.fish_here notes the tile you cast at (_fish_at)."""
import datetime
import random

LAKES = {"MT_CORONET_BASE": 8}   # (area: the floor of its lake)
CHANCE = 0.5
LEVELS = {"OLD_ROD": 10, "GOOD_ROD": 15, "SUPER_ROD": 20}
SPECIES = 349


def water(art):
    """The lake's water tiles: o (still water) and ~ (its shore ripples)."""
    return sorted((x, y) for y, row in enumerate(art) for x, c in enumerate(row) if c in "o~")


def tiles(area, art, day=None):
    """Today's four Feebas tiles (the same all day, for everyone)."""
    day = day or datetime.date.today()
    w = water(art)
    return set(random.Random(f"feebas@{area}@{day.isoformat()}").sample(w, min(4, len(w))))


def on_spot(state):
    area = getattr(state, "area_key", None)
    if area not in LAKES or not hasattr(state, "run") or state.run.index != LAKES[area]:
        return False
    at = getattr(state, "_fish_at", None)
    return bool(at) and tuple(at) in tiles(area, state._here_art()["art"])


def bite(state, rod, rng=random):
    """(species, level) when Feebas bites here, else None."""
    if on_spot(state) and rng.random() < CHANCE:
        return SPECIES, LEVELS.get(rod, 10)
    return None
