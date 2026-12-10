"""The Omega Ruby remakes of the Emerald-only places (12-07, Jordan: "do the remakes. you could take inspiration from the
original shapes of the 2d maps and adjust the 3d ones as needed. That would look closer to the original"; branch
region/hoenn-pilot, kanto_handoff/oras_map_tools/HOENN_PILOT.md).

The 3DS games are more open than the old ones (Jordan: "could the walkways be wider? the 3d games are more open"), so each
place keeps its old shape but is opened up the way Omega Ruby's Mirage Caves and Mirage spots are: every passage grows by
a tile each side (a 1-tile corridor becomes 3 wide, rooms get a tile all round), then nooks are rounded off. Never:
  * through a thin wall between two parts of a path that are far apart along it (no new shortcuts: mazes stay mazes);
  * into the sea or a building, beside water (a shore keeps its rim of rock), or within MARGIN tiles of the map's edge (caves keep room for their three wall tiers);
  * moving anyone or anything: people, items, ladders, doors and ways out keep their tiles.
The scenes (assets/3d/hoenn) are built from the opened grids by cave_pilot.py / island_pilot.py.
"""
import os
from collections import deque

# area: (floors to open (None: all; a map without floors is floor 0), margin, picture-checked (FireRed's grids draw the
# sea as plain blocked tiles, so the picture says which blocked tiles are water))
PLACES = {
    "HOENN_ARTISAN_CAVE": (None, 3, False),
    "HOENN_ALTERING_CAVE": (None, 3, False),
    "HOENN_DESERT_UNDERPASS": (None, 3, False),
    "FARAWAY_ISLAND": (None, 1, True),
    "BIRTH_ISLAND": (None, 1, True),
    "NAVEL_ROCK": ([0, 1, 2, 3, 8, 20], 2, True),   # (the 7 x 7 ladder rooms stay as they are: no room to open)
}
SHORTCUT = 6      # (a newly opened tile may only join walk tiles this close to each other along the path)
GAME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def _walk(ch):
    return ch not in "c~" and not ("A" <= ch <= "Z" and ch not in "NDQMGPS")


def _water(pic, w, h):
    """Blocked tiles that are water in the picture (more than half the tile blue)."""
    try:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        import pygame
        s = pygame.image.load(os.path.join(GAME, "assets", "graphics", "tiles", pic))
    except Exception:
        return set()
    out = set()
    for y in range(h):
        for x in range(w):
            n = blue = 0
            for j in range(0, 16, 3):
                for i in range(0, 16, 3):
                    px, py = x * 16 + i, y * 16 + j
                    if px < s.get_width() and py < s.get_height():
                        r, g, b = s.get_at((px, py))[:3]
                        n += 1
                        blue += b > r + 50 and b > g + 10
            if n and blue * 2 > n:
                out.add((x, y))
    return out


def _near(grid, a, others, w, h):
    """True if every tile in others is within SHORTCUT steps of a, walking on walk tiles."""
    want = set(others) - {a}
    if not want:
        return True
    seen = {a: 0}
    q = deque([a])
    while q and want:
        x, y = q.popleft()
        d = seen[(x, y)]
        if d >= SHORTCUT:
            continue
        for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= u < w and 0 <= v < h and (u, v) not in seen and _walk(grid[v][u]):
                seen[(u, v)] = d + 1
                want.discard((u, v))
                q.append((u, v))
    return not want


def open_up(art, margin, water=frozenset()):
    """The art with its passages opened a tile each side and its nooks rounded (see the module's note)."""
    h, w = len(art), len(art[0])
    grid = [list(r) for r in art]

    wet = {(x, y) for y in range(h) for x in range(w) if art[y][x] == "~"} | set(water)

    def can(x, y):   # (rock, inside the margin, and not water or next to it: shores keep their rim of rock)
        return (grid[y][x] == "c" and margin <= x < w - margin and margin <= y < h - margin
                and not any((x + i, y + j) in wet for i in (-1, 0, 1) for j in (-1, 0, 1)))

    def walk_nb(x, y, diag=True):
        d = ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (1, -1), (-1, 1), (-1, -1)) if diag else ())
        return [(x + i, y + j) for i, j in d if 0 <= x + i < w and 0 <= y + j < h and _walk(grid[y + j][x + i])]

    # 1) grow every passage by a tile (4 and diagonal neighbours), shortcuts refused
    grow = []
    for y in range(h):
        for x in range(w):
            if can(x, y):
                nb = walk_nb(x, y)
                if nb and _near(grid, nb[0], nb, w, h):
                    grow.append((x, y))
    for x, y in grow:
        grid[y][x] = "."
    # 2) round the nooks: rock with walk on three of its four sides opens (twice)
    for _ in range(2):
        add = []
        for y in range(h):
            for x in range(w):
                if can(x, y):
                    nb = walk_nb(x, y, diag=False)
                    if len(nb) >= 3 and _near(grid, nb[0], nb, w, h):
                        add.append((x, y))
        for x, y in add:
            grid[y][x] = "."
    return ["".join(r) for r in grid]


def apply(maps):
    for key, (floors, margin, by_pic) in PLACES.items():
        m = maps.get(key)
        if not m:
            continue
        parts = m["floors"] if m.get("floors") else [m]
        for i, f in enumerate(parts):
            if floors is not None and i not in floors:
                continue
            art = f["art"]
            water = set()
            if by_pic:
                pic = ((f.get("roofs") or m.get("roofs") or {}).get("_picture") or {}).get("f")
                water = _water(pic, len(art[0]), len(art)) if pic else set()
            f["art"] = open_up(art, margin, frozenset(water))
            # (the flat view's picture: a straight-down render of the remade scene, <picture>_or.png - flat_render.py; the
            #  old picture's top layer no longer fits, so it goes)
            roofs = f.get("roofs") or m.get("roofs")
            if roofs and roofs.get("_picture", {}).get("f") and not roofs["_picture"]["f"].endswith("_or.png"):
                f["roofs"] = dict(roofs, _picture=dict(roofs["_picture"], f=roofs["_picture"]["f"][:-4] + "_or.png"))
            f.pop("overheads", None)
