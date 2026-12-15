"""Battle Points (BP): won in battle facilities, spent at their Exchange Service Corners (Jordan 11-22: "add battle points ...
implement them for all walkable regions"; the facilities' own special rules are NOT built).

Earning (our streaks are shorter than the games', 5 / 10 wins, so a win pays as the games' sets do over seven):
  - each win in a Battle Frontier streak (Hoenn's seven + the Battle Maison, Johto's five): WIN_BP
  - beating a Frontier Brain: BRAIN_BP (Silver) / BRAIN_GOLD_BP (Gold), as the games' bonus for a Brain
  - each win on the Battle Subway (Black 2 / White 2): WIN_BP
Spending: SHOPS, each region's own counter, item for item and price for price from its game (Bulbapedia, 11-22):
  Emerald's Exchange Service Corner, HeartGold / SoulSilver's two stalls in the Frontier's plaza, Black 2 / White 2's Gear
  Station counters. Decorations, dolls and the items whose battle effect isn't built (Red Card, Eject Button, Binding Band,
  Absorb Bulb, Cell Battery; Air Balloon, retired here) are left out. TMs by their move (one TM list in every region).
Kept as a story flag, like the Game Corner's coins."""
BP_FLAG = "battle_points"
MAX_BP = 9999
WIN_BP = 1
BRAIN_BP, BRAIN_GOLD_BP = 10, 20

VITAMINS = [("PROTEIN", 1), ("CALCIUM", 1), ("IRON", 1), ("ZINC", 1), ("CARBOS", 1), ("HP_UP", 1)]
POWERS = [("POWER_BRACER", 16), ("POWER_BELT", 16), ("POWER_LENS", 16), ("POWER_BAND", 16), ("POWER_ANKLET", 16), ("POWER_WEIGHT", 16)]

