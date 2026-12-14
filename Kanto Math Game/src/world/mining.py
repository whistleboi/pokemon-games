"""The Underground's mining game (Sinnoh G7 part 1, 12-14): Platinum's own rules, from pret/pokeplatinum src/underground/mining.c
and Bulbapedia's "Underground" page (the appearance rates).

- A wall is 13 x 10 cells. Every cell starts 2 deep; ten 8 x 8 patches go to 4, then up to fifteen 5 x 5 patches to 6 (the
  game's two stamp patterns aren't in what we read: ours are round blobs of the same sizes).
- Hit a cell: it loses 2 layers. The pick takes 1 from the four cells beside it; the hammer takes 2 from those and 1 from the
  four corners. A hit on bare iron does nothing. Each hit weakens the wall: pick 4, hammer 8, out of 196; at 0 it collapses
  and you keep only what was already dug out.
- 2 to 4 treasures a wall (3 on your very first), picked by Platinum's appearance rates (odd or even Trainer ID, before or
  after the National Pokedex); then iron rocks while there's room, 8 things in all. A Plate never comes twice (once dug).
- Not Platinum's: Mysterious Shards S and L (Brilliant Diamond / Shining Pearl's Grand Underground), once you've entered
  Sinnoh's Hall of Fame, for Ramanas Park's slates (G11).
Spheres go to the Underground's own pouch (story_flags "ug_spheres" {item: count}); everything else to the Bag."""
import random

W, H = 13, 10
START_DEPTH, MAX_WALL, PICK, HAMMER = 2, 196, 4, 8


def _shape(rows):
    return [(x, y) for y, r in enumerate(rows.split("/")) for x, c in enumerate(r) if c == "1"]


def _box(w, h):
    return [(x, y) for y in range(h) for x in range(w)]


