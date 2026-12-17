# [REF-0093: Genders, the Day Care and Eggs]
"""Genders, the Pokemon Day Care and Eggs (Jordan, 11-03).

- Gender: from the species' ratio (assets/data/species_data.json "gender": female eighths 0-8, -1 genderless),
  set when the Pokemon is made and kept (Pokemon.gender "M" / "F" / None).
- The Day Care (one in each region where the games have one; Orre's in Agate Village and Paldea's in
  Mesagoza are this game's own): leave two Pokemon; if they can breed, an Egg is ready after
  EGG_TRAVELS trips (a "trip" = travelling to another area). Compatible: one male and one female that
  share an Egg Group, or any breedable Pokemon with Ditto; never two Ditto, a Pokemon from the
  Undiscovered group, or an Egg.
- The Egg: the bottom of the mother's line (or the non-Ditto parent's), in her regional form; the incense
  babies (Azurill, Munchlax...) only while either parent holds their incense, as in the games (12-17) - in
  Paldea always, as Scarlet and Violet dropped the incenses; Manaphy's Eggs are Phione; a Pinkan
  or Valencia colour comes from either parent (Jordan, 11-24), on the line's lowest stage that has it; 3 IVs
  passed down from the parents; her hidden ability 60% of the time if she has it. It hatches after
  HATCH_TRAVELS trips in the party; Flame Body, Magma Armor or Steam Engine in the party makes each trip
  count twice (as in the games, they halve the time). An Egg can't battle (it always has 0 HP).
"""
import random

from src.pokemon import abilities as ablib

EGG_TRAVELS = 20
HATCH_TRAVELS = 30
HATCH_HELPERS = {"FLAMEBODY", "MAGMAARMOR", "STEAMENGINE"}
DITTO = 132
# Evolutions only a regional form has: their Eggs hatch in that form (Sirfetch'd: Galarian Farfetch'd).
REGIONAL_ONLY = {862: "galarian", 863: "galarian", 864: "galarian", 865: "galarian", 866: "galarian",
                 867: "galarian", 903: "hisuian", 904: "hisuian", 980: "paldean"}
# The Orange Islands' colour variants: an Egg keeps the colour if either parent has it (Jordan, 11-24).
COLOUR_FORMS = ("pinkan", "valencia")
# The babies that need an incense held by either parent (Gens 3-8): {what the line's Egg is without it: (the baby, the incense)}.
INCENSE_BABIES = {183: (298, "SEA_INCENSE"), 202: (360, "LAX_INCENSE"), 315: (406, "ROSE_INCENSE"), 358: (433, "PURE_INCENSE"),
                  185: (438, "ROCK_INCENSE"), 122: (439, "ODD_INCENSE"), 113: (440, "LUCK_INCENSE"), 143: (446, "FULL_INCENSE"),
                  226: (458, "WAVE_INCENSE")}
NO_INCENSE_REGIONS = {"PALDEA"}   # (Gen 9: always the baby)
MANAPHY, PHIONE = 490, 489
# Day Cares where the Pokemon left there grow (Gen 4: 1 Exp. a step; here a quarter of a level a trip), and the fee to
# take one back is $100 plus $100 a level it gained (Sinnoh G1, 12-13: Jordan's canon-gap answers; other regions can join).
EXP_REGIONS = {"SINNOH"}
EXP_PER_TRIP = 0.25


# ---------------------------------------------------------------- gender
def roll_gender(game, pid, rng=random):
    rate = ablib.species(game, pid).get("gender", 4)
    if rate is None or rate < 0:
        return None
    return "F" if rng.random() < rate / 8 else "M"


def gender_of(game, mon):
    """'M', 'F' or None (genderless); set on first look for Pokemon from older saves."""
    if mon is None:
        return None
    if not hasattr(mon, "gender") or mon.gender == "?":
        mon.gender = roll_gender(game, mon.id)
    return mon.gender


