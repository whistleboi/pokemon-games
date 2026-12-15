"""Galar's marks and titles (Sword/Shield; canon gap G7, 12-14 - Bulbapedia's "Mark", "Title" and "Mark Charm").

A wild Pokemon met in Galar may carry a mark, kept with its ribbons (marks and ribbons share one list in the games too:
Pokemon.ribbons gets "MARK_<NAME>"). The check runs in the games' own order, each a fresh roll, the first that lands wins:
    Rare 1/1000 -> a personality mark 1/100 (the 28, even odds) -> Uncommon 1/50 -> the weather's 1/50 (not when clear)
    -> the time of day's 1/50 -> the Fishing Mark 1/25 (hooked on a rod only).
The Mark Charm (Armor Station's Doctor, for the Isle of Armor Pokedex) runs the whole check up to twice more when the
first comes up empty. Never on a set encounter (a legend's battle, a gift, an Egg, a raid): only WildBattleState's
ordinary wild Pokemon (is_boss_battle False).

The weather marks follow today's weather (seasons.area_weather: RAIN / SUN / SAND / SNOW). Shield has nine kinds where
we keep four, so the rest come from the day itself, the same all day in a place: some rainy days are thunderstorms
(the Stormy Mark), some snowy ones snowstorms (Blizzard), some clear ones overcast (Cloudy), and a place drawn in fog
(its "map_fx" FOG, or a heavy-fog day) gives the Misty Mark.

A title: one mark or ribbon a Pokemon wears by name in battle ("Go! NICKIT the Peckish!", "Wild NICKIT the Peckish
appeared!"). Pokemon.title keeps the key (a ribbon key or "MARK_..."), None for none; a wild Pokemon caught with a mark
wears it already. The Summary's INFO card shows it, and a click there changes it (next_title).
"""
import datetime
import hashlib
import random

# (index, name, title) - Bulbapedia's list, in the games' index order. The Destiny Mark (65) is Scarlet/Violet's only.
MARKS = {
    "LUNCHTIME": (53, "Lunchtime Mark", "the Peckish"),
    "SLEEPY_TIME": (54, "Sleepy-Time Mark", "the Sleepy"),
    "DUSK": (55, "Dusk Mark", "the Dozy"),
    "DAWN": (56, "Dawn Mark", "the Early Riser"),
    "CLOUDY": (57, "Cloudy Mark", "the Cloud Watcher"),
    "RAINY": (58, "Rainy Mark", "the Sodden"),
    "STORMY": (59, "Stormy Mark", "the Thunderstruck"),
    "SNOWY": (60, "Snowy Mark", "the Snow Frolicker"),
    "BLIZZARD": (61, "Blizzard Mark", "the Shivering"),
    "DRY": (62, "Dry Mark", "the Parched"),
    "SANDSTORM": (63, "Sandstorm Mark", "the Sandswept"),
    "MISTY": (64, "Misty Mark", "the Mist Drifter"),
    "FISHING": (66, "Fishing Mark", "the Catch of the Day"),
    "CURRY": (67, "Curry Mark", "the Curry Connoisseur"),   # (Pokemon Camp's curry visitors: G15)
    "UNCOMMON": (68, "Uncommon Mark", "the Sociable"),
    "RARE": (69, "Rare Mark", "the Recluse"),
    "ROWDY": (70, "Rowdy Mark", "the Rowdy"),
    "ABSENT_MINDED": (71, "Absent-Minded Mark", "the Spacey"),
    "JITTERY": (72, "Jittery Mark", "the Anxious"),
    "EXCITED": (73, "Excited Mark", "the Giddy"),
    "CHARISMATIC": (74, "Charismatic Mark", "the Radiant"),
    "CALMNESS": (75, "Calmness Mark", "the Serene"),
    "INTENSE": (76, "Intense Mark", "the Feisty"),
    "ZONED_OUT": (77, "Zoned-Out Mark", "the Daydreamer"),
    "JOYFUL": (78, "Joyful Mark", "the Joyful"),
    "ANGRY": (79, "Angry Mark", "the Furious"),
    "SMILEY": (80, "Smiley Mark", "the Beaming"),
    "TEARY": (81, "Teary Mark", "the Teary-Eyed"),
    "UPBEAT": (82, "Upbeat Mark", "the Chipper"),
    "PEEVED": (83, "Peeved Mark", "the Grumpy"),
    "INTELLECTUAL": (84, "Intellectual Mark", "the Scholar"),
    "FEROCIOUS": (85, "Ferocious Mark", "the Rampaging"),
    "CRAFTY": (86, "Crafty Mark", "the Opportunist"),
    "SCOWLING": (87, "Scowling Mark", "the Stern"),
    "KINDLY": (88, "Kindly Mark", "the Kindhearted"),
    "FLUSTERED": (89, "Flustered Mark", "the Easily Flustered"),
    "PUMPED_UP": (90, "Pumped-Up Mark", "the Driven"),
    "ZERO_ENERGY": (91, "Zero Energy Mark", "the Apathetic"),
    "PRIDEFUL": (92, "Prideful Mark", "the Arrogant"),
    "UNSURE": (93, "Unsure Mark", "the Reluctant"),
    "HUMBLE": (94, "Humble Mark", "the Humble"),
    "THORNY": (95, "Thorny Mark", "the Pompous"),
    "VIGOR": (96, "Vigor Mark", "the Lively"),
    "SLUMP": (97, "Slump Mark", "the Worn-Out"),
}
PERSONALITY = [k for k, v in MARKS.items() if 70 <= v[0] <= 97]   # (28)
WEATHER_MARK = {"RAIN": "RAINY", "SUN": "DRY", "SAND": "SANDSTORM", "SNOW": "SNOWY"}

