# [REF-0070: Pokémon Contest Rules]
"""
Contest rules shared by the hall, the contest itself, the Bag and saves.

Conditions (Cool / Beauty / Cute / Smart / Tough) run 0-255 and are raised by
feeding Pokeblocks. Each Pokeblock also adds Sheen; once Sheen is full the
Pokémon won't eat any more, so a Pokémon can only be polished so far.
"""

CATEGORIES = ("COOL", "BEAUTY", "CUTE", "SMART", "TOUGH")
RANKS = ("NORMAL", "SUPER", "HYPER", "MASTER")

# Gym badges (in the hall's region) needed to enter each rank, as well as a
# win at the rank below in the same category.
RANK_BADGES = {"NORMAL": 0, "SUPER": 2, "HYPER": 4, "MASTER": 6}
RANK_PRIZE = {"NORMAL": 500, "SUPER": 1000, "HYPER": 2000, "MASTER": 4000}

# A move's contest category comes from its type.
TYPE_CATEGORY = {
    "FIRE": "COOL", "DRAGON": "COOL", "FLYING": "COOL", "ELECTRIC": "COOL",
    "WATER": "BEAUTY", "ICE": "BEAUTY", "FAIRY": "BEAUTY",
    "NORMAL": "CUTE", "GRASS": "CUTE", "BUG": "CUTE",
    "PSYCHIC": "SMART", "GHOST": "SMART", "DARK": "SMART",
    "ROCK": "TOUGH", "GROUND": "TOUGH", "FIGHTING": "TOUGH", "POISON": "TOUGH", "STEEL": "TOUGH",
}

CATEGORY_COLOR = {
    # Cool a deep orange-red and Cute a bright magenta-pink, so they read apart (Jordan).
    "COOL": (214, 72, 24), "BEAUTY": (60, 110, 230), "CUTE": (236, 110, 214),
    "SMART": (60, 170, 80), "TOUGH": (230, 190, 40),
}

POKEBLOCKS = {
    "RED_POKEBLOCK": "COOL", "BLUE_POKEBLOCK": "BEAUTY", "PINK_POKEBLOCK": "CUTE",
    "GREEN_POKEBLOCK": "SMART", "YELLOW_POKEBLOCK": "TOUGH",
}
# Omega Ruby / Alpha Sapphire (Hoenn G9 part 4, 12-14; Bulbapedia "Pokeblock"): each colour has a "+" block, and Rainbow
# blocks raise all five conditions. They're only made (the Kit, the Blender), never sold; POKEBLOCKS stays the five sold.
PLUS_BLOCKS = {k + "_PLUS": v for k, v in POKEBLOCKS.items()}
RAINBOW_BLOCKS = {"RAINBOW_POKEBLOCK": "ALL", "RAINBOW_POKEBLOCK_PLUS": "ALL"}
ALL_POKEBLOCKS = dict(POKEBLOCKS, **PLUS_BLOCKS, **RAINBOW_BLOCKS)
ORAS_GAIN, ORAS_GAIN_PLUS = 8, 16
ORAS_FALLOFF = ((1024, 2), (768, 3), (512, 4), (256, 6))   # (conditions adding up to at least this: a plain block gives this)


def block_conditions(block):
    c = ALL_POKEBLOCKS.get(block)
    return list(CATEGORIES) if c == "ALL" else ([c] if c else [])


def oras_gain(pokemon, block):
    """How much one block raises each of its conditions (ORAS: no sheen; "+" always 16; a plain one less as the
    conditions add up)."""
    if str(block).endswith("_PLUS"):
        return ORAS_GAIN_PLUS
    total = sum(int(v) for v in (getattr(pokemon, "condition", None) or {}).values())
    return next((g for at, g in ORAS_FALLOFF if total >= at), ORAS_GAIN)


def can_eat(pokemon, block, oras=False):
    cond = getattr(pokemon, "condition", None) or {}
    if not (oras or block not in POKEBLOCKS) and getattr(pokemon, "sheen", 0) >= MAX_SHEEN:
        return False
    return any(int(cond.get(c, 0)) < MAX_CONDITION for c in block_conditions(block))


POKEBLOCK_PRICE = 300
POKEBLOCK_GAIN = 20
POKEBLOCK_SHEEN = 12
MAX_CONDITION = 255
MAX_SHEEN = 255

# Feebas only evolves once its Beauty is this high (as in Ruby/Sapphire/Emerald).
FEEBAS_BEAUTY = 170

RIBBON_NAMES = {r: f"{r.title()} Rank" for r in RANKS}


def move_category(move_type):
    return TYPE_CATEGORY.get(str(move_type or "").upper(), "CUTE")


def new_condition():
    return {c: 0 for c in CATEGORIES}


def ribbon_id(category, rank):
    return f"{category}_{rank}"


