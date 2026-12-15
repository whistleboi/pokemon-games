# [REF-0095: Z-Moves and Terastal]
"""Z-Moves and Terastal (Jordan, 11-03), used like Mega Evolution: once you have the key item, the
battle's Z-MOVE / TERA button works in every region, once per battle.

Z-Moves: the Z-Ring comes with your first Alola trial (a Z-Crystal as its prize). A Pokemon holding a
Z-Crystal (given from the Bag, which keeps it, as in Sun / Moon; won from the Kahunas and Captains, or
bought in Alola's Poke Marts as you clear trials) can turn a damaging move of the crystal's type into its
Z-Move: the games' names, power from the move's (the games' table), it never misses, and no added
effects. Alola's Leaders use theirs too.

Terastal: the Tera Orb comes when you reach Paldea, and works there only (for now, Jordan 11-03).
Every Pokemon has a Tera Type (one of its own types, until changed): Terastallizing makes it that type
for the rest of the battle; its moves of its
old types keep their bonus, and a Tera Type it already had gets twice the bonus. 50 Tera Shards of a
type change a Pokemon's Tera Type, at the chef of Medali's Treasure Eatery (src/world/paldea_tera_chef.py); no Mart sells
them, and the Tera Orb empties when used, recharging at a Pokemon Center or a Tera crystal (12-14, Paldea gap G3: Scarlet's
rules - till then 10 shards from the Bag, sold in Marts, and an Orb that never emptied). Paldea's Leaders
Terastallize their last Pokemon into their Gym's type.
"""
import random

TYPES = ("NORMAL", "FIRE", "WATER", "ELECTRIC", "GRASS", "ICE", "FIGHTING", "POISON", "GROUND", "FLYING",
         "PSYCHIC", "BUG", "ROCK", "GHOST", "DRAGON", "DARK", "STEEL", "FAIRY")
CRYSTAL = {"NORMAL": "NORMALIUM_Z", "FIRE": "FIRIUM_Z", "WATER": "WATERIUM_Z", "ELECTRIC": "ELECTRIUM_Z",
           "GRASS": "GRASSIUM_Z", "ICE": "ICIUM_Z", "FIGHTING": "FIGHTINIUM_Z", "POISON": "POISONIUM_Z",
           "GROUND": "GROUNDIUM_Z", "FLYING": "FLYINIUM_Z", "PSYCHIC": "PSYCHIUM_Z", "BUG": "BUGINIUM_Z",
           "ROCK": "ROCKIUM_Z", "GHOST": "GHOSTIUM_Z", "DRAGON": "DRAGONIUM_Z", "DARK": "DARKINIUM_Z",
           "STEEL": "STEELIUM_Z", "FAIRY": "FAIRIUM_Z"}
Z_MOVE = {"NORMAL": "Breakneck Blitz", "FIRE": "Inferno Overdrive", "WATER": "Hydro Vortex",
          "ELECTRIC": "Gigavolt Havoc", "GRASS": "Bloom Doom", "ICE": "Subzero Slammer",
          "FIGHTING": "All-Out Pummeling", "POISON": "Acid Downpour", "GROUND": "Tectonic Rage",
          "FLYING": "Supersonic Skystrike", "PSYCHIC": "Shattered Psyche", "BUG": "Savage Spin-Out",
          "ROCK": "Continental Crush", "GHOST": "Never-Ending Nightmare", "DRAGON": "Devastating Drake",
          "DARK": "Black Hole Eclipse", "STEEL": "Corkscrew Crash", "FAIRY": "Twinkle Tackle"}
Z_RING, TERA_ORB = "Z_RING", "TERA_ORB"
SHARDS_TO_CHANGE = 50
ORB_EMPTY = "pd_tera_orb_empty"   # (story flag: the Tera Orb was used and wants charging - a Center or a Tera crystal)


def orb_charged(story):
    return not story.story_flags.get(ORB_EMPTY)


WILD_TERA_CHANCE = 1 / 50   # (Paldea's wild Pokemon that come Terastallized - any type, often not their own; Scarlet's)