# counter -> (its name, [(item key or "TM:<MOVE>", BP)])
SHOPS = {
    "emerald": ("Exchange Service Corner", VITAMINS + [
        ("LEFTOVERS", 48), ("WHITE_HERB", 48), ("QUICK_CLAW", 48), ("MENTAL_HERB", 48),
        ("BRIGHT_POWDER", 64), ("CHOICE_BAND", 64), ("KINGS_ROCK", 64), ("FOCUS_BAND", 64), ("SCOPE_LENS", 64),
        ("RAZOR_CLAW", 48),   # (11-23, Jordan: the Razor Claw for Weavile, at ORAS's Battle Maison price; the Maison lives in Hoenn's Frontier)
        ("BOTTLE_CAP", 48)]),   # (12-14, Jordan via the hub: Hoenn's Bottle Caps, for the Maison lobby's Hyper Trainer - ORAS had none)
    "hgss_items": ("Exchange Service Corner", VITAMINS + [("RARE_CANDY", 48)] + POWERS + [
        ("TOXIC_ORB", 16), ("FLAME_ORB", 16), ("WHITE_HERB", 32), ("POWER_HERB", 32),
        ("BRIGHT_POWDER", 48), ("FOCUS_BAND", 48), ("FOCUS_SASH", 48), ("CHOICE_BAND", 48), ("CHOICE_SCARF", 48),
        ("SCOPE_LENS", 48), ("MUSCLE_BAND", 48), ("RAZOR_CLAW", 48), ("RAZOR_FANG", 48)]),
    "hgss_tms": ("Exchange Service Corner (TMs)", [
        ("TM:AERIAL-ACE", 40), ("TM:BRICK-BREAK", 40), ("TM:U-TURN", 40), ("TM:X-SCISSOR", 64), ("TM:STONE-EDGE", 80),
        ("TM:EARTHQUAKE", 80), ("TM:SHADOW-BALL", 64), ("TM:ENERGY-BALL", 64), ("TM:SLUDGE-BOMB", 80), ("TM:DRAGON-PULSE", 80),
        ("TM:TOXIC", 32), ("TM:THUNDER-WAVE", 32), ("TM:WILL-O-WISP", 32), ("TM:ATTRACT", 32), ("TM:BULK-UP", 48),
        ("TM:CALM-MIND", 48)]),
    # Platinum's corners: HGSS's lists without the U-turn TM (Bulbapedia's Gen IV Battle Frontier, read 11-22)
    "plat_items": ("Exchange Service Corner", None),
    "plat_tms": ("Exchange Service Corner (TMs)", None),
    "b2w2_items": ("Exchange Service Corner", VITAMINS + [
        ("FIRE_STONE", 3), ("THUNDER_STONE", 3), ("WATER_STONE", 3), ("LEAF_STONE", 3),
        ("SCOPE_LENS", 8), ("WIDE_LENS", 8), ("MUSCLE_BAND", 8), ("WISE_GLASSES", 8), ("RAZOR_CLAW", 8), ("RAZOR_FANG", 8),
        ("BRIGHT_POWDER", 12), ("FOCUS_BAND", 12), ("ZOOM_LENS", 12), ("IRON_BALL", 12)] + POWERS + [
        ("TOXIC_ORB", 16), ("FLAME_ORB", 16), ("WHITE_HERB", 16), ("POWER_HERB", 16),
        ("CHOICE_BAND", 24), ("CHOICE_SPECS", 24), ("CHOICE_SCARF", 24), ("FOCUS_SASH", 24), ("LIFE_ORB", 24), ("RARE_CANDY", 24)]),
    # Orre's Battle Tower (S6c, 11-24): the fan game's tutor teaches any move for BP; here he sells the TMs (rule: tutors
    # sell TMs), Gen 3's strong ones; its item counter is Emerald's ("emerald")
    "orre_tms": ("Move Tutor's TMs", [
        ("TM:TOXIC", 32), ("TM:PROTECT", 32), ("TM:REST", 32), ("TM:RETURN", 32), ("TM:AERIAL-ACE", 40), ("TM:BRICK-BREAK", 40),
        ("TM:CALM-MIND", 48), ("TM:BULK-UP", 48), ("TM:DRAGON-CLAW", 48), ("TM:SHADOW-BALL", 64), ("TM:ICE-BEAM", 64),
        ("TM:THUNDERBOLT", 64), ("TM:FLAMETHROWER", 64), ("TM:PSYCHIC", 64), ("TM:EARTHQUAKE", 80)]),
    # Omega Ruby / Alpha Sapphire's Battle Maison (the Battle Resort's): its two attendants, beside Emerald's corner in Hoenn's
    # Frontier (Jordan's gap cards 12-13; Bulbapedia's Battle Maison, read 12-13)
    "oras_stats": ("Battle Maison exchange (stats)", [(k, 2) for k, _ in VITAMINS] + POWERS + [
        ("PROTECTOR", 32), ("WHIPPED_DREAM", 32), ("SACHET", 32), ("ELECTIRIZER", 32), ("UPGRADE", 32), ("DUBIOUS_DISC", 32),
        ("MAGMARIZER", 32), ("REAPER_CLOTH", 32), ("RARE_CANDY", 48), ("ABILITY_CAPSULE", 200)]),
    "oras_battle": ("Battle Maison exchange (held items)", [
        ("TOXIC_ORB", 16), ("FLAME_ORB", 16), ("WHITE_HERB", 32), ("POWER_HERB", 32), ("ABSORB_BULB", 32), ("LUMINOUS_MOSS", 32),
        ("CELL_BATTERY", 32), ("SNOWBALL", 32), ("RED_CARD", 32), ("EJECT_BUTTON", 32), ("WEAKNESS_POLICY", 32), ("RING_TARGET", 32),
        ("WISE_GLASSES", 48), ("CHOICE_SPECS", 48), ("SCOPE_LENS", 48), ("ZOOM_LENS", 48), ("WIDE_LENS", 48), ("MUSCLE_BAND", 48),
        ("FOCUS_BAND", 48), ("CHOICE_BAND", 48), ("CHOICE_SCARF", 48), ("ASSAULT_VEST", 48), ("FOCUS_SASH", 48), ("EXPERT_BELT", 48),
        ("RAZOR_CLAW", 48), ("RAZOR_FANG", 48), ("BRIGHT_POWDER", 48), ("LIFE_ORB", 48), ("IRON_BALL", 48), ("AIR_BALLOON", 48),
        ("BINDING_BAND", 48), ("SAFETY_GOGGLES", 48)]),
    "b2w2_tms": ("Exchange Service Corner (TMs)", [
        ("TM:PROTECT", 6), ("TM:SAFEGUARD", 6), ("TM:DOUBLE-TEAM", 6), ("TM:INCINERATE", 6), ("TM:BRICK-BREAK", 12),
        ("TM:FROST-BREATH", 12), ("TM:U-TURN", 12), ("TM:HIDDEN-POWER", 18), ("TM:SMACK-DOWN", 18), ("TM:ROUND", 18),
        ("TM:SWORDS-DANCE", 18), ("TM:SWAGGER", 18), ("TM:PLUCK", 18), ("TM:SLUDGE-WAVE", 24), ("TM:ALLY-SWITCH", 24),
        ("TM:QUASH", 24), ("TM:EXPLOSION", 24), ("TM:PSYCH-UP", 24)]),
}