SYMBOL = {"M": ("♂", (64, 132, 232)), "F": ("♀", (232, 84, 120))}


# ---------------------------------------------------------------- compatibility
def species_id(game, mon):
    entry = ablib.species(game, mon.id)
    return int(entry.get("form_of") or mon.id)


def egg_groups(game, mon):
    from src.world.spectacular import is_cosplay   # (Cosplay Pikachu is No Eggs Discovered, ORAS - Hoenn G9, 12-14)
    if is_cosplay(mon):
        return {"UNDISCOVERED"}
    return set(ablib.species(game, mon.id).get("egg_groups") or ["UNDISCOVERED"])


def compatible(game, a, b):
    """(can breed, why not) for two Day Care Pokemon."""
    if not a or not b:
        return False, "It needs a second Pokemon."
    if getattr(a, "is_egg", False) or getattr(b, "is_egg", False):
        return False, "An Egg can't be left at the Day Care."
    ga, gb = egg_groups(game, a), egg_groups(game, b)
    if "UNDISCOVERED" in ga or "UNDISCOVERED" in gb:
        return False, "One of them can't have Eggs."
    a_ditto, b_ditto = "DITTO" in ga, "DITTO" in gb
    if a_ditto and b_ditto:
        return False, "Two Ditto can't have an Egg."
    if a_ditto or b_ditto:
        return True, ""
    sa, sb = gender_of(game, a), gender_of(game, b)
    if sa is None or sb is None:
        return False, "A Pokemon with no gender can only have an Egg with Ditto."
    if sa == sb:
        return False, "They're both " + ("male." if sa == "M" else "female.")
    if not ga & gb:
        return False, "They don't share an Egg Group."
    return True, ""


def mother_of(game, a, b):
    """The parent whose species the Egg is: the female, or the one that isn't Ditto."""
    if "DITTO" in egg_groups(game, a):
        return b
    if "DITTO" in egg_groups(game, b):
        return a
    return a if gender_of(game, a) == "F" else b


# ---------------------------------------------------------------- the Egg
def _form(mon):
    return str(getattr(mon, "form", "normal") or "normal").lower()


def egg_species(game, mother, father=None):
    """Our id for what hatches: the bottom of the mother's line, in her regional form if it has one.
    A Pinkan or Valencia colour comes from either parent (the mother's first); when the line's bottom
    has no such form (Valencia Gyarados: no Valencia Magikarp), the Egg is the lowest stage that has it."""
    base = species_id(game, mother)
    root = int(ablib.species(game, base).get("egg") or base)
    if base == MANAPHY:
        return PHIONE
    form = _form(mother)
    baby, incense = INCENSE_BABIES.get(root, (None, None))
    if baby and REGIONAL_ONLY.get(base, form) in ("normal", "") and (
            str(game.story_manager.get_current_region() or "").upper() in NO_INCENSE_REGIONS
            or any(getattr(p, "held_item", None) == incense for p in (mother, father))):
        from src.pokemon import evolution   # (Kanto keeps later regions' Pokemon till one is played, as for evolutions)
        if evolution.evolution_allowed(game, baby):
            return baby   # (Galarian Mr. Mime's Eggs are Galarian Mr. Mime, incense or not)
    if form not in COLOUR_FORMS and father is not None and _form(father) in COLOUR_FORMS:
        form = _form(father)
    if base in REGIONAL_ONLY:
        form = REGIONAL_ONLY[base]
    if form not in ("normal", "") and getattr(game, "loader", None):
        line = []
        for fid, m in game.loader.area_data.get("FORM_MAP", {}).items():
            if str(m.get("form")).lower() != form:
                continue
            sid = int(m.get("id", 0))
            if sid == root:
                return int(fid)
            if form in COLOUR_FORMS and int(ablib.species(game, sid).get("egg") or sid) == root:
                line.append((sid, int(fid)))
        if line:
            return min(line)[1]   # (Gen 1 lines run in dex order: Caterpie < Metapod < Butterfree)
    return root


