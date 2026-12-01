"""Route 7's Berry fields and the Juice Shoppe's blender (Pokemon X; Kalos Batch 15, Jordan 12-01: "Planting + blending").

The fields: 36 plots of soft soil (six rows of six). Plant a Berry from the Bag; it grows by the real clock (each Berry's
own time, a day to five), and is ready to pick. Water it when the soil is dry (a day after watering - four hours with
Boost or Amaze Mulch), pull the weeds and shoo off the bugs that turn up (a battle: the Bug-type that goes with the Berry's
colour) - each bit of care adds to the harvest, from the Berry's least yield towards its most (Rich Mulch: two more). Two
different Berries side by side sometimes give a third kind at harvest, X's mutations (Surprise and Amaze Mulch: more
often). The composter makes three Mulch from three Berries, by their colours. A ripe plant left a month withers, and the
same Berry sprouts again.

The blender (the Juice Shoppe's woman, once a day): two Berries from the Bag -> a juice drunk at once - the same colour an
EV juice (Purple HP, Red Attack, Yellow Defense, Blue Sp. Atk, Green Sp. Def, Pink Speed; friendship +4), two colours a
Colorful Shake (friendship), Lansat + Starf a Rare Soda (+3 levels), Enigma + Roseli an Ultra Rare Soda (+5), Kee + Maranga
Perilous Soup (effort points to 0).

Serebii's X / Y Berry fields page (growth, yields, colours) and Bulbapedia's Berry fields (Kalos) and Juice Shoppe pages
(12-01). X's exact care values aren't given: here every bit of care is a tenth of the way from least to most; a weed and
a bug turn up each two hours by chance (10%), a mutation one harvest in five (Surprise / Amaze: two in five)."""
import datetime
import random
import time

FLAG = "xy_berry_plots"
PLOTS = 36
DAY = 24 * 3600