def bp(story):
    return int(story.story_flags.get(BP_FLAG, 0) or 0)


def add_bp(story, n):
    """Win (or spend, n < 0) Battle Points. Returns how many were added."""
    before = bp(story)
    story.story_flags[BP_FLAG] = max(0, min(MAX_BP, before + int(n)))
    if int(n) > 0:
        from src.world import feats as _feats
        _feats.note(story, "bp", int(n))   # (Black 2's BP Wealthy Medal: BP earned, 12-13)
    return bp(story) - before


def stock(game, shop):
    """[(item key, BP)] of a counter, its TMs turned into our TM keys (a TM we don't have is left out)."""
    from src.pokemon import tms
    out = []
    for what, cost in SHOPS[shop][1]:
        if what.startswith("TM:"):
            what = tms.key_for_move(game, what[3:])
            if not what:
                continue
        out.append((what, cost))
    return out


def buy(game, item, cost):
    """Spend BP on one item. Returns a line to show."""
    from src.pokemon import tms
    story = game.story_manager
    name = tms.label(game, item) if tms.is_tm(item) else str(item).replace("_", " ").title()
    if tms.is_tm(item) and story.inventory.get(item, 0) > 0:
        return f"You already have {name}."
    if bp(story) < cost:
        return f"You need {cost} BP for {name}. You have {bp(story)}."
    if not story.add_item(item, 1):
        return f"Your Bag can't hold any more {name}."
    add_bp(story, -cost)
    return f"You got {name} for {cost} BP! You have {bp(story)} BP left."


SHOPS["plat_items"] = ("Exchange Service Corner", list(SHOPS["hgss_items"][1]))
SHOPS["plat_tms"] = ("Exchange Service Corner (TMs)", [t for t in SHOPS["hgss_tms"][1] if t[0] != "TM:U-TURN"])

