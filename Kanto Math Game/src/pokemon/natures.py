"""Natures (Jordan 12-13, the natures patch): every Pokemon has one of the games' 25 natures.

As in the games: a nature raises one stat x1.1 and lowers another x0.9 (never HP); the five where the two are the
same stat (Hardy, Docile, Serious, Bashful, Quirky) change nothing. The games' own order: number n raises
STATS[n // 5] and lowers STATS[n % 5].

A Mint (Sword / Shield on, items.MINTS) leaves the nature as it is but its stats grow as the Mint's nature's would:
pokemon.mint holds that nature (the Serious Mint's "SERIOUS" makes them even). The stat effect is the Mint's if it
has one, else its own nature's (effect / mult below; data.Pokemon.stat_value uses them).

A new Pokemon's nature comes from its species and its rolled genes (IVs), much as the games work it out from a
Pokemon's personality value: nothing more is drawn from the random rolls, so no region's seeded checks move.
A Pokemon from a save made before natures gets one the same way as it loads (from its saved genes, so the same
one every time) and keeps it from the next save on.

Hooks that build on this: Orre's Hyper / Reverse Mode and Purify Chamber, Synchronize (a lead's nature passed to a
wild Pokemon: set_nature), the Battle Frontier's Judge, an Everstone parent's nature passed to its Egg
(breeding.make_egg).
"""

import zlib

STATS = ("ATTACK", "DEFENSE", "SPEED", "SPATK", "SPDEF")
NATURES = ("HARDY", "LONELY", "BRAVE", "ADAMANT", "NAUGHTY",
           "BOLD", "DOCILE", "RELAXED", "IMPISH", "LAX",
           "TIMID", "HASTY", "SERIOUS", "JOLLY", "NAIVE",
           "MODEST", "MILD", "QUIET", "BASHFUL", "RASH",
           "CALM", "GENTLE", "SASSY", "CAREFUL", "QUIRKY")
NEUTRAL = tuple(n for i, n in enumerate(NATURES) if i // 5 == i % 5)
SHORT = {"ATTACK": "Atk", "DEFENSE": "Def", "SPEED": "Spe", "SPATK": "SpA", "SPDEF": "SpD"}
_IV_ORDER = ("HP", "ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")
_ALIAS = {"SPECIAL-ATTACK": "SPATK", "SPECIAL-DEFENSE": "SPDEF", "SPA": "SPATK", "SPD": "SPDEF", "ATK": "ATTACK",
          "DEF": "DEFENSE", "SPE": "SPEED"}


def norm(name):
    """'adamant' / 'Adamant' -> 'ADAMANT'; None for anything that isn't a nature."""
    key = str(name or "").strip().upper()
    return key if key in NATURES else None


def stats_of(name):
    """(raised, lowered) for a nature, None for a neutral one (or no nature)."""
    key = norm(name)
    if not key:
        return None
    i = NATURES.index(key)
    return None if i // 5 == i % 5 else (STATS[i // 5], STATS[i % 5])


def roll(species_id, ivs):
    """A nature worked out from a Pokemon's species and genes: the same Pokemon always gets the same one, and nothing
    is drawn from random (so seeded rolls everywhere stay where they were)."""
    key = f"{int(species_id or 0)}:" + ",".join(str(int((ivs or {}).get(k, 15))) for k in _IV_ORDER)
    return NATURES[zlib.crc32(key.encode()) % 25]


def of(pokemon):
    """Its nature (always one of NATURES): an old object without one gets one rolled in and kept."""
    nat = norm(pokemon.__dict__.get("nature"))
    if not nat:
        nat = roll(getattr(pokemon, "id", 0), getattr(pokemon, "ivs", None))
        pokemon.__dict__["nature"] = nat
    return nat


def set_nature(pokemon, name):
    """Give it a nature (a trainer's set, Synchronize, a story Pokemon): ignored if the name isn't one."""
    key = norm(name)
    if key:
        pokemon.nature = key
    return key


def effect(pokemon):
    """(raised, lowered) its stats grow by - the Mint's nature if it took one, else its own; None if even."""
    mint = norm(pokemon.__dict__.get("mint"))
    return stats_of(mint) if mint else stats_of(of(pokemon))


def mult(pokemon, stat):
    """1.1, 0.9 or 1.0 on a stat (HP is never touched)."""
    stat = _ALIAS.get(str(stat).upper(), str(stat).upper())
    pair = effect(pokemon)
    if not pair:
        return 1.0
    return 1.1 if stat == pair[0] else 0.9 if stat == pair[1] else 1.0


def label(pokemon):
    """'Adamant', 'Adamant (Jolly Mint)' - the summary screen's row."""
    nat = of(pokemon).title()
    mint = norm(pokemon.__dict__.get("mint"))
    return f"{nat} ({mint.title()} Mint)" if mint and mint != of(pokemon) else nat


def describe(pokemon):
    """'+Atk -SpA', or 'no stat changed'."""
    pair = effect(pokemon)
    return f"+{SHORT[pair[0]]} -{SHORT[pair[1]]}" if pair else "no stat changed"