# Berry: (hours to grow, least yield, most yield, colour, juice group)
BERRIES = {
    "CHERI": (24, 4, 15, "RED", 1), "CHESTO": (24, 4, 15, "PURPLE", 1), "PECHA": (24, 4, 15, "PINK", 1),
    "RAWST": (24, 4, 15, "GREEN", 1), "ASPEAR": (24, 4, 15, "YELLOW", 1), "LEPPA": (24, 2, 15, "RED", 1),
    "ORAN": (24, 4, 15, "BLUE", 1), "PERSIM": (24, 4, 15, "PINK", 2), "LUM": (48, 3, 20, "GREEN", 2),
    "SITRUS": (48, 3, 20, "YELLOW", 2), "FIGY": (24, 3, 15, "RED", 3), "WIKI": (24, 3, 15, "PURPLE", 3),
    "MAGO": (24, 3, 15, "PINK", 3), "AGUAV": (24, 3, 15, "GREEN", 3), "IAPAPA": (24, 3, 15, "YELLOW", 3),
    "RAZZ": (24, 3, 15, "RED", 1), "BLUK": (24, 3, 15, "PURPLE", 1), "NANAB": (24, 3, 15, "PINK", 1),
    "WEPEAR": (24, 3, 15, "GREEN", 1), "PINAP": (24, 3, 15, "YELLOW", 1),
    "POMEG": (48, 1, 20, "RED", 3), "KELPSY": (48, 1, 20, "BLUE", 3), "QUALOT": (48, 1, 20, "YELLOW", 3),
    "HONDEW": (48, 1, 20, "GREEN", 3), "GREPA": (48, 1, 20, "YELLOW", 3), "TAMATO": (48, 1, 20, "RED", 3),
    "CORNN": (48, 3, 20, "PURPLE", 1), "MAGOST": (48, 3, 20, "PINK", 1), "RABUTA": (48, 3, 20, "GREEN", 1),
    "NOMEL": (48, 3, 20, "YELLOW", 1), "SPELON": (48, 3, 20, "RED", 1), "PAMTRE": (48, 3, 20, "PURPLE", 1),
    "WATMEL": (48, 3, 20, "PINK", 1), "DURIN": (48, 3, 20, "GREEN", 1), "BELUE": (48, 3, 20, "PURPLE", 1),
    "OCCA": (48, 3, 20, "RED", 2), "PASSHO": (48, 3, 20, "BLUE", 2), "WACAN": (48, 3, 20, "YELLOW", 2),
    "RINDO": (48, 3, 20, "GREEN", 2), "YACHE": (48, 3, 20, "BLUE", 2), "CHOPLE": (48, 3, 20, "RED", 2),
    "KEBIA": (48, 3, 20, "GREEN", 2), "SHUCA": (48, 3, 20, "YELLOW", 2), "COBA": (48, 3, 20, "BLUE", 2),
    "PAYAPA": (48, 3, 20, "PURPLE", 2), "TANGA": (48, 3, 20, "GREEN", 2), "CHARTI": (48, 3, 20, "YELLOW", 2),
    "KASIB": (48, 3, 20, "PURPLE", 2), "HABAN": (48, 3, 20, "RED", 2), "COLBUR": (48, 3, 20, "PURPLE", 2),
    "BABIRI": (48, 3, 20, "GREEN", 2), "CHILAN": (48, 3, 20, "YELLOW", 2), "ROSELI": (48, 3, 20, "PINK", 3),
    "LIECHI": (96, 1, 10, "RED", 3), "GANLON": (96, 1, 10, "PURPLE", 3), "SALAC": (96, 1, 10, "GREEN", 3),
    "PETAYA": (96, 1, 10, "PINK", 3), "APICOT": (96, 1, 10, "BLUE", 3), "LANSAT": (120, 1, 5, "RED", 3),
    "STARF": (120, 1, 5, "GREEN", 3), "ENIGMA": (72, 1, 5, "PURPLE", 3), "KEE": (96, 1, 10, "YELLOW", 3),
    "MARANGA": (96, 1, 10, "BLUE", 3), "MICLE": (96, 1, 10, "GREEN", 3), "CUSTAP": (96, 1, 10, "RED", 3),
    "JABOCA": (96, 1, 10, "YELLOW", 3), "ROWAP": (96, 1, 10, "BLUE", 3),
}
# The Berries X lets you plant (Serebii's list); the rest above are only for the blender's colours.
PLANTABLE = {"CHERI", "CHESTO", "PECHA", "RAWST", "ASPEAR", "LEPPA", "ORAN", "PERSIM", "LUM", "SITRUS", "FIGY", "WIKI",
             "MAGO", "AGUAV", "IAPAPA", "POMEG", "KELPSY", "QUALOT", "HONDEW", "GREPA", "TAMATO", "OCCA", "PASSHO",
             "WACAN", "RINDO", "YACHE", "CHOPLE", "KEBIA", "SHUCA", "COBA", "PAYAPA", "TANGA", "CHARTI", "KASIB", "HABAN",
             "COLBUR", "BABIRI", "CHILAN", "LIECHI", "GANLON", "SALAC", "PETAYA", "APICOT", "LANSAT", "STARF", "ENIGMA",
             "ROSELI", "KEE", "MARANGA"}
# X's mutations: (two Berries side by side) -> a third
MUTATIONS = {frozenset(("IAPAPA", "MAGO")): "POMEG", frozenset(("CHESTO", "PERSIM")): "KELPSY",
             frozenset(("ORAN", "PECHA")): "QUALOT", frozenset(("ASPEAR", "LEPPA")): "HONDEW",
             frozenset(("AGUAV", "FIGY")): "GREPA", frozenset(("LUM", "SITRUS")): "TAMATO",
             frozenset(("HONDEW", "YACHE")): "LIECHI", frozenset(("QUALOT", "TANGA")): "GANLON",
             frozenset(("GREPA", "ROSELI")): "SALAC", frozenset(("POMEG", "KASIB")): "PETAYA",
             frozenset(("KELPSY", "WACAN")): "APICOT", frozenset(("GANLON", "LIECHI")): "KEE",
             frozenset(("SALAC", "PETAYA")): "MARANGA"}