# X / Y's Battle Maison shop (Kiloude City; Serebii's X / Y Battle Maison page, 11-30), price for price. Left out as above:
# the items whose battle effect isn't built (Absorb Bulb, Cell Battery, Red Card, Eject Button, Weakness Policy, Binding Band,
# Assault Vest, Air Balloon) and the Ability Capsule (no Ability swapping here).
SHOPS["xy_items"] = ("Battle Maison: items", [(k, 2) for k, _n in VITAMINS] + [(k, 16) for k, _n in POWERS] + [
    ("TOXIC_ORB", 16), ("FLAME_ORB", 16),
    ("WHITE_HERB", 32), ("POWER_HERB", 32), ("RING_TARGET", 32), ("PROTECTOR", 32), ("WHIPPED_DREAM", 32), ("SACHET", 32),
    ("ELECTIRIZER", 32), ("MAGMARIZER", 32), ("REAPER_CLOTH", 32), ("UP_GRADE", 32), ("DUBIOUS_DISC", 32),
    ("WISE_GLASSES", 48), ("CHOICE_SPECS", 48), ("CHOICE_SCARF", 48), ("SCOPE_LENS", 48), ("ZOOM_LENS", 48), ("WIDE_LENS", 48),
    ("MUSCLE_BAND", 48), ("FOCUS_BAND", 48), ("CHOICE_BAND", 48), ("FOCUS_SASH", 48), ("RAZOR_CLAW", 48), ("RAZOR_FANG", 48),
    ("BRIGHT_POWDER", 48), ("LIFE_ORB", 48), ("IRON_BALL", 48), ("SAFETY_GOGGLES", 48), ("RARE_CANDY", 48)])
SHOPS["xy_tms"] = ("Battle Maison: TMs", [
    ("TM:ROUND", 16), ("TM:INCINERATE", 16), ("TM:SWAGGER", 24), ("TM:QUASH", 24), ("TM:ROAR", 24), ("TM:SMACK-DOWN", 32),
    ("TM:SLUDGE-WAVE", 32), ("TM:STEEL-WING", 32), ("TM:EXPLOSION", 48), ("TM:RETALIATE", 48), ("TM:VOLT-SWITCH", 48),
    ("TM:DREAM-EATER", 48)])

# Sword / Shield's Battle Tower shop (Wyndon; Bulbapedia's Battle Tower (Galar) page, 12-06), price for price: the right
# attendant's held items. Left out as above: the Mints, Ability Capsule and Bottle Cap (no Nature / Ability swaps or Hyper
# Training here) and the items whose battle effect isn't built (Assault Vest, Eject Pack, Blunder Policy, Weakness Policy,
# Room Service, Terrain Extender, Throat Spray, Absorb Bulb, Luminous Moss, Snowball).
SHOPS["swsh_tower"] = ("Battle Tower: items", [   # (the right-hand attendant, Bulbapedia's whole list: Galar G4 12-14)
    ("ABILITY_CAPSULE", 50), ("BOTTLE_CAP", 25), ("CHOICE_BAND", 25), ("CHOICE_SPECS", 25), ("CHOICE_SCARF", 25),
    ("ASSAULT_VEST", 25), ("LIFE_ORB", 25), ("RED_CARD", 20), ("EJECT_BUTTON", 20), ("EJECT_PACK", 20), ("BLUNDER_POLICY", 20),
    ("WEAKNESS_POLICY", 20), ("FOCUS_SASH", 15), ("AIR_BALLOON", 15), ("WHITE_HERB", 15), ("MENTAL_HERB", 15),
    ("POWER_HERB", 15), ("ROOM_SERVICE", 15), ("LIGHT_CLAY", 15), ("TERRAIN_EXTENDER", 15), ("THROAT_SPRAY", 10),
    ("ADRENALINE_ORB", 10), ("ABSORB_BULB", 10), ("CELL_BATTERY", 10), ("LUMINOUS_MOSS", 10), ("SNOWBALL", 10)])
SHOPS["swsh_tower_mints"] = ("Battle Tower: Mints", [   # (the left-hand attendant: every Mint, 50 BP; Galar G4 12-14)
    (k + "_MINT", 50) for k in ("LONELY", "ADAMANT", "NAUGHTY", "BRAVE", "BOLD", "IMPISH", "LAX", "RELAXED", "MODEST", "MILD",
                                "RASH", "QUIET", "CALM", "GENTLE", "CAREFUL", "SASSY", "TIMID", "HASTY", "JOLLY", "NAIVE",
                                "SERIOUS")])