def wild_tera(game, mon, rng=random):
    """A newly met wild Pokemon in Paldea: now and then it shimmers, Terastallized as the battle starts, with a Tera Type
    that is any of the 18 - kept if you catch it (G3 12-14, Bulbapedia's Terastal phenomenon page)."""
    if (getattr(mon, "_set_tera", False) or getattr(mon, "raid_stage", None) or getattr(mon, "tera_crystal", None)
            or mon.__dict__.get("_hp_mult")):   # (a set encounter - a legend, a raid, a boss: its own Tera Type stays, 12-15)
        return mon
    try:
        if game.story_manager.get_current_region() != "PALDEA" or rng.random() >= WILD_TERA_CHANCE:
            return mon
    except Exception:
        return mon
    mon.tera_type = rng.choice(TYPES)
    mon._wild_tera = True
    return mon


def recharge(story):
    """A Pokemon Center or a Tera crystal fills the Tera Orb again. True if it was empty."""
    return bool(story.story_flags.pop(ORB_EMPTY, None))


SHARD_PRICE = 300
# Crystals Alola's Marts sell, by the region's badges (the trials the games give them at).
CRYSTAL_SHOP = {1: ("WATERIUM_Z", "FIRIUM_Z", "GRASSIUM_Z"), 2: ("ELECTRIUM_Z", "GHOSTIUM_Z", "FAIRIUM_Z"),
                3: ("FLYINIUM_Z", "PSYCHIUM_Z", "BUGINIUM_Z"), 4: ("ICIUM_Z", "POISONIUM_Z", "STEELIUM_Z",
                                                                  "DRAGONIUM_Z")}
ITEM_TEXT = {Z_RING: "A ring that lets your Pokemon use Z-Moves (the Z-MOVE button in battle, once a battle).",
             TERA_ORB: "An orb that lets a Pokemon Terastallize into its Tera Type (the TERA button). It empties when used: a "
                       "Pokemon Center or a Tera crystal charges it again."}
for _t, _c in CRYSTAL.items():
    ITEM_TEXT[_c] = (f"A Z-Crystal: with the Z-Ring, it turns a {_t.title()}-type move into the Z-Move "
                     f"{Z_MOVE[_t]}.")
    ITEM_TEXT[f"{_t}_TERA_SHARD"] = (f"The chef at Medali's Treasure Eatery cooks {SHARDS_TO_CHANGE} into a meal that "
                                     f"changes a Pokemon's Tera Type to {_t.title()}.")