# The titles a Ribbon gives (Bulbapedia's "Title"), by the Ribbon's name as ribbon_label shows it. Ribbons not listed
# (the ranked contest ones, most region-only ones) give no title, as in the games.
RIBBON_TITLES = {
    "Champion Ribbon": "the Champion", "Sinnoh Champion Ribbon": "the Sinnoh Champion",
    "Kalos Champion Ribbon": "the Kalos Champion", "Hoenn Champion Ribbon": "the Hoenn Champion",
    "Alola Champion Ribbon": "the Alola Champion", "Galar Champion Ribbon": "the Galar Champion",
    "Paldea Champion Ribbon": "the Paldea Champion",
    "Mightiest Mark": "the Unrivaled",   # (Scarlet/Violet's 7-star raids, kept as a ribbon key: src/world/paldea_seven.py, Paldea G10 12-15)
    "Coolness Master Ribbon": "the Former Star", "Beauty Master Ribbon": "the Vintage Beauty",
    "Cuteness Master Ribbon": "the Former Idol", "Cleverness Master Ribbon": "the Historic Genius",
    "Toughness Master Ribbon": "the Formerly Buff", "Contest Star Ribbon": "the Shining Star",
    "Twinkling Star Ribbon": "the Twinkling Star", "Contest Memory Ribbon": "the Treasured Memory",
    "Skillful Battler Ribbon": "the Veteran", "Expert Battler Ribbon": "the Master",
    "Battle Royal Master Ribbon": "the Royal Master", "Battle Tree Great Ribbon": "the Tree Victor",
    "Battle Tree Master Ribbon": "the Tree Master", "Tower Master Ribbon": "the Tower Master",
    "Battle Memory Ribbon": "the Exciting Memory", "Effort Ribbon": "the Once Well-Trained",
    "Artist Ribbon": "the Model for Paintings", "Alert Ribbon": "the Once Vigilant", "Shock Ribbon": "the Once Cowardly",
    "Downcast Ribbon": "the Once Shaken", "Careless Ribbon": "the Once Imperfect", "Relax Ribbon": "the Once Well-Rested",
    "Snooze Ribbon": "the Once Sleepy", "Smile Ribbon": "the Once Cheery", "Gorgeous Ribbon": "the Gorgeous",
    "Royal Ribbon": "the Royal", "Gorgeous Royal Ribbon": "the Gorgeous Royal", "Footprint Ribbon": "the Strutter",
    "Legend Ribbon": "the Living Legend", "Best Friends Ribbon": "the Great Friend", "Training Ribbon": "the Tried and True",
    "Master Rank Ribbon": "the Rank Master", "Hisui Ribbon": "of the Distant Past", "Country Ribbon": "the Victor",
    "National Ribbon": "the Triumphant", "Earth Ribbon": "the 100x Victorious", "World Ribbon": "the World Conqueror",
    "Classic Ribbon": "the Pokemon Fan", "Premier Ribbon": "the Pokemon Fan", "Event Ribbon": "the Festive",
    "Birthday Ribbon": "the Best Buddy", "Special Ribbon": "the Premium", "Souvenir Ribbon": "the Cherished",
    "Wishing Ribbon": "the Wish Granter", "Battle Champion Ribbon": "the Battle Champion",
    "World Champion Ribbon": "the World Champion",
}