SHOPS["swsh_hammerlocke"] = ("Hammerlocke: BP exchange", [   # (Shield's, in Hammerlocke's middle Pokemon Center, 12-07)
    ("RARE_CANDY", 20), ("PP_UP", 10), ("POWER_BRACER", 10), ("POWER_BELT", 10), ("POWER_LENS", 10), ("POWER_BAND", 10),
    ("POWER_ANKLET", 10), ("POWER_WEIGHT", 10), ("MACHO_BRACE", 10), ("DESTINY_KNOT", 10), ("RAZOR_CLAW", 10),
    ("PROTECTOR", 10), ("REAPER_CLOTH", 10), ("WHIPPED_DREAM", 10), ("SACHET", 10), ("HP_UP", 2), ("PROTEIN", 2),
    ("IRON", 2), ("CALCIUM", 2), ("ZINC", 2), ("CARBOS", 2)])
# Blueberry Academy's School Store (The Indigo Disk, 12-10): only BP taken there - Scarlet's list and prices (Bulbapedia's
# Blueberry Academy page). Left out, not in our game: Dragon Scale, Protector, Electirizer, Magmarizer, Dubious Disc and
# Metal Alloy (on Paldea's final-pass list). TMs by their move, as everywhere.
SHOPS["sv_blueberry"] = ("School Store", [
    ("MAX_REVIVE", 60), ("ETHER", 5), ("MAX_ETHER", 15), ("ELIXIR", 20), ("MAX_ELIXIR", 60), ("HP_UP", 50), ("PROTEIN", 50),
    ("IRON", 50), ("CARBOS", 50), ("CALCIUM", 50), ("ZINC", 50), ("PP_UP", 50), ("EXP_CANDY_M", 10), ("EXP_CANDY_L", 35),
    ("RARE_CANDY", 100), ("DRAGON_SCALE", 250), ("UPGRADE", 250), ("PROTECTOR", 250),
    ("ELECTIRIZER", 250), ("MAGMARIZER", 250), ("DUBIOUS_DISC", 250), ("METAL_ALLOY", 300)] + [("TM:" + m, n) for m, n in (
        ("CHARM", 10), ("PROTECT", 10), ("HEX", 15), ("SNARL", 10), ("ICY-WIND", 10), ("LOW-SWEEP", 15), ("STORED-POWER", 10),
        ("DRAGON-TAIL", 10), ("U-TURN", 15), ("BULK-UP", 15), ("REFLECT", 10), ("LIGHT-SCREEN", 10), ("ROCK-BLAST", 15),
        ("GRASS-KNOT", 15), ("THUNDER-WAVE", 10), ("ROCK-SLIDE", 25), ("TAUNT", 15), ("SWORDS-DANCE", 25), ("BODY-PRESS", 40),
        ("DRAGON-DANCE", 25), ("SUBSTITUTE", 25), ("IRON-DEFENSE", 10), ("WILL-O-WISP", 15), ("CRUNCH", 40), ("TRICK", 25),
        ("LIQUIDATION", 50), ("GIGA-DRAIN", 40), ("AURA-SPHERE", 40), ("TAILWIND", 25), ("DRAGON-PULSE", 40),
        ("HYPER-VOICE", 40), ("HEAT-WAVE", 50), ("ENERGY-BALL", 50), ("ICE-SPINNER", 50), ("FLAMETHROWER", 50),
        ("THUNDERBOLT", 50), ("PLAY-ROUGH", 50), ("CALM-MIND", 15), ("HELPING-HAND", 10), ("EARTH-POWER", 50),
        ("ICE-BEAM", 50), ("NASTY-PLOT", 25), ("FIRE-BLAST", 60), ("HYDRO-PUMP", 60), ("BLIZZARD", 60), ("SLUDGE-BOMB", 50),
        ("EARTHQUAKE", 60), ("STONE-EDGE", 60), ("OUTRAGE", 60), ("OVERHEAT", 60), ("FOCUS-BLAST", 60), ("LEAF-STORM", 60),
        ("HURRICANE", 60), ("TRICK-ROOM", 25), ("BUG-BUZZ", 50), ("HYPER-BEAM", 70), ("BRAVE-BIRD", 60), ("FLARE-BLITZ", 60),
        ("THUNDER", 60), ("TERA-BLAST", 40), ("ICICLE-SPEAR", 50), ("FLIP-TURN", 25), ("DUAL-WINGBEAT", 25), ("SCALE-SHOT", 50))])