# Species Z-Crystals (Alola batch 19, Ultra Sun / Ultra Moon's): held by its own species (any form, or the one form named)
# knowing the move, the Z-Move is that species' own: the games' fixed power, its own added effect.
# crystal: ([(species, form or None)], the move, its Z-Move, power, category (None: the move's own), effect)
# Effects: "paralyze" (always), "crit" (a higher critical-hit chance), "psychic_terrain" (after the hit), "no_terrain"
# (ends the terrain), "raise_all" (+1 to each of the user's stats after the hit), "evoboost" (a status Z-Move: +2 to
# each), "three_quarters" (3/4 of the target's HP left), "best_side" (physical or special, the user's higher Attack).
SPECIES_Z = {
    "PIKANIUM_Z": ([(25, None)], "VOLT-TACKLE", "Catastropika", 210, "PHYSICAL", None),
    "PIKASHUNIUM_Z": ([(25, f"{_c}_cap") for _c in ("original", "hoenn", "sinnoh", "unova", "kalos", "alola", "partner")], "THUNDERBOLT", "10,000,000 Volt Thunderbolt", 195, "SPECIAL", "crit"),
    "ALORAICHIUM_Z": ([(26, "alolan")], "THUNDERBOLT", "Stoked Sparksurfer", 175, "SPECIAL", "paralyze"),
    "DECIDIUM_Z": ([(724, None)], "SPIRIT-SHACKLE", "Sinister Arrow Raid", 180, "PHYSICAL", None),
    "INCINIUM_Z": ([(727, None)], "DARKEST-LARIAT", "Malicious Moonsault", 180, "PHYSICAL", None),
    "PRIMARIUM_Z": ([(730, None)], "SPARKLING-ARIA", "Oceanic Operetta", 195, "SPECIAL", None),
    "EEVIUM_Z": ([(133, None)], "LAST-RESORT", "Extreme Evoboost", 0, "STATUS", "evoboost"),
    "SNORLIUM_Z": ([(143, None)], "GIGA-IMPACT", "Pulverizing Pancake", 210, "PHYSICAL", None),
    "MEWNIUM_Z": ([(151, None)], "PSYCHIC", "Genesis Supernova", 185, "SPECIAL", "psychic_terrain"),
    "MARSHADIUM_Z": ([(802, None)], "SPECTRAL-THIEF", "Soul-Stealing 7-Star Strike", 195, "PHYSICAL", None),
    "KOMMONIUM_Z": ([(784, None)], "CLANGING-SCALES", "Clangorous Soulblaze", 185, "SPECIAL", "raise_all"),
    "LYCANIUM_Z": ([(745, None)], "STONE-EDGE", "Splintered Stormshards", 190, "PHYSICAL", "no_terrain"),
    "MIMIKIUM_Z": ([(778, None)], "PLAY-ROUGH", "Let's Snuggle Forever", 190, "PHYSICAL", None),
    "TAPUNIUM_Z": ([(785, None), (786, None), (787, None), (788, None)], "NATURES-MADNESS", "Guardian of Alola", 0,
                   "SPECIAL", "three_quarters"),
    "SOLGANIUM_Z": ([(791, None), (800, "dusk_mane")], "SUNSTEEL-STRIKE", "Searing Sunraze Smash", 200, "PHYSICAL", None),
    "LUNALIUM_Z": ([(792, None), (800, "dawn_wings")], "MOONGEIST-BEAM", "Menacing Moonraze Maelstrom", 200, "SPECIAL",
                   None),
    # (Ultra Burst isn't built: Dusk Mane / Dawn Wings Necrozma holding it use the Z-Move as they are)
    "ULTRANECROZIUM_Z": ([(800, "dusk_mane"), (800, "dawn_wings"), (800, "ultra")], "PHOTON-GEYSER",
                         "Light That Burns the Sky", 200, None, "best_side"),
}
_FOR = {"PIKANIUM_Z": "Pikachu", "PIKASHUNIUM_Z": "Pikachu", "ALORAICHIUM_Z": "Alolan Raichu", "DECIDIUM_Z": "Decidueye",
        "INCINIUM_Z": "Incineroar", "PRIMARIUM_Z": "Primarina", "EEVIUM_Z": "Eevee", "SNORLIUM_Z": "Snorlax", "MEWNIUM_Z": "Mew",
        "MARSHADIUM_Z": "Marshadow", "KOMMONIUM_Z": "Kommo-o", "LYCANIUM_Z": "Lycanroc", "MIMIKIUM_Z": "Mimikyu",
        "TAPUNIUM_Z": "the island guardians", "SOLGANIUM_Z": "Solgaleo", "LUNALIUM_Z": "Lunala",
        "ULTRANECROZIUM_Z": "Necrozma fused with Solgaleo or Lunala"}
for _c, (_who, _mv, _zn, _pw, _cat, _fx) in SPECIES_Z.items():
    ITEM_TEXT[_c] = (f"A Z-Crystal for {_FOR[_c]}: with the Z-Ring, it turns {_mv.replace('-', ' ').title()} into "
                     f"{_zn}.")
# Colress's N-Solarizer / N-Lunarizer (batch 19): Necrozma fused with Solgaleo / Lunala, for the Solganium / Lunalium /
# Ultranecrozium Z (src/pokemon/fusion.py).
from src.pokemon import fusion as _fusion   # noqa: E402
ITEM_TEXT.update(_fusion.ITEM_TEXT)
KEY_ITEMS = {Z_RING, TERA_ORB} | set(CRYSTAL.values()) | set(SPECIES_Z) | set(_fusion.FUSERS)