MULCH = ["RICH_MULCH", "BOOST_MULCH", "SURPRISE_MULCH", "AMAZE_MULCH"]
PESTS = {"RED": 165, "BLUE": 313, "PURPLE": 314, "GREEN": 412, "YELLOW": 415, "PINK": 665}   # (Ledyba, Volbeat, Illumise,
#  Plant Cloak Burmy, Combee, Spewpa - Lv. 14-15)
CARE_STEP = 0.1
EV_JUICE = {"PURPLE": "HP", "RED": "ATTACK", "YELLOW": "DEFENSE", "BLUE": "SPATK", "GREEN": "SPDEF", "PINK": "SPEED"}
SAME_ONE = {1: 4, 2: 8, 3: 12}   # (two of the same Berry: its group's EVs)
SAME_TWO = {(1, 1): 8, (1, 2): 12, (1, 3): 16, (2, 2): 16, (2, 3): 32, (3, 3): 32}   # (two different, one colour)
SHAKE = {(1, 1): 12, (1, 2): 16, (1, 3): 24, (2, 2): 24, (2, 3): 32, (3, 3): 32}   # (two colours: friendship)


def berry_key(item):
    return str(item).upper().replace("_BERRY", "")


def item_of(key):
    return key + "_BERRY"


def bag_berries(story, plantable=False):
    return sorted(k for k, n in (story.inventory or {}).items() if n > 0 and str(k).endswith("_BERRY")
                  and berry_key(k) in (PLANTABLE if plantable else BERRIES))


def plots(story):
    return story.story_flags.setdefault(FLAG, {})


def _now(now=None):
    return float(now if now is not None else time.time())


def stage(story, i, now=None):
    """'empty', 'sprout' (under a quarter grown), 'growing', 'ripe'; a ripe plant a month old withers and sprouts again."""
    p = plots(story).get(str(i))
    if not p:
        return "empty"
    now = _now(now)
    grow = BERRIES[p["berry"]][0] * 3600
    age = now - p["planted"]
    if age >= grow + 30 * DAY:   # (withered: the same Berry sprouts again)
        p.update(planted=now, care=0, last_water=0, weeds=False, pest=False, tick=now)
        return "sprout"
    if age >= grow:
        return "ripe"
    return "sprout" if age < grow / 4 else "growing"


def dry(story, i, now=None):
    p = plots(story).get(str(i)) or {}
    span = 4 * 3600 if p.get("mulch") in ("BOOST_MULCH", "AMAZE_MULCH") else DAY
    return _now(now) - float(p.get("last_water", 0) or 0) >= span


