"""A place's own wild Pokemon, slot by slot, as its game has them (11-20: Black 2 / White 2's, read from the game file by
kanto_handoff/unova_map_tools/uwild.py into the area's "wild_tables").

    "wild_tables": {season or "ALL": {kind: [[species, form, chance, lo, hi], ...]}}

kinds: "grass" (tall grass), "dark" (dark grass: stronger), "rustle" (rustling grass, a phenomenon), "surf", "ripple"
(rippling water, a phenomenon), "fish", "fish_ripple" (fishing in rippling water), "rock_smash" (a cracked rock broken). Seasons follow src/world/seasons.py
(Unova's month-by-month calendar). Each slot keeps its own level range, as the games do; the chances are Gen 5's.
A slot's form is our form id where the game has one (FORM_IDS: Blue-Striped Basculin, 11-30), else the usual form. Both
versions' Pokemon are in one table
whichever version you play (Jordan 11-20: the version changes the story only): dev/builders/unova_wild.py merged()."""
import random

from src.world import seasons

# (species, the file's form number) -> our id for that form: Blue-Striped Basculin (Unova's FORM_MAP 5010; its pictures from
# Black 2's own palettes, dev/builders/basculin_blue.py). The Pokedex lists (pool) still go by species.
FORM_IDS = {(550, 1): 5010,
            # (X / Y's flower patches: Flabebe's colour by its slot's form number - 1 yellow, 2 orange, 3 blue, 4 white;
            #  0 is the plain red. Kalos's FORM_MAP 6017-6020, dev/builders/import_flower_forms.py, 12-01)
            (669, 1): 6017, (669, 2): 6018, (669, 3): 6019, (669, 4): 6020}


def _our_id(sp, form):
    return FORM_IDS.get((int(sp), int(form or 0)), int(sp))


KINDS = ("grass", "dark", "rustle", "surf", "ripple", "fish", "fish_ripple", "yellow", "purple", "red", "rough", "rock_smash")   # (X / Y's flower
#  patches and rough terrain: Kalos, 11-29 - a map's "wild_patches" says which tiles)


def tables(area):
    return (area or {}).get("wild_tables") or {}


def season_table(area, season=None):
    """This season's tables (the "ALL" set when the place never changes)."""
    t = tables(area)
    if not t:
        return {}
    return t.get(season or seasons.current_season()) or t.get("ALL") or {}


def has(area, kind):
    return bool(season_table(area).get(kind))


def slots(area, kind):
    return season_table(area).get(kind) or []


def _lucky():
    from src.ui import theme
    if getattr(theme, "GAME", None) is None:
        return 0
    from src.world import boosts   # (any source's: src/world/boosts.py)
    return int(boosts.add(theme.GAME.story_manager, "lucky"))


def pick(area, kind, rng=None):
    """(species, level) from the slot the dice land on, else None."""
    sl = slots(area, kind)
    if not sl:
        return None
    rng = rng or random
    _lk = _lucky()   # (a Lucky Pass Power working: the uncommon slots come up more - Black 2's C-Gear, 12-13)
    if _lk:
        sl = [(sp, form, float(c) ** (1 - 0.15 * _lk), lo, hi) for sp, form, c, lo, hi in sl]
    roll = rng.uniform(0, sum(s[2] for s in sl))
    for sp, form, chance, lo, hi in sl:
        roll -= chance
        if roll <= 0:
            return _our_id(sp, form), rng.randint(int(lo), int(max(lo, hi)))
    sp, form, _c, lo, hi = sl[-1]
    return _our_id(sp, form), rng.randint(int(lo), int(max(lo, hi)))


def pool(area, kind, season=None):
    """{species: chance} for one kind this season (the Pokedex's area list, the Habitat List, the species audit)."""
    out = {}
    for sp, _form, chance, _lo, _hi in (season_table(area, season).get(kind) or []):
        out[str(sp)] = out.get(str(sp), 0) + chance
    return out