def make_egg(game, a, b, rng=random):
    """The Egg two Day Care Pokemon leave: a Pokemon that hasn't hatched yet."""
    from src.pokemon.data import Pokemon
    mother = mother_of(game, a, b)
    pid = egg_species(game, mother, b if mother is a else a)
    egg = Pokemon(game.loader.fetch_specific(pid), game.assets, size_mult=2.5)
    egg.level = 1
    egg.xp = 0
    # three IVs from the parents (five when one holds a Destiny Knot, as in the games)
    knot = any(getattr(x, "held_item", None) == "DESTINY_KNOT" for x in (a, b))
    for stat in rng.sample(list(Pokemon.IV_KEYS), 5 if knot else 3):
        egg.ivs[stat] = rng.choice((a, b)).ivs.get(stat, egg.ivs[stat])
    egg.floor_ivs()
    from src.pokemon import natures   # (12-13: its nature from its own genes - or, as in the games, an Everstone
    stone = [x for x in (a, b) if getattr(x, "held_item", None) == "EVERSTONE" or getattr(x, "everstone", False)]
    egg.nature = natures.of(stone[0] if len(stone) == 1 else rng.choice(stone)) if stone else natures.roll(pid, egg.ivs)
    if ablib.is_hidden(game, mother) and rng.random() < 0.6:
        egg.ability_slot = ablib.HIDDEN_SLOT
    elif egg.ability_slot == ablib.HIDDEN_SLOT:
        egg.ability_slot = rng.randint(0, 1)
    egg.gender = roll_gender(game, pid, rng)
    egg.caught_region = game.story_manager.get_current_region()
    # (12-13) its egg moves: those either parent knows (Gen 6 on), after its level-1 moves - src/pokemon/wild_items.py
    from src.pokemon import wild_items, moves as movelib
    inherited = wild_items.inherited(game, egg, (a, b))
    egg.moves, egg.move_pool = [], []
    if inherited:
        start = [m for m in movelib.default_moves(game, egg) if m not in inherited]
        egg.moves = (start + inherited)[-movelib.MAX_MOVES:]
        egg.move_pool = start + inherited
    make_unhatched(game, egg)
    return egg


def make_unhatched(game, egg, steps=0):
    """Dress a Pokemon as an Egg (the egg sprite, the name EGG, no HP)."""
    egg.is_egg = True
    egg.egg_steps = steps
    egg.hatch_name = egg.display_name
    egg.display_name = "Egg"
    sprite = egg_sprite(game)
    if sprite is not None:
        egg.image = sprite
        egg.sidebar_image = sprite


def gift_egg(game, species):
    """An Egg of a species given to you (a person's gift, a battle's reward: Lavaridge's Wynaut, Riley's Riolu): onto your team,
    to hatch on your travels. -> the Egg."""
    from src.pokemon.data import Pokemon
    story = game.story_manager
    egg = Pokemon(game.loader.fetch_specific(int(species)), game.assets, size_mult=2.5)
    egg.level, egg.xp = 1, 0
    egg.caught_region = story.get_current_region()
    egg.moves, egg.move_pool = [], []
    make_unhatched(game, egg)
    story.player_team.append(egg)
    return egg


def egg_sprite(game):
    import os
    import pygame
    cache = game.__dict__.setdefault("_egg_sprite", {})
    if "img" not in cache:
        cache["img"] = None
        path = os.path.join(game.assets.pokemon_sprites_dir, "egg.png")
        try:
            cache["img"] = pygame.image.load(path).convert_alpha()
        except (pygame.error, FileNotFoundError):
            pass
    return cache["img"]


def hatch_hint(egg):
    """What the Summary says about an Egg, by how close it is to hatching."""
    left = HATCH_TRAVELS - getattr(egg, "egg_steps", 0)
    if left > 20:
        return "It looks like this Egg will take a long time to hatch."
    if left > 10:
        return "What will hatch from this? It doesn't seem close to hatching."
    if left > 4:
        return "It moves around inside sometimes. It must be close to hatching."
    return "Sounds can be heard coming from inside! It will hatch soon!"