SPECIAL_RIBBONS = {"GORGEOUS": "Gorgeous Ribbon", "ROYAL": "Royal Ribbon", "GORGEOUS_ROYAL": "Gorgeous Royal Ribbon",   # (bought,
                   "ALERT": "Alert Ribbon", "SHOCK": "Shock Ribbon", "DOWNCAST": "Downcast Ribbon", "CARELESS": "Careless Ribbon",
                   "RELAX": "Relax Ribbon", "SNOOZE": "Snooze Ribbon", "SMILE": "Smile Ribbon", "FOOTPRINT": "Footprint Ribbon",
                   "EFFORT": "Effort Ribbon",
                   "LEGEND": "Legend Ribbon",   # (HGSS: every Pokemon on the team that beats Red on Mt. Silver; Johto 12-14)
                   # (Alola batch 19, Ultra Sun / Ultra Moon's: src/world/alola_ribbons.py)
                   "BEST_FRIENDS": "Best Friends Ribbon", "ALOLA_CHAMPION": "Alola Champion Ribbon",
                   "BATTLE_TREE_GREAT": "Battle Tree Great Ribbon", "BATTLE_TREE_MASTER": "Battle Tree Master Ribbon", "BATTLE_ROYAL_MASTER": "Battle Royal Master Ribbon",   # (a Master Rank Battle Royal won: Alola gap G2)
                   # (Kalos 12-11, X's Battle Maison: a Chatelaine beaten - Normal, then Super: frontier.after_battle)
                   "PALDEA_CHAMPION": "Paldea Champion Ribbon",
                   "MIGHTIEST_MARK": "Mightiest Mark",   # (Paldea G10 12-15: a caught 7-star raid boss, src/world/paldea_seven.py)   # (12-12: Scarlet / Violet - the League's register, the Ace Tournament)
                   "SKILLFUL_BATTLER": "Skillful Battler Ribbon", "EXPERT_BATTLER": "Expert Battler Ribbon",   # (given, Platinum's Julia and Dr. Footstep: Sinnoh 11-25)
                   "TOWER_MASTER": "Tower Master Ribbon"}   # (Galar G4 12-14: Leon beaten at the Battle Tower's MAX rank, src/world/galar_tower.py)
                   # (the ribbons above the Paldea one: given; not won: Platinum's Ribbon Syndicate, Sinnoh 11-24)


def ribbon_label(ribbon):
    if str(ribbon).startswith("MARK_"):   # (Galar's marks, kept with the ribbons: src/world/galar_marks.py, G7 12-14)
        from src.world.galar_marks import mark_label
        return mark_label(ribbon) or str(ribbon)
    if str(ribbon).startswith("PARTNER_"):   # (traded by a friend in Blueberry's Club Room: src/world/paldea_coaches.py, 12-15)
        return "Partner Ribbon"
    if str(ribbon) in SPECIAL_RIBBONS:
        return SPECIAL_RIBBONS[str(ribbon)]
    if str(ribbon).startswith("SC_"):   # (Sinnoh's Super Contest ribbons, G8: src/world/super_contest.py)
        from src.world.super_contest import ribbon_name
        _, category, rank = str(ribbon).split("_", 2)
        return ribbon_name(category, rank)
    if "_" not in str(ribbon):
        return f"{str(ribbon).title()} Ribbon"
    category, rank = ribbon.split("_", 1)
    return f"{category.title()} {rank.title()} Rank Ribbon"


def feed_pokeblock(pokemon, block, oras=False):
    """Feed one Pokeblock. Returns (ate, messages). oras: Hoenn's rules (Omega Ruby / Alpha Sapphire), and always for
    the "+" and Rainbow blocks, which only those games have."""
    name = pokemon.display_name.upper()
    if oras or block not in POKEBLOCKS:
        targets = [c for c in block_conditions(block) if pokemon.condition.get(c, 0) < MAX_CONDITION]
        if not targets:
            return False, [f"{name}'s condition can't go any higher."]
        gain = oras_gain(pokemon, block)
        lines = [f"{name} ate the Pokeblock!"]
        for c in targets:
            pokemon.condition[c] = min(MAX_CONDITION, pokemon.condition.get(c, 0) + gain)
        lines.append(f"{name}'s {targets[0].title()} rose to {pokemon.condition[targets[0]]}!" if len(targets) == 1
                     else f"All of {name}'s conditions rose by {gain}!")
        return True, lines
    stat = POKEBLOCKS[block]
    if pokemon.sheen >= MAX_SHEEN:
        return False, [f"{name} is full of Pokeblocks and won't eat any more."]
    if pokemon.condition[stat] >= MAX_CONDITION:
        return False, [f"{name}'s {stat.title()} can't go any higher."]
    pokemon.condition[stat] = min(MAX_CONDITION, pokemon.condition[stat] + POKEBLOCK_GAIN)
    pokemon.sheen = min(MAX_SHEEN, pokemon.sheen + POKEBLOCK_SHEEN)
    lines = [f"{name} ate the Pokeblock!", f"{name}'s {stat.title()} rose to {pokemon.condition[stat]}!"]
    if pokemon.sheen >= MAX_SHEEN:
        lines.append(f"{name} looks completely satisfied. It won't want any more.")
    return True, lines


def feebas_ready(pokemon):
    """Feebas needs high Beauty to evolve; everything else is unaffected."""
    if pokemon.name.upper() != "FEEBAS":
        return True
    return pokemon.condition.get("BEAUTY", 0) >= FEEBAS_BEAUTY


# Contest scarves (Gen 3, Hoenn): held in a Contest of its colour, the condition counts for a tenth more.
SCARVES = {"RED_SCARF": "COOL", "BLUE_SCARF": "BEAUTY", "PINK_SCARF": "CUTE", "GREEN_SCARF": "SMART", "YELLOW_SCARF": "TOUGH"}


def scarf_condition(pokemon, category):
    """Its condition for this Contest, with a matching held scarf's tenth more."""
    value = int((getattr(pokemon, "condition", None) or {}).get(category, 0))
    if SCARVES.get(getattr(pokemon, "held_item", None)) == category:
        value = value + max(1, value // 10) if value else 0
    return value