def is_crystal(item):
    """Any Z-Crystal: a type's or a species' own."""
    return item in CRYSTAL_TYPE or item in SPECIES_Z


def _species_form(mon):
    sid = int(getattr(mon, "id", 0) or 0)
    meta = int(getattr(mon, "meta_id", None) or sid)
    return meta, str(getattr(mon, "form", None) or "normal").lower()


def species_z(mon, move=None):
    """(crystal, move, Z-Move name, power, category, effect) if this Pokemon holds its own species' Z-Crystal (and the
    move, when one is given, is the one it powers up), else None."""
    item = getattr(mon, "held_item", None)
    row = SPECIES_Z.get(item)
    if not row:
        return None
    who, mv, zname, power, cat, fx = row
    meta, form = _species_form(mon)
    if not any(meta == s and (f is None or form == f) for s, f in who):
        return None
    if move is not None and str(move).upper() != mv:
        return None
    return item, mv, zname, power, cat, fx


def shard_type(item):
    return item[:-len("_TERA_SHARD")] if str(item).endswith("_TERA_SHARD") else None


def z_power(power):
    """The games' Z-Move power from the move's power."""
    p = power or 0
    for limit, z in ((55, 100), (65, 120), (75, 140), (85, 160), (95, 175), (100, 180), (110, 185), (125, 190),
                     (130, 195)):
        if p <= limit:
            return z
    return 200


def crystals(story):
    """The Z-Crystals you have: in the Bag, or won as an Alola trial's prize (its 'badge')."""
    have = {k for k, q in story.inventory.items() if q and (k in CRYSTAL.values() or k in SPECIES_Z)}
    have |= {b for blist in story.badges.values() for b in blist if b in CRYSTAL.values()}
    return have


CRYSTAL_TYPE = {c: t for t, c in CRYSTAL.items()}


def held_crystal_type(mon):
    """The type of the Z-Crystal this Pokemon holds, or None."""
    return CRYSTAL_TYPE.get(getattr(mon, "held_item", None))


def tera_type(mon):
    """The Pokemon's Tera Type (set when first needed: one of its own types)."""
    t = getattr(mon, "tera_type", None)
    if not t:
        own = [x for x in (getattr(mon, "types", None) or []) if x in TYPES]
        t = mon.tera_type = random.choice(own) if own else "NORMAL"
    return t


def give_key_items(story):
    """The Z-Ring with your first Alola trial, the Tera Orb in Paldea. Returns the lines to show."""
    lines = []
    inv = story.inventory
    for b in story.badges.get("ALOLA", []):  # a trial's crystal goes in the Bag, to give to a Pokemon
        if b in CRYSTAL_TYPE and not inv.get(b):
            inv[b] = 1
    if not inv.get(Z_RING) and (story.badges.get("ALOLA") or crystals(story)):
        inv[Z_RING] = 1
        lines += ["You received a Z-RING!", "With a Z-Crystal, your Pokemon can unleash a Z-Move once per battle!"]
    if not inv.get(TERA_ORB) and story.get_current_region() == "PALDEA" and story.story_flags.get("pd_tera_orb"):   # (Nemona's
        #  gift at the foot of the Academy's stairs, 12-07: the event gives it; this only puts it back if it went missing)
        inv[TERA_ORB] = 1
        lines += ["You received the TERA ORB!", "Your Pokemon can Terastallize into their Tera Type once per battle!"]
    return lines


def mart_stock(story):
    """Alola's Marts: the Z-Crystals for its badges. (Paldea's sold Tera Shards till G3, 12-14: Scarlet's Marts don't.)"""
    region = story.get_current_region()
    if region == "ALOLA":
        badges = len(story.badges.get("ALOLA", []))
        have = crystals(story)
        return [c for n, cs in CRYSTAL_SHOP.items() if badges >= n for c in cs if c not in have]
    return []