# item: (weights (odd ID, even ID, odd ID + National Dex, even ID + National Dex), [shapes - its turns])
ITEMS = {
    "SMALL_PRISM_SPHERE": ((30, 22, 27, 20), [_box(2, 2)]), "SMALL_PALE_SPHERE": ((22, 30, 20, 27), [_box(2, 2)]),
    "SMALL_RED_SPHERE": ((167, 194, 110, 164), [_box(2, 2)]), "SMALL_BLUE_SPHERE": ((194, 167, 150, 124), [_box(2, 2)]),
    "SMALL_GREEN_SPHERE": ((150, 150, 107, 107), [_box(2, 2)]),
    "LARGE_PRISM_SPHERE": ((15, 13, 13, 10), [_box(3, 3)]), "LARGE_PALE_SPHERE": ((13, 15, 10, 13), [_box(3, 3)]),
    "LARGE_RED_SPHERE": ((83, 96, 61, 75), [_box(3, 3)]), "LARGE_BLUE_SPHERE": ((96, 83, 75, 61), [_box(3, 3)]),
    "LARGE_GREEN_SPHERE": ((75, 75, 53, 53), [_box(3, 3)]),
    "ODD_KEYSTONE": ((0, 0, 2, 2), [_box(4, 4)]),
    "SUN_STONE": ((4, 1, 15, 3), [_shape("010/111/111")]),
    "STAR_PIECE": ((2, 2, 10, 10), [_shape("010/111/010")]),
    "MOON_STONE": ((2, 4, 3, 15), [_shape("0111/1110"), _shape("10/11/11/01")]),
    "HARD_STONE": ((4, 4, 20, 20), [_box(2, 2)]),
    "THUNDER_STONE": ((4, 1, 30, 5), [_shape("011/111/110")]),
    "EVERSTONE": ((4, 4, 20, 20), [_box(4, 2)]),
    "FIRE_STONE": ((4, 1, 30, 5), [_box(3, 3)]),
    "WATER_STONE": ((1, 4, 5, 30), [_shape("111/111/110")]),
    "LEAF_STONE": ((2, 4, 5, 30), [_shape("010/111/111/010"), _shape("0110/1111/0110")]),
    "HELIX_FOSSIL": ((0, 0, 12, 4), [_shape("0111/1111/1111/1110"), _shape("1110/1111/1111/0111")]),
    "DOME_FOSSIL": ((0, 0, 1, 13), [_shape("11111/11111/11111/01110")]),
    "CLAW_FOSSIL": ((0, 0, 12, 4), [_shape("0011/0111/0111/1110/1100"), _shape("11000/11110/01111/00111"),
                                    _shape("0011/0111/1110/1110/1100"), _shape("11100/11110/01111/00011")]),
    "ROOT_FOSSIL": ((0, 0, 4, 12), [_shape("11110/11111/11011/00011/00110"), _shape("00111/00111/10011/11111/01110"),
                                    _shape("01100/11000/11011/11111/01111"), _shape("01110/11111/11001/11100/11100")]),
    "OLD_AMBER": ((0, 0, 5, 5), [_shape("0111/1111/1111/1110"), _shape("1110/1111/1111/0111")]),
    "RARE_BONE": ((2, 2, 10, 10), [_shape("111/010/010/010/010/111"), _shape("100001/111111/100001")]),
    "REVIVE": ((8, 8, 10, 10), [_shape("010/111/010")]),
    "MAX_REVIVE": ((1, 1, 2, 2), [_box(3, 3)]),
    "RED_SHARD": ((13, 13, 17, 17), [_shape("111/110/111")]),
    "BLUE_SHARD": ((13, 13, 17, 17), [_shape("111/111/110")]),
    "YELLOW_SHARD": ((13, 13, 17, 17), [_shape("1010/1110/1111")]),
    "GREEN_SHARD": ((13, 13, 17, 17), [_shape("1111/1111/1101")]),
    "HEART_SCALE": ((33, 33, 30, 30), [_shape("10/11")]),
    "ARMOR_FOSSIL": ((0, 25, 0, 12), [_shape("01110/01110/11111/01110")]),
    "SKULL_FOSSIL": ((25, 0, 12, 0), [_shape("1111/1111/1111/0110")]),
    "LIGHT_CLAY": ((1, 1, 5, 2), [_shape("1010/1111/1111/0101")]),
    "IRON_BALL": ((1, 1, 2, 5), [_box(3, 3)]),
    "ICY_ROCK": ((2, 1, 11, 5), [_shape("0110/1111/1111/1001")]),
    "SMOOTH_ROCK": ((1, 2, 5, 11), [_shape("0010/1110/0111/0100")]),
    "HEAT_ROCK": ((2, 1, 11, 5), [_shape("1010/1111/1111")]),
    "DAMP_ROCK": ((1, 2, 5, 11), [_shape("111/111/101")]),
    **{p: ((1, 1, 1, 1), [_box(4, 3)]) for p in ("FLAME_PLATE", "SPLASH_PLATE", "ZAP_PLATE", "MEADOW_PLATE", "ICICLE_PLATE",
                                                 "FIST_PLATE", "TOXIC_PLATE", "EARTH_PLATE", "SKY_PLATE", "MIND_PLATE",
                                                 "INSECT_PLATE", "STONE_PLATE", "SPOOKY_PLATE", "DRACO_PLATE",
                                                 "DREAD_PLATE", "IRON_PLATE")},
}
SHARDS = {"MYSTERIOUS_SHARD_S": (40, [_shape("01/11")]), "MYSTERIOUS_SHARD_L": (10, [_shape("011/111/110")])}   # (BDSP's; after the Hall of Fame)
ROCKS = [[_box(4, 1), _box(1, 4)], [_box(2, 2)], [_shape("111/010"), _shape("01/11/01"), _shape("010/111"), _shape("10/11/10")],
         [_shape("110/011"), _shape("01/11/10")], [_shape("011/110"), _shape("10/11/01")], [_box(3, 3)], [_box(2, 4), _box(4, 2)]]
MAX_THINGS = 8
PLATES_FLAG, MINED_FLAG, SPHERES = "ug_plates", "ug_walls_mined", "ug_spheres"


def is_sphere(item):
    return item.endswith("_SPHERE")


def _blob(size):
    c = (size - 1) / 2.0
    return [(x, y) for y in range(size) for x in range(size) if (x - c) ** 2 + (y - c) ** 2 <= (c + 0.5) ** 2]


def _fits(occ, cells, ox, oy):
    return all(0 <= ox + x < W and 0 <= oy + y < H and (ox + x, oy + y) not in occ for x, y in cells)


def table(story):
    from src.world import battleground
    natdex = bool(story.story_flags.get("unlocked_national_dex"))
    col = (2 if natdex else 0) + (0 if int(getattr(story, "trainer_id", 0) or 0) % 2 else 1)
    dug = set(story.story_flags.get(PLATES_FLAG) or [])
    rows = [(k, w[col], shapes) for k, (w, shapes) in ITEMS.items() if w[col] and k not in dug]
    if battleground.hof_entries(story) >= 1:
        rows += [(k, w, shapes) for k, (w, shapes) in SHARDS.items()]
    return rows


