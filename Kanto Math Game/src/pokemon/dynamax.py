# [REF-0098: Dynamax and Gigantamax in battle]
"""Dynamax and Gigantamax, Sword / Shield's rules (Jordan 12-07: "make players able to Dynamax and Gigantamax in battle").

- The DYNAMAX button: the trainer has the Dynamax Band, it's Galar, and the battle is at a Power Spot (a Gym Leader, the
  Champion Cup, the Battle Tower, a Max Raid or the Max Lair). Once a battle, for three turns (the battle's
  battle_gimmicks.py).
- A Dynamax Pokemon has double HP (the same share of it), can't flinch, be forced out or weighed, and its moves become
  Max Moves: damaging moves the Max Move of their type (power from the move's own: MAX_POWER), status moves Max Guard.
- A Pokemon with the Gigantamax Factor (Max Soup) of a species that can Gigantamax takes its G-Max form instead (its
  sprite in sprites/pokemon/gmax) and its moves of one type become its own G-Max Move (GMAX).
- Galar's Gym Leaders and Leon Dynamax their last Pokemon (Gigantamax, when it can), as in the games; Piers doesn't
  (Spikemuth has no Power Spot)."""

BAND = "DYNAMAX_BAND"
TURNS = 3
HP_MULT = 2   # (a Dynamax Level 10 Pokemon's; G12 12-15: 1.5 + 0.05 x its Dynamax Level - Pokemon.get_max_hp)
MAX_LEVEL = 10
FOE_LEVEL = 10   # (trainers' and raids' Pokemon: twice their HP, as before)
CANDY = "DYNAMAX_CANDY"
NO_DYNAMAX = {888, 889, 890}   # (Zacian, Zamazenta, Eternatus)

# A damaging move's type -> its Max Move and what the Max Move does after it hits: ("foe"/"own", stat changes),
# ("weather", kind) or ("terrain", kind). (Bulbapedia's Max Move page.)
MAX_MOVES = {
    "NORMAL": ("MAX-STRIKE", ("foe", [["SPEED", -1]])),
    "FIGHTING": ("MAX-KNUCKLE", ("own", [["ATTACK", 1]])),
    "FLYING": ("MAX-AIRSTREAM", ("own", [["SPEED", 1]])),
    "POISON": ("MAX-OOZE", ("own", [["SPATK", 1]])),
    "GROUND": ("MAX-QUAKE", ("own", [["SPDEF", 1]])),
    "ROCK": ("MAX-ROCKFALL", ("weather", "SAND")),
    "BUG": ("MAX-FLUTTERBY", ("foe", [["SPATK", -1]])),
    "GHOST": ("MAX-PHANTASM", ("foe", [["DEFENSE", -1]])),
    "STEEL": ("MAX-STEELSPIKE", ("own", [["DEFENSE", 1]])),
    "FIRE": ("MAX-FLARE", ("weather", "SUN")),
    "WATER": ("MAX-GEYSER", ("weather", "RAIN")),
    "GRASS": ("MAX-OVERGROWTH", ("terrain", "grassy")),
    "ELECTRIC": ("MAX-LIGHTNING", ("terrain", "electric")),
    "PSYCHIC": ("MAX-MINDSTORM", ("terrain", "psychic")),
    "ICE": ("MAX-HAILSTORM", ("weather", "SNOW")),
    "DRAGON": ("MAX-WYRMWIND", ("foe", [["ATTACK", -1]])),
    "DARK": ("MAX-DARKNESS", ("foe", [["SPDEF", -1]])),
    "FAIRY": ("MAX-STARFALL", ("terrain", "misty")),
}
GUARD = "MAX-GUARD"