SHOPS["sv_blueberry_tms"] = ("League Club TMs", [   # (the Club Room's TM seller, Jordan 12-10: The Indigo Disk's TMs - Draco
    # Meteor, Steel Beam, the starters' moves, TM172-229 - at the School Store's top TM prices, 70 for the strongest, 60 the rest)
    ("TM:DRACO-METEOR", 70), ("TM:STEEL-BEAM", 70), ("TM:BLAST-BURN", 70), ("TM:HYDRO-CANNON", 70),
    ("TM:FRENZY-PLANT", 70), ("TM:ROAR", 60), ("TM:CHARGE", 60), ("TM:HAZE", 60), ("TM:TOXIC", 60),
    ("TM:SAND-TOMB", 60), ("TM:SPITE", 60), ("TM:GRAVITY", 60), ("TM:SMACK-DOWN", 60), ("TM:GYRO-BALL", 60),
    ("TM:KNOCK-OFF", 60), ("TM:BUG-BITE", 60), ("TM:SUPER-FANG", 60), ("TM:VACUUM-WAVE", 60), ("TM:LUNGE", 60),
    ("TM:HIGH-HORSEPOWER", 60), ("TM:ICICLE-SPEAR", 60), ("TM:SCALD", 60), ("TM:HEAT-CRASH", 60),
    ("TM:SOLAR-BLADE", 60), ("TM:UPROAR", 60), ("TM:FOCUS-PUNCH", 60), ("TM:WEATHER-BALL", 60),
    ("TM:GRASSY-GLIDE", 60), ("TM:BURNING-JEALOUSY", 60), ("TM:FLIP-TURN", 60), ("TM:DUAL-WINGBEAT", 60),
    ("TM:POLTERGEIST", 60), ("TM:LASH-OUT", 60), ("TM:SCALE-SHOT", 60), ("TM:MISTY-EXPLOSION", 60),
    ("TM:PAIN-SPLIT", 60), ("TM:PSYCH-UP", 60), ("TM:DOUBLE-EDGE", 60), ("TM:ENDEAVOR", 60), ("TM:PETAL-BLIZZARD", 60),
    ("TM:TEMPER-FLARE", 60), ("TM:WHIRLPOOL", 60), ("TM:MUDDY-WATER", 60), ("TM:SUPERCELL-SLAM", 60),
    ("TM:ELECTROWEB", 60), ("TM:TRIPLE-AXEL", 60), ("TM:COACHING", 60), ("TM:SLUDGE-WAVE", 60),
    ("TM:SCORCHING-SANDS", 60), ("TM:FEATHER-DANCE", 60), ("TM:FUTURE-SIGHT", 60), ("TM:EXPANDING-FORCE", 60),
    ("TM:SKITTER-SMACK", 60), ("TM:METEOR-BEAM", 60), ("TM:THROAT-CHOP", 60), ("TM:BREAKING-SWIPE", 60),
    ("TM:METAL-SOUND", 60), ("TM:CURSE", 60), ("TM:HARD-PRESS", 60), ("TM:DRAGON-CHEER", 60),
    ("TM:ALLURING-VOICE", 60), ("TM:PSYCHIC-NOISE", 60), ("TM:UPPER-HAND", 60)])