def _tick(story, i, now=None, rng=None):
    """Weeds and bugs, each two hours by chance, while it grows."""
    p = plots(story).get(str(i))
    if not p:
        return
    rng = rng or random
    now = _now(now)
    st = stage(story, i, now)
    steps = int((now - float(p.get("tick", p["planted"]))) // 7200)
    if steps <= 0 or st == "ripe":
        return
    p["tick"] = float(p.get("tick", p["planted"])) + steps * 7200
    for _k in range(min(steps, 12)):
        if not p.get("weeds") and rng.random() < 0.1:
            p["weeds"] = True
        if st != "sprout" and not p.get("pest") and rng.random() < 0.1:
            p["pest"] = True


def plant(story, i, berry, mulch=None, now=None):
    key = berry_key(berry)
    if key not in PLANTABLE or story.inventory.get(item_of(key), 0) <= 0 or plots(story).get(str(i)):
        return False
    story.inventory[item_of(key)] -= 1
    if mulch and story.inventory.get(mulch, 0) > 0:
        story.inventory[mulch] -= 1
    else:
        mulch = None
    now = _now(now)
    plots(story)[str(i)] = {"berry": key, "planted": now, "care": 0, "last_water": 0, "weeds": False, "pest": False,
                            "tick": now, "mulch": mulch}
    return True


def care(story, i, what, now=None):
    """'water' (when dry), 'weeds', 'pest': one more bit of care (a bug counts double)."""
    p = plots(story).get(str(i))
    if not p:
        return False
    if what == "water":
        if not dry(story, i, now):
            return False
        p["last_water"] = _now(now)
        p["care"] = p.get("care", 0) + 1
    elif what in ("weeds", "pest") and p.get(what):
        p[what] = False
        p["care"] = p.get("care", 0) + (2 if what == "pest" else 1)
    else:
        return False
    return True


def neighbours(i):
    r, c = divmod(int(i), 6)
    return [r * 6 + c + d for d in (-1, 1) if 0 <= c + d < 6]


def harvest(story, i, now=None, rng=None):
    """The yield [(item, count), ...] of a ripe plot (cleared), or None."""
    if stage(story, i, now) != "ripe":
        return None
    rng = rng or random
    p = plots(story).pop(str(i))
    _g, lo, hi, _c, _gr = BERRIES[p["berry"]]
    n = min(hi, lo + int(round(p.get("care", 0) * CARE_STEP * (hi - lo))))
    if p.get("mulch") in ("RICH_MULCH", "AMAZE_MULCH"):
        n += 2
    got = [(item_of(p["berry"]), n)]
    chance = 0.4 if p.get("mulch") in ("SURPRISE_MULCH", "AMAZE_MULCH") else 0.2
    for j in neighbours(i):
        q = plots(story).get(str(j))
        new = MUTATIONS.get(frozenset((p["berry"], q["berry"]))) if q else None
        if new and rng.random() < chance:
            got.append((item_of(new), 1))
            break
    for item, k in got:
        story.inventory[item] = story.inventory.get(item, 0) + k
    return got


def compost(story, berries):
    """Three Berries -> three Mulch by their colours (X): Amaze with a Kee or Maranga, Surprise all one colour, Boost two
    of a colour, Rich three colours."""
    keys = [berry_key(b) for b in berries]
    if len(keys) != 3 or any(k not in BERRIES for k in keys):
        return None
    need = {}
    for k in keys:
        need[k] = need.get(k, 0) + 1
    if any(story.inventory.get(item_of(k), 0) < n for k, n in need.items()):
        return None
    for k, n in need.items():
        story.inventory[item_of(k)] -= n
    cols = [BERRIES[k][3] for k in keys]
    kind = ("AMAZE_MULCH" if set(keys) & {"KEE", "MARANGA"} else "SURPRISE_MULCH" if len(set(cols)) == 1
            else "BOOST_MULCH" if len(set(cols)) == 2 else "RICH_MULCH")
    story.inventory[kind] = story.inventory.get(kind, 0) + 3
    return kind


def blend(a, b):
    """Two Berries -> (juice name, effect, amount): effect "ev:<stat>" / "friend" / "level" / "reset"."""
    a, b = berry_key(a), berry_key(b)
    pair = frozenset((a, b))
    if pair == frozenset(("LANSAT", "STARF")):
        return "Rare Soda", "level", 3
    if pair == frozenset(("ENIGMA", "ROSELI")):
        return "Ultra Rare Soda", "level", 5
    if pair == frozenset(("KEE", "MARANGA")):
        return "Perilous Soup", "reset", 0
    ca, ga, cb, gb = BERRIES[a][3], BERRIES[a][4], BERRIES[b][3], BERRIES[b][4]
    g = tuple(sorted((ga, gb)))
    if ca == cb:
        n = SAME_ONE[ga] if a == b else SAME_TWO[g]
        return "%s Juice" % ca.title(), "ev:" + EV_JUICE[ca], n
    return "Colorful Shake", "friend", SHAKE[g]


def drink(mon, juice):
    """The juice's effect on a Pokemon; returns its line."""
    name, effect, n = juice
    who = getattr(mon, "display_name", "It")
    if effect == "friend":
        mon.friendship = min(255, int(getattr(mon, "friendship", 0) or 0) + n)
        return "%s drank the %s! It looks so happy." % (who, name)
    if effect == "level":
        mon.level_up(n)
        return "%s drank the %s! It grew to Lv. %d!" % (who, name, mon.level)
    if effect == "reset":
        mon.evs = {}
        return "%s drank the %s... Its effort points are back to zero." % (who, name)
    from src.pokemon import items as itlib
    stat = effect[3:]
    evs = dict(getattr(mon, "evs", None) or {})
    room = max(0, itlib.EV_TOTAL - sum(int(v or 0) for v in evs.values()))
    add = max(0, min(n, 252 - int(evs.get(stat, 0) or 0), room))
    evs[stat] = int(evs.get(stat, 0) or 0) + add
    mon.evs = evs
    mon.friendship = min(255, int(getattr(mon, "friendship", 0) or 0) + 4)
    return "%s drank the %s! Its effort points rose by %d." % (who, name, add)


def today():
    return datetime.date.today().isoformat()