# ---------------------------------------------------------------- the Day Care
def daycare(story):
    """This region's Day Care: {"mons": [up to 2 Pokemon], "steps": trips so far, "egg": ready?}."""
    return story._store().setdefault("daycare", {"mons": [], "steps": 0, "egg": False})


SOLO_TRAVELS_PER_LEVEL = 2   # (the one-Pokemon Day Care: a level for every two trips you make)
SOLO_FEE = 100               # (FireRed: $100, and $100 more for each level it grew)


def daycare_solo(story):
    """FireRed's Route 5 Day Care (Jordan 12-13): one Pokemon, no Eggs; it grows while you travel.
    {"mons": [one Pokemon or none], "steps": trips since it was left}."""
    return story._store().setdefault("daycare_solo", {"mons": [], "steps": 0})


def solo_levels(story):
    """How many levels the Pokemon left at the one-Pokemon Day Care has grown (to Lv 100 at most)."""
    dc = daycare_solo(story)
    if not dc["mons"]:
        return 0
    return max(0, min(100 - int(getattr(dc["mons"][0], "level", 1)), int(dc["steps"]) // SOLO_TRAVELS_PER_LEVEL))


def _ff_hatch(story):
    """A Hatching Pass Power working (Black 2's C-Gear): Eggs come along faster."""
    from src.world import boosts   # (any source's: src/world/boosts.py)
    return boosts.mult(story, "hatching")


def on_travel(game, rng=random):
    """A trip to another area: the Day Care counts towards an Egg, Eggs in the party towards
    hatching. Returns (party index of an Egg ready to hatch or None, lines to show)."""
    story = game.story_manager
    lines = []
    solo = daycare_solo(story)
    if solo["mons"]:
        solo["steps"] += 1
    dc = daycare(story)
    mons = dc["mons"]
    if str(story.get_current_region() or "").upper() in EXP_REGIONS:
        for m in mons:
            if getattr(m, "level", 100) < 100:
                m.gain_xp(max(1, int(m.xp_to_next * EXP_PER_TRIP)))
    if len(mons) == 2 and not dc["egg"] and compatible(game, *mons)[0]:
        dc["steps"] += 1
        need = max(1, EGG_TRAVELS * 2 // 3) if story.inventory.get("OVAL_CHARM", 0) > 0 else EGG_TRAVELS   # (the Oval Charm: Eggs
        if dc["steps"] >= need:                                                                             #  found sooner, B2W2)
            dc["egg"], dc["steps"] = True, 0
            lines.append("The Day Care couple found an Egg! Go and collect it at the Day Care.")
    team = story.player_team
    helpers = any(p and not getattr(p, "is_egg", False) and ablib.ability(game, p) in HATCH_HELPERS for p in team)
    ready = None
    for i, p in enumerate(team):
        if p is not None and getattr(p, "is_egg", False):
            _hm = _ff_hatch(story)   # (a Hatching Pass Power, 12-13: whole trips, rounded by chance)
            _go = (2 if helpers else 1)
            p.egg_steps = getattr(p, "egg_steps", 0) + (int(_go * _hm + rng.random()) if _hm != 1.0 else _go)
            if p.egg_steps >= HATCH_TRAVELS and ready is None:
                ready = i
    if ready is not None:   # (Eggs hatched, all told: the Battle Tree's IV judge looks once you've hatched 21)
        story.story_flags["eggs_hatched"] = int(story.story_flags.get("eggs_hatched", 0) or 0) + 1
        from src.world import feats as _feats
        _feats.note(story, "eggs")   # (Black 2's Egg Medals, 12-13)
        if getattr(story, "game", None) is not None:
            __import__("src.world.funfest", fromlist=["note"]).note(story.game, "egg")   # (Take a Walk with Eggs!)
    return ready, lines