def new_wall(story, rng=None):
    """A fresh wall: {"depth": [[..]], "things": [{"item", "cells"}], "rocks": [cells], "meter", "tool"}."""
    rng = rng or random.Random()
    depth = [[START_DEPTH] * W for _ in range(H)]
    for _ in range(10):
        ox, oy = rng.randrange(W + 8) - 8, rng.randrange(H + 8) - 5
        for x, y in _blob(8):
            if 0 <= ox + x < W and 0 <= oy + y < H:
                depth[oy + y][ox + x] = 4
    for _ in range(15):
        ox, oy = rng.randrange(W + 5) - 5, rng.randrange(H + 5) - 5
        spot = [(ox + x, oy + y) for x, y in _blob(5) if 0 <= ox + x < W and 0 <= oy + y < H]
        if spot and all(depth[y][x] >= 4 for x, y in spot):
            for x, y in spot:
                depth[y][x] = 6
    before = int(story.story_flags.get(MINED_FLAG) or 0)
    count = 3 if not before else rng.randint(2, 4)
    occ, things, rows = set(), [], table(story)
    tries = 0
    while len(things) < count and tries < 500:
        tries += 1
        item, _w, shapes = rng.choices(rows, weights=[w for _k, w, _s in rows])[0]
        if item.endswith("_PLATE") and any(t["item"] == item for t in things):
            continue
        cells = rng.choice(shapes)
        ox, oy = rng.randrange(W), rng.randrange(H)
        if _fits(occ, cells, ox, oy):
            put = {(ox + x, oy + y) for x, y in cells}
            occ |= put
            things.append({"item": item, "cells": sorted(put)})
    rocks = []
    if before:
        for _ in range(100):
            if len(things) + len(rocks) >= MAX_THINGS:
                break
            cells = rng.choice(rng.choice(ROCKS))
            ox, oy = rng.randrange(W), rng.randrange(H)
            if _fits(occ, cells, ox, oy):
                put = {(ox + x, oy + y) for x, y in cells}
                occ |= put
                rocks.append(sorted(put))
    return {"depth": depth, "things": things, "rocks": rocks, "meter": MAX_WALL, "tool": "PICK", "over": None}


def _rock_at(wall, x, y):
    return any((x, y) in map(tuple, r) for r in wall["rocks"])


def _lower(wall, x, y, n):
    if 0 <= x < W and 0 <= y < H:
        d = wall["depth"]
        d[y][x] = max(0, d[y][x] - n)


def hit(wall, x, y, tool=None):
    """One hit at cell (x, y). Returns "collapsed", "done" or None."""
    if wall["over"] or not (0 <= x < W and 0 <= y < H):
        return wall["over"]
    tool = tool or wall["tool"]
    wall["meter"] = max(0, wall["meter"] - (HAMMER if tool == "HAMMER" else PICK))
    if not (wall["depth"][y][x] == 0 and _rock_at(wall, x, y)):
        _lower(wall, x, y, 2)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            _lower(wall, x + dx, y + dy, 2 if tool == "HAMMER" else 1)
        if tool == "HAMMER":
            for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                _lower(wall, x + dx, y + dy, 1)
    if all(dug(wall, t) for t in wall["things"]):
        wall["over"] = "done"
    elif wall["meter"] <= 0:
        wall["over"] = "collapsed"
    return wall["over"]


def dug(wall, thing):
    return all(wall["depth"][y][x] == 0 for x, y in thing["cells"])


def finish(story, wall):
    """Into the Bag (spheres: the pouch) whatever was dug all the way out. Returns the items, in order."""
    got = [t["item"] for t in wall["things"] if dug(wall, t)]
    f = story.story_flags
    f[MINED_FLAG] = int(f.get(MINED_FLAG) or 0) + 1
    from src.world import spheres   # (G7 part 3: a sphere is a colour and a size, as Platinum's; wall["spheres"] says which)
    rng = random.Random()
    wall["spheres"] = []
    for item in got:
        if is_sphere(item):
            colour, size = spheres.mined_size(item, wall["meter"], rng)
            wall["spheres"].append((colour, size, spheres.add(story, colour, size)))
        else:
            story.inventory[item] = story.inventory.get(item, 0) + 1
            if item.endswith("_PLATE"):
                f[PLATES_FLAG] = sorted(set(f.get(PLATES_FLAG) or []) | {item})
    return got