# species -> (type, G-Max Move, effect, fixed power or None, back sprite file in gmax/back or None).
# Effects: chip (4 turns of a sixth of HP to foes not of its type), befuddle (poison, paralysis or sleep), paralysis,
# poison, poison_para, confuse, focus (crits up), trap, speed2 (foe Speed -2), veil (Aurora Veil), infatuate,
# replenish, torment, wind (clears hazards, screens and terrain), gravity, rocks, steel (sharp steel), evasion,
# sweetness (heals its team's conditions), bind, yawn, finale (heals a sixth), depletion (PP -2), None.
GMAX = {
    3: ("GRASS", "G-MAX-VINE-LASH", "chip", None, "10195"),
    6: ("FIRE", "G-MAX-WILDFIRE", "chip", None, "10196"),
    9: ("WATER", "G-MAX-CANNONADE", "chip", None, "10197"),
    12: ("BUG", "G-MAX-BEFUDDLE", "befuddle", None, "10198"),
    25: ("ELECTRIC", "G-MAX-VOLT-CRASH", "paralysis", None, "10199"),
    52: ("NORMAL", "G-MAX-GOLD-RUSH", "confuse", None, "10200"),
    68: ("FIGHTING", "G-MAX-CHI-STRIKE", "focus", None, "10201"),
    94: ("GHOST", "G-MAX-TERROR", "trap", None, "10202"),
    99: ("WATER", "G-MAX-FOAM-BURST", "speed2", None, "10203"),
    131: ("ICE", "G-MAX-RESONANCE", "veil", None, "10204"),
    133: ("NORMAL", "G-MAX-CUDDLE", "infatuate", None, "10205"),
    143: ("NORMAL", "G-MAX-REPLENISH", "replenish", None, "10206"),
    569: ("POISON", "G-MAX-MALODOR", "poison", None, "10207"),
    809: ("STEEL", "G-MAX-MELTDOWN", "torment", None, "10208"),
    812: ("GRASS", "G-MAX-DRUM-SOLO", None, 160, "10209"),
    815: ("FIRE", "G-MAX-FIREBALL", None, 160, "10210"),
    818: ("WATER", "G-MAX-HYDROSNIPE", None, 160, "10211"),
    823: ("FLYING", "G-MAX-WIND-RAGE", "wind", None, "10212"),
    826: ("PSYCHIC", "G-MAX-GRAVITAS", "gravity", None, "10213"),
    834: ("WATER", "G-MAX-STONESURGE", "rocks", None, "10214"),
    839: ("ROCK", "G-MAX-VOLCALITH", "chip", None, "10215"),
    841: ("GRASS", "G-MAX-TARTNESS", "evasion", None, None),
    842: ("GRASS", "G-MAX-SWEETNESS", "sweetness", None, None),
    844: ("GROUND", "G-MAX-SANDBLAST", "bind", None, "10218"),
    849: ("ELECTRIC", "G-MAX-STUN-SHOCK", "poison_para", None, None),
    851: ("FIRE", "G-MAX-CENTIFERNO", "bind", None, "10220"),
    858: ("FAIRY", "G-MAX-SMITE", "confuse", None, "10221"),
    861: ("DARK", "G-MAX-SNOOZE", "yawn", None, "10222"),
    869: ("FAIRY", "G-MAX-FINALE", "finale", None, "10223"),
    879: ("STEEL", "G-MAX-STEELSURGE", "steel", None, "10224"),
    884: ("DRAGON", "G-MAX-DEPLETION", "depletion", None, "10225"),
}
URSHIFU = 892   # (its style's move: Single Strike's One Blow (Dark), Rapid Strike's Rapid Flow (Water))
URSHIFU_GMAX = {"rapid_strike": ("WATER", "G-MAX-RAPID-FLOW", None, None, None),
                "single_strike": ("DARK", "G-MAX-ONE-BLOW", None, None, None)}
# Front sprites filed under another name in sprites/pokemon/gmax (Centiskorch's is 850_gmax.png).
FRONT_FILE = {851: "850_gmax.png", 892: "892_gmax_single_strike.png"}


def max_power(power, move_type):
    """A Max Move's power from its move's (Bulbapedia's table); Fighting and Poison ones are lower."""
    p = int(power or 0)
    steps = ((40, 90, 70), (50, 100, 75), (60, 110, 80), (70, 120, 85), (100, 130, 90), (140, 140, 95))
    low = move_type in ("FIGHTING", "POISON")
    for top, normal, weak in steps:
        if p <= top:
            return weak if low else normal
    return 100 if low else 150


def species(mon):
    try:
        return int(getattr(mon, "meta_id", None) or mon.id)
    except (TypeError, ValueError):
        return 0


def urshifu_style(mon):
    form = str(getattr(mon, "form", "") or "").lower()
    return "rapid_strike" if "rapid" in form else "single_strike"


def gmax_entry(mon):
    """Its G-Max Move's (type, name, effect, power, back file) if it Gigantamaxes, else None."""
    if not getattr(mon, "gmax_factor", False):
        return None
    sp = species(mon)
    if sp == URSHIFU:
        return URSHIFU_GMAX[urshifu_style(mon)]
    return GMAX.get(sp)


def can_gigantamax(mon):
    return gmax_entry(mon) is not None


def front_file(mon):
    sp = species(mon)
    if sp == URSHIFU:
        return f"892_gmax_{urshifu_style(mon)}.png"
    return FRONT_FILE.get(sp, f"{sp}_gmax.png")


def nice(name):
    """MAX-FLARE -> Max Flare; G-MAX-VINE-LASH -> G-Max Vine Lash."""
    if name.startswith("G-MAX-"):
        return "G-Max " + name[6:].replace("-", " ").title()
    return name.replace("-", " ").title()


def base_hp(mon):
    """Its HP when not Dynamaxed (Super Fang, chip damage and the like use this)."""
    keep = mon.__dict__.pop("_dynamax", None)
    try:
        return mon.get_max_hp()
    finally:
        if keep is not None:
            mon.__dict__["_dynamax"] = keep


def can_raise(mon):
    """A Dynamax Candy would work: not an Egg, not Zacian / Zamazenta / Eternatus, below Level 10."""
    return (mon is not None and not getattr(mon, "is_egg", False) and species(mon) not in NO_DYNAMAX
            and int(getattr(mon, "dynamax_level", 0) or 0) < MAX_LEVEL)


def raise_level(mon):
    mon.dynamax_level = min(MAX_LEVEL, int(getattr(mon, "dynamax_level", 0) or 0) + 1)
    return mon.dynamax_level


def raid_candy(star):
    """Dynamax Candy for a won Max Raid (Bulbapedia: every raid can give it; how many by stars - ours)."""
    return {1: 1, 2: 1, 3: 2, 4: 2, 5: 3}.get(int(star or 1), 1)
