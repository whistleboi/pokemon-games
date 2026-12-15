"""The Underground's spheres (Sinnoh G7 part 3, 12-14), as Platinum keeps them (pret/pokeplatinum src/underground/spheres.c,
src/underground.c, treasure_prices.c, vendors.c, mining.c):

- A sphere is a colour (Prism, Pale, Red, Blue, Green) and a size (1-99). You carry up to 40 (story_flags "ug_spheres":
  [[colour, size], ...]). Dug out of a wall: a small one is 1-5 (Prism and Pale 1-2), a large one 10 more, plus up to 5
  for how much of the wall was left and 5 more if it didn't collapse.
- Bury one on a tunnel tile (face it: BURY) and it grows every day: Green 5-9, Red and Blue 3-6, Prism and Pale 1-2,
  up to 99 (Underground_HandleDailyEvents). Bury one on another of its colour and they merge: the bigger one plus a fifth
  of the smaller, plus 1. Up to 100 buried (story_flags "ug_buried" {"x,y": [colour, size, growth]}). Dig it up for the
  grown sphere. Buried spheres make the walls near them glint more (src/world/underground.py).
- Treasure vendors (four, in the outer networks' far corners) take treasures from your Bag for a sphere: each treasure has
  its colour and a size range, the size picked fresh each day."""
import datetime as _dt
import random as _rnd

POUCH, BURIED, GROWN = "ug_spheres", "ug_buried", "ug_grow_day"
COLOURS = ("PRISM", "PALE", "RED", "BLUE", "GREEN")
CARRY, MAX_BURIED, MAX_SIZE = 40, 100, 99
GROWTH = {"PRISM": (1, 2), "PALE": (1, 2), "RED": (3, 4), "BLUE": (3, 4), "GREEN": (5, 5)}   # (base, how many more at random)

# treasure_prices.c: what a treasure vendor gives for each treasure: (colour, smallest, largest)
PRICES = {
    "OVAL_STONE": ("PALE", 15, 20), "ODD_KEYSTONE": ("PRISM", 50, 60), "SUN_STONE": ("RED", 25, 35),
    "STAR_PIECE": ("PALE", 35, 45), "MOON_STONE": ("PALE", 25, 35), "HARD_STONE": ("RED", 25, 35),
    "THUNDER_STONE": ("PRISM", 25, 35), "EVERSTONE": ("PALE", 25, 35), "FIRE_STONE": ("RED", 25, 35),
    "WATER_STONE": ("BLUE", 25, 35), "LEAF_STONE": ("GREEN", 25, 35), "HELIX_FOSSIL": ("BLUE", 30, 50),
    "DOME_FOSSIL": ("GREEN", 30, 50), "CLAW_FOSSIL": ("BLUE", 30, 50), "ROOT_FOSSIL": ("GREEN", 30, 50),
    "OLD_AMBER": ("PRISM", 30, 50), "RARE_BONE": ("PALE", 25, 35), "REVIVE": ("PALE", 5, 10), "MAX_REVIVE": ("PALE", 40, 50),
    "RED_SHARD": ("RED", 20, 25), "BLUE_SHARD": ("BLUE", 20, 25), "YELLOW_SHARD": ("PRISM", 20, 25),
    "GREEN_SHARD": ("GREEN", 20, 25), "HEART_SCALE": ("RED", 5, 10), "ARMOR_FOSSIL": ("BLUE", 30, 50),
    "SKULL_FOSSIL": ("GREEN", 30, 50), "LIGHT_CLAY": ("PALE", 40, 50), "IRON_BALL": ("PRISM", 40, 50),
    "ICY_ROCK": ("PALE", 35, 40), "SMOOTH_ROCK": ("PRISM", 35, 40), "HEAT_ROCK": ("RED", 40, 50), "DAMP_ROCK": ("BLUE", 40, 50),
    "FLAME_PLATE": ("RED", 70, 80), "SPLASH_PLATE": ("BLUE", 70, 80), "ZAP_PLATE": ("PRISM", 70, 80),
    "MEADOW_PLATE": ("GREEN", 70, 80), "ICICLE_PLATE": ("BLUE", 70, 80), "FIST_PLATE": ("PRISM", 70, 80),
    "TOXIC_PLATE": ("PALE", 70, 80), "EARTH_PLATE": ("GREEN", 70, 80), "SKY_PLATE": ("BLUE", 70, 80),
    "MIND_PLATE": ("PALE", 70, 80), "INSECT_PLATE": ("GREEN", 70, 80), "STONE_PLATE": ("PRISM", 70, 80),
    "SPOOKY_PLATE": ("PALE", 70, 80), "DRACO_PLATE": ("RED", 70, 80), "DREAD_PLATE": ("RED", 70, 80),
    "IRON_PLATE": ("PRISM", 70, 80)}

# vendors.c sUndergroundVendors: the treasure vendors' spots (goods and trap vendors come with traps, a later part)
TREASURE_VENDORS = [(40, 471), (471, 72), (471, 471), (40, 72)]


def _day():
    return _dt.date.today().toordinal()


def name(colour, size):
    return f"{colour.title()} Sphere ({size})"


def pouch(story):
    """Your spheres, [[colour, size], ...] (part 1's counts {"SMALL_RED_SPHERE": n} become spheres of 3 and 13)."""
    f = story.story_flags
    p = f.get(POUCH)
    if isinstance(p, dict):
        out = []
        for item, n in p.items():
            parts = str(item).split("_")
            if len(parts) == 3 and parts[1] in COLOURS:
                out += [[parts[1], 13 if parts[0] == "LARGE" else 3]] * int(n or 0)
        p = f[POUCH] = out[:CARRY]
    elif not isinstance(p, list):
        p = f[POUCH] = []
    return p


