"""Forms a Pokemon is born with (Paldea F6, 12-12, "as in the game"): picked when a new one is made - met in the wild,
evolved or hatched - never when a save loads. Each form is its own id in paldea_area_data's FORM_MAP (pictures under
that id: sprites/pokemon/<id>.png, back/, shiny/, back/shiny/), so the rest of the game needs nothing more.

- by gender: a female Oinkologne or Indeedee is its Female form (its own stats and Abilities);
- by nature: Low Key Toxtricity (its twelve natures, as in the games - src/pokemon/natures.py, 12-13);
- by chance: Three-Segment Dudunsparce and Maushold's Family of Three (1 in 100), Tatsugiri's three looks (a third each);
- by place: Shellos and Gastrodon are the East Sea form in Paldea's east (its East Province and East Paldean Sea) and in
  Sinnoh's (SINNOH_EAST).
"""
import random

OINKOLOGNE, INDEEDEE, TOXTRICITY, DUDUNSPARCE, MAUSHOLD, TATSUGIRI, SHELLOS, GASTRODON = 916, 876, 849, 982, 925, 978, 422, 423
FEMALE = {OINKOLOGNE: 9002, INDEEDEE: 9003}
LOW_KEY = 9004
THREE_SEGMENT = 9005
FAMILY_OF_THREE = 9006
TATSUGIRI_LOOKS = (None, 9007, 9008)   # (Curly - the species' own picture -, Droopy, Stretchy)
EAST = {SHELLOS: 9009, GASTRODON: 9010}
EVOLVES = {9009: 9010}   # (an East Sea Shellos evolves into an East Sea Gastrodon wherever it is)
ALL = set(FEMALE.values()) | {LOW_KEY, THREE_SEGMENT, FAMILY_OF_THREE, 9007, 9008} | set(EAST.values())


# Sinnoh's east, from Platinum's own encounter data (each place's Shellos / Gastrodon form, pl_enc_data.narc at +140: 100 =
# East Sea, 0 = West Sea). West: Canalave, Routes 205 and 218 (both its sides), Valley Windworks, Fuego Ironworks.
SINNOH_EAST = {"PASTORIA_CITY", "SUNYSHORE_CITY", "GREAT_MARSH", "LAKE_VALOR"} | {
    f"SINNOH_ROUTE_{n}" for n in (208, 209, 210, 212, 213, 214, 215, 222, 223, 224, 225, 226, 227, 228, 229, 230)}


def east_sea(area_key):
    """Is this a place whose Shellos and Gastrodon are the East Sea form?"""
    a = str(area_key or "").upper()
    return a in SINNOH_EAST or (a.startswith("PALDEA_") and ("_EAST_" in a or a.startswith("PALDEA_EAST")))


# Toxel's natures that make a Low Key Toxtricity (the rest: Amped)
LOW_KEY_NATURES = {"LONELY", "BOLD", "RELAXED", "TIMID", "SERIOUS", "MODEST", "MILD", "QUIET", "BASHFUL", "CALM", "GENTLE",
                   "CAREFUL"}


def pick(species, gender=None, area_key=None, rng=random, nature=None):
    """The form id a new Pokemon of this species is born as, or None for the species itself."""
    species = int(species or 0)
    if species in FEMALE:
        return FEMALE[species] if gender == "F" else None
    if species == TOXTRICITY:
        if nature:
            return LOW_KEY if str(nature).upper() in LOW_KEY_NATURES else None
        return LOW_KEY if rng.random() < 12 / 25 else None
    if species == DUDUNSPARCE:
        return THREE_SEGMENT if rng.random() < 0.01 else None
    if species == MAUSHOLD:
        return FAMILY_OF_THREE if rng.random() < 0.01 else None
    if species == TATSUGIRI:
        return rng.choice(TATSUGIRI_LOOKS)
    if species in EAST:
        return EAST[species] if east_sea(area_key) else None
    return None


# What a form brings of its own (all else - level, moves, gender, a raid boss's stage, a boss's HP - stays the Pokemon's).
OWN = {"id", "meta_id", "name", "display_name", "_display_name", "form", "stage", "raw_cry_bytes", "types", "base_stats", "image", "back_image",
       "sidebar_image", "cry", "max_hp", "current_hp", "tera_type"}


def remake(game, mon, form_id):
    """The same Pokemon as its form: the form's data, keeping everything else it has and its pictures' sizes."""
    import pygame
    from src.pokemon.data import Pokemon
    raw = game.loader.fetch_specific(int(form_id), is_shiny=bool(getattr(mon, "is_shiny", False)))
    new = Pokemon(raw, game.assets)
    full = int(getattr(mon, "current_hp", 0) or 0) >= int(mon.get_max_hp() or 0)
    for k, v in mon.__dict__.items():
        if k not in OWN:
            new.__dict__[k] = v
    if getattr(mon, "tera_type", None) in (new.types or []):
        new.tera_type = mon.tera_type
    for attr in ("image", "back_image", "sidebar_image"):
        old, img = getattr(mon, attr, None), getattr(new, attr, None)
        if old is not None and img is not None:
            setattr(new, attr, pygame.transform.scale(img, old.get_size()))
    new.max_hp = new.get_max_hp()
    new.current_hp = new.max_hp if full else min(int(getattr(mon, "current_hp", 0) or 0), new.max_hp)   # (full stays full)
    return new


def for_new(game, mon, area_key=None, rng=random, wild=True):
    """A newly met Pokemon in its born form (mon itself when it has none, or already is one); met in the wild (not
    evolved: wild=False), maybe holding its species' item (src/pokemon/wild_items.py, 12-13)."""
    if wild:
        from src.pokemon import wild_items
        wild_items.give(game, mon)
    try:
        sid = int(getattr(mon, "id", 0) or 0)
    except (TypeError, ValueError):
        return mon
    if getattr(mon, "_born", False):   # (picked already, as it was put on the map: not a second time as the battle starts)
        return mon
    mon._born = True
    if wild:   # (the lead's Synchronize / Cute Charm, 12-13: src/pokemon/field_abilities.py)
        from src.pokemon import field_abilities
        field_abilities.wild_traits(game, mon, rng)
        from src.pokemon import zpower   # (Paldea's shimmering wild Tera Pokemon, G3 12-14: src/pokemon/zpower.py wild_tera)
        zpower.wild_tera(game, mon, rng)
    if sid in ALL or (getattr(mon, "form", "normal") or "normal") != "normal":
        return mon
    from src.pokemon import natures
    fid = pick(sid, getattr(mon, "gender", None), area_key, rng, nature=natures.of(mon))
    return remake(game, mon, fid) if fid else mon