# Ultra Sun / Ultra Moon's Battle Tree (Bulbapedia's Battle Tree page, 12-10; Alola batch 20): its three exchange
# counters, price for price - the left one's evolution items, the middle one's held items, the right one's Mega Stones
# (Ultra Sun / Ultra Moon's list).
SHOPS["usum_tree_left"] = ("Battle Tree: evolution items", [(k, 32) for k in (
    "KINGS_ROCK", "DEEP_SEA_TOOTH", "DEEP_SEA_SCALE", "DRAGON_SCALE", "UP_GRADE", "DUBIOUS_DISC", "PROTECTOR",
    "ELECTIRIZER", "MAGMARIZER", "REAPER_CLOTH", "WHIPPED_DREAM", "SACHET")])
SHOPS["usum_tree_middle"] = ("Battle Tree: held items", [
    ("TOXIC_ORB", 16), ("FLAME_ORB", 16), ("IRON_BALL", 16), ("RING_TARGET", 16), ("WHITE_HERB", 24), ("MENTAL_HERB", 24),
    ("POWER_HERB", 24), ("FOCUS_SASH", 32), ("AIR_BALLOON", 32), ("RED_CARD", 32), ("EJECT_BUTTON", 32),
    ("WEAKNESS_POLICY", 32), ("CHOICE_BAND", 48), ("CHOICE_SPECS", 48), ("CHOICE_SCARF", 48), ("LIFE_ORB", 48),
    ("ROCKY_HELMET", 48), ("ASSAULT_VEST", 48), ("SAFETY_GOGGLES", 48), ("TERRAIN_EXTENDER", 48), ("PROTECTIVE_PADS", 48)])
SHOPS["usum_tree_right"] = ("Battle Tree: Mega Stones", [(k, 64) for k in (
    "ABSOLITE", "GALLADITE", "GLALITITE", "PINSIRITE", "GARCHOMPITE", "KANGASKHANITE", "GYARADOSITE", "MAWILITE",
    "GENGARITE", "GARDEVOIRITE", "SHARPEDONITE", "SCEPTILITE", "BANETTITE", "BEEDRILLITE", "AUDINITE", "MEDICHAMITE",
    "ALTARIANITE", "AMPHAROSITE", "STEELIXITE", "CAMERUPTITE", "BLAZIKENITE", "SCIZORITE", "TYRANITARITE", "PIDGEOTITE",
    "ALAKAZITE", "AERODACTYLITE", "HERACRONITE", "HOUNDOOMINITE", "SALAMENCITE", "AGGRONITE", "LOPUNNITE", "MEWTWONITE_X",
    "MEWTWONITE_Y", "METAGROSSITE", "SLOWBRONITE", "SABLENITE", "ABOMASITE", "MANECTITE", "SWAMPERTITE", "LATIASITE",
    "LATIOSITE", "LUCARIONITE")])

# Ultra Sun / Ultra Moon's Battle Royal Dome (Bulbapedia's Battle Royal Dome page; Alola gap G2, 12-14): its three
# exchange counters, price for price (the third counter is the battles' receptionist: src/world/alola_gaps.py).
SHOPS["usum_royal_1"] = ("Battle Royal Dome: stat items", [(k, 2) for k, _ in VITAMINS] + [("RARE_CANDY", 48), ("ABILITY_CAPSULE", 100)])
SHOPS["usum_royal_2"] = ("Battle Royal Dome: Power items", POWERS + [("EVERSTONE", 16)])
SHOPS["usum_royal_4"] = ("Battle Royal Dome: held items", [(k, 48) for k in (
    "BRIGHT_POWDER", "QUICK_CLAW", "SOOTHE_BELL", "SCOPE_LENS", "LEFTOVERS", "SHELL_BELL", "MUSCLE_BAND", "WISE_GLASSES",
    "EXPERT_BELT", "ZOOM_LENS", "METRONOME", "DESTINY_KNOT", "ICY_ROCK", "SMOOTH_ROCK", "HEAT_ROCK", "DAMP_ROCK",
    "FLOAT_STONE", "BINDING_BAND")])