def add(story, colour, size):
    """One more sphere in the pouch: False if it's full (40)."""
    p = pouch(story)
    if len(p) >= CARRY:
        return False
    p.append([colour, max(1, min(MAX_SIZE, int(size)))])
    return True


def mined_size(item, meter, rng):
    """mining.c Mining_GenerateSizeOfMinedSphere: a sphere's size as it comes out of a wall with meter left (of 196)."""
    colour = item.split("_")[1]
    size = rng.randint(1, 2) if colour in ("PRISM", "PALE") else rng.randint(1, 5)
    if item.startswith("LARGE_"):
        size += 10
    size += max(0, int(meter)) // (196 // 5)
    if meter > 0:
        size += 5
    return colour, size


def buried(story):
    """The buried spheres, grown to today: {"x,y": [colour, size, growth]}."""
    f = story.story_flags
    b = f.get(BURIED)
    if not isinstance(b, dict):
        b = f[BURIED] = {}
    today, last = _day(), f.get(GROWN)
    if last is None:
        f[GROWN] = today
    elif today > int(last):
        rng = _rnd.Random(f"ug_grow@{last}")
        for _ in range(min(99, today - int(last))):
            for k in sorted(b):
                c, s, g = b[k]
                base, more = GROWTH[c]
                b[k][2] = min(MAX_SIZE, g + base + rng.randrange(more))
        f[GROWN] = today
    return b


def size_of(entry):
    return min(MAX_SIZE, entry[1] + entry[2])


def bury(story, t, i):
    """Bury pouch sphere i at tile t: lines to show."""
    p, b = pouch(story), buried(story)
    colour, size = p[i]
    k = f"{t[0]},{t[1]}"
    old = b.get(k)
    if old and old[0] != colour:
        return ["Something is already buried here."]
    if not old and len(b) >= MAX_BURIED:
        return ["You can't bury any more spheres."]
    p.pop(i)
    if old:
        big, small = (old[1], size) if old[1] > size else (size, old[1])
        old[1] = min(MAX_SIZE, big + small // 5 + 1)
    else:
        b[k] = [colour, size, 0]
    return [f"You buried the {name(colour, size)}."]


def dig_up(story, t):
    """Dig up the sphere buried at t: lines to show (None if nothing's there)."""
    b = buried(story)
    k = f"{t[0]},{t[1]}"
    if k not in b:
        return None
    c, s, g = b[k]
    if not add(story, c, size_of(b[k])):
        return ["Your sphere case is full. (You can carry 40.)"]
    del b[k]
    grew = size_of([c, s, g]) - s
    return [f"You dug up a {name(c, size_of([c, s, g]))}!"] + ([f"It grew by {grew}!"] if grew > 0 else [])


def offer(item, vendor=0):
    """What a treasure vendor gives today for item: (colour, size), or None."""
    p = PRICES.get(item)
    if not p:
        return None
    colour, lo, hi = p
    return colour, _rnd.Random(f"ug_vendor@{_day()}:{vendor}:{item}").randrange(lo, hi)


def sell(story, item, vendor=0):
    """Trade one item from the Bag to a treasure vendor: lines to show."""
    got = offer(item, vendor)
    if not got or story.inventory.get(item, 0) <= 0:
        return ["Vendor: You don't have that."]
    if len(pouch(story)) >= CARRY:
        return ["Vendor: Your sphere case is full! (You can carry 40.)"]
    story.inventory[item] -= 1
    if story.inventory[item] <= 0:
        del story.inventory[item]
    add(story, *got)
    return [f"Vendor: Thanks! Here's a {name(*got)} for it."]


# ---- G7 part 5 (12-14): spheres the game buries in the tunnel floors each day (Bulbapedia: a floor sparkle from the
# radar ping is "either a trap or a sphere"; face it and press A to dig it up). How many and how big wasn't found: 16 a
# day, sizes 1-10, colours weighted as the small spheres' mining rates (Red, Blue, Green common; Prism, Pale rare) - ours.
FLOOR_A_DAY, FLOOR_TAKEN = 16, "ug_floor_taken"
_FLOOR_W = {"RED": 167, "BLUE": 194, "GREEN": 150, "PRISM": 30, "PALE": 22}
_FLOOR = {}


def floor(key, art, nets_ok, day=None):
    """The day's floor spheres {(x, y): [colour, size]} on tunnel tiles in the big networks (nets_ok(t) -> bool)."""
    d = day if day is not None else _day()
    ck = (key, d, id(art))
    if ck not in _FLOOR:
        rng = _rnd.Random(f"{key}@{d}:floor_spheres")
        tiles = [(x, y) for y in range(1, len(art), 3) for x in range(1, len(art[y]), 3) if art[y][x] == "."]
        cs, ws = list(_FLOOR_W), list(_FLOOR_W.values())
        out = {}
        while tiles and len(out) < FLOOR_A_DAY:
            t = tiles.pop(rng.randrange(len(tiles)))
            if nets_ok(t):
                out[t] = [rng.choices(cs, ws)[0], rng.randint(1, 10)]
        _FLOOR.clear()
        _FLOOR[ck] = out
    return _FLOOR[ck]


def floor_taken(story):
    f = story.story_flags.get(FLOOR_TAKEN)
    if not isinstance(f, dict) or f.get("day") != _day():
        f = story.story_flags[FLOOR_TAKEN] = {"day": _day(), "at": []}
    return f["at"]