# The Isle of Armor Pokedex (Bulbapedia's list, 211 in its order; Zarude, the last, isn't needed to complete it).
ISLE_DEX = [
    79, 80, 199, 427, 428, 440, 113, 242, 819, 820, 174, 39, 40, 824, 825, 826, 753, 754, 840, 841, 842, 661, 662, 663,
    403, 404, 405, 707, 624, 625, 63, 64, 65, 280, 281, 282, 475, 98, 99, 72, 73, 129, 130, 223, 224, 458, 226, 278, 279,
    451, 452, 206, 626, 108, 463, 833, 834, 194, 195, 704, 705, 706, 621, 616, 617, 588, 589, 1, 2, 3, 7, 8, 9, 543, 544,
    545, 590, 591, 764, 114, 465, 453, 454, 172, 25, 26, 570, 571, 765, 766, 341, 342, 845, 118, 119, 846, 847, 120, 121,
    891, 892, 587, 702, 877, 81, 82, 462, 686, 687, 746, 318, 319, 506, 507, 508, 128, 241, 123, 212, 127, 214, 557, 558,
    767, 768, 871, 747, 748, 852, 853, 90, 91, 769, 770, 425, 426, 339, 340, 298, 183, 184, 60, 61, 62, 186, 54, 55, 293,
    294, 295, 527, 528, 227, 524, 525, 526, 744, 745, 757, 758, 559, 560, 619, 620, 782, 783, 784, 27, 28, 104, 105, 115,
    324, 843, 844, 551, 552, 553, 627, 628, 629, 630, 111, 112, 464, 636, 637, 170, 171, 320, 321, 592, 593, 690, 691,
    692, 693, 116, 117, 230, 548, 549, 415, 416, 102, 103, 132, 137, 233, 474, 893,
]
ISLE_NEEDED = set(ISLE_DEX) - {893}


def mark_key(name):
    return "MARK_" + name


def mark_label(key):
    """A "MARK_..." ribbon key's name ("Lunchtime Mark"), or None for anything else."""
    k = str(key)
    return MARKS[k[5:]][1] if k.startswith("MARK_") and k[5:] in MARKS else None


def title_of_key(key):
    """The title a mark or ribbon key gives, or None."""
    k = str(key)
    if k.startswith("MARK_"):
        return MARKS[k[5:]][2] if k[5:] in MARKS else None
    if k.startswith("PARTNER_"):   # (the Partner Ribbon's: "Rika's WOOPER" - Paldea 12-15; worn before the name, see named)
        return k[8:].title() + "'s"
    from src.pokemon.contest import ribbon_label
    return RIBBON_TITLES.get(ribbon_label(k))


def titles_of(mon):
    """The keys of this Pokemon's marks and ribbons that give a title, in the order it won them."""
    return [k for k in (getattr(mon, "ribbons", None) or []) if title_of_key(k)]


def title(mon):
    """The title it wears now ("the Peckish"), or ""."""
    k = getattr(mon, "title", None)
    if not k or k not in (getattr(mon, "ribbons", None) or []):
        return ""
    return title_of_key(k) or ""


def named(mon, upper=True):
    """Its name as battle shows it: "NICKIT the Peckish", or just "NICKIT"."""
    name = mon.display_name.upper() if upper else mon.display_name
    t = title(mon)
    if t.endswith("'s"):
        return f"{t} {name}"
    return f"{name} {t}" if t else name


def next_title(mon):
    """The Summary's click: the next title it can wear, then none, then round again. Returns the new title text."""
    keys = titles_of(mon)
    cur = getattr(mon, "title", None)
    order = keys + [None]
    i = order.index(cur) if cur in order else len(order) - 1
    mon.title = order[(i + 1) % len(order)]
    return title(mon)


# ------------------------------------------------------------------ the weather and time a mark comes from
def _day_roll(game, area_key, salt):
    """0-99, the same all day in a place (Shield's nine weathers from our four)."""
    d = datetime.date.today().isoformat()
    return int(hashlib.md5(f"{salt}:{area_key}:{d}".encode()).hexdigest()[:6], 16) % 100


def weather_mark(game, area_key):
    """Today's weather here as a mark name, or None when clear."""
    from src.world import seasons, weather_fx
    w = seasons.area_weather(game, area_key)
    if w == "RAIN":
        return "STORMY" if _day_roll(game, area_key, "storm") < 30 else "RAINY"
    if w == "SNOW":
        return "BLIZZARD" if _day_roll(game, area_key, "blizzard") < 30 else "SNOWY"
    if w in WEATHER_MARK:
        return WEATHER_MARK[w]
    try:
        fx = weather_fx.map_fx(game, area_key)
    except Exception:
        fx = None
    if fx == "FOG":
        return "MISTY"
    roll = _day_roll(game, area_key, "sky")
    return "CLOUDY" if roll < 25 else ("MISTY" if roll < 30 else None)


def time_mark(hour=None):
    """Sword/Shield's times: morning 6-11 Dawn, afternoon 12-18 Lunchtime, evening 19 Dusk, night 20-5 Sleepy-Time."""
    h = datetime.datetime.now().hour if hour is None else int(hour)
    if 6 <= h <= 11:
        return "DAWN"
    if 12 <= h <= 18:
        return "LUNCHTIME"
    if h == 19:
        return "DUSK"
    return "SLEEPY_TIME"


def _one_roll(rng, weather, fishing, hour):
    if rng.random() < 1 / 1000:
        return "RARE"
    if rng.random() < 1 / 100:
        return rng.choice(PERSONALITY)
    if rng.random() < 1 / 50:
        return "UNCOMMON"
    if weather and rng.random() < 1 / 50:
        return weather
    if rng.random() < 1 / 50:
        return time_mark(hour)
    if fishing and rng.random() < 1 / 25:
        return "FISHING"
    return None


def pick(weather=None, fishing=False, charm=False, hour=None, rng=None, extra=0):
    """The mark a wild Pokemon gets, or None (the Mark Charm: up to three goes; extra: a Title Power's more)."""
    rng = rng or random
    for _ in range((3 if charm else 1) + int(extra or 0)):
        got = _one_roll(rng, weather, fishing, hour)
        if got:
            return got
    return None


def roll(game, mon, area_key=None, fishing=False, rng=None):
    """A wild Pokemon met in Galar: maybe a mark, worn as its title. Returns the mark name or None."""
    story = game.story_manager
    from src.world import meals as _meals   # (a sandwich's Title Power for its type: marks in Paldea too, more rolls - G9 12-15)
    extra = _meals.extra_mark_rolls(game, mon)
    if (story.get_current_region() != "GALAR" and not extra) or getattr(mon, "is_egg", False):
        return None
    if any(str(r).startswith("MARK_") for r in (getattr(mon, "ribbons", None) or [])):
        return None
    area_key = area_key or story.current_area_key
    got = pick(weather_mark(game, area_key), fishing, story.inventory.get("MARK_CHARM", 0) > 0, rng=rng,
               **({"extra": extra} if extra else {}))
    if got:
        if getattr(mon, "ribbons", None) is None:
            mon.ribbons = []
        mon.ribbons.append(mark_key(got))
        mon.title = mark_key(got)
    return got


# ------------------------------------------------------------------ "world:galar_marks:<arg>" conditions
def isle_dex_done(story):
    """Every Isle of Armor Pokedex Pokemon caught (Zarude aside): the Mark Charm's Doctor."""
    from src.world import feats
    return ISLE_NEEDED <= feats._owned_ids(story)


def isle_dex_count(story):
    from src.world import feats
    return len(ISLE_NEEDED & feats._owned_ids(story))


def condition(story, arg):
    if arg == "isle_dex":
        return isle_dex_done(story)
    return False
