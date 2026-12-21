"""The rules of a route dungeon, with no pygame (so they can be tested, and reused by a standalone game).

A Run is one walk through an area: its floors (made as you reach them), you, the wild Pokemon and
trainers on each floor, the items lying around and the way out. The game's screen asks the Run to
take a step and gets back what happened (a bump into a wild Pokemon, an item picked up, an exit...);
what a wild Pokemon or an item *is* stays the screen's business (the "payload").

Tiles: WALL (trees or rock, by the area's style), FLOOR (a path), GRASS (tall grass: walkable,
and where wild Pokemon like to sit) and WATER (a pond: not walkable; you fish in it).

Floors are kept once made: STAIRS go on to the next floor, STAIRS_UP back to the one before (the same
layout, as you left it). Figures stand still: the area's story people and Pokemon (a boss, an event).

A fixed place (recipe "fixed": a building) is the same every visit: its floors are made from a seed of its
own ("seed"), and its trainers stand in the same spots. A drawn place (recipe "layout": the Game Corner)
isn't made at all: each floor is drawn in text ('#' wall, '.' floor, ',' grass, '~' water, '@' the start;
"legend" says what its other letters are: {"exit": area}, {"figure": a figure's text}, {"decor": name}, a
wall with something on it, a slot machine). "fog": false shows the whole floor (no fog of war).

An open place (recipe "open": a Safari Zone, a Wild Area) has no stairs: the way to the next area is an
opening in the floor's east edge, and the way back one in its west edge (you come in beside it).
"""
import inspect
import random
from collections import deque

CURRENT_FLOOR = 0  # the floor being made or walked right now (a floor's own wild pool: the seabed's)
CURRENT_TILE = None  # the tile a new wild Pokemon will stand on (out on the sea: the area's surfing Pokemon)
ENTRANCE_COUNT = 0  # how many tiles the way out you left by had (0: unknown): a wide edge maps place for place
ENTRANCE_SPREAD = False  # the count is of buildings, not door tiles (out of one of Route 2's two gatehouses into Viridian Forest, whose gates are three tiles wide): the same way along
ENTRANCE_INDEX = 0  # which of several ways in from the same place you came by (Route 41's four Whirl Islands caves)
ENTRANCE_WATER = None  # did you leave by water (True) or by land (False)? None: not known. Of several floors with a way back, the
                       # one that matches is taken (Pastoria to Route 213: the land way to its gatehouse, the sea to its sea edge)
WALL, FLOOR, GRASS, WATER, SURF = 0, 1, 2, 3, 4  # (SURF: open sea, crossed with HM Surf)
DIRS = ((0, -1), (1, 0), (0, 1), (-1, 0))
STAIRS = "STAIRS"
STAIRS_UP = "STAIRS_UP"

STYLES = {
    # room size (share of its cell), corridor width, how much of a room is tall grass, rooms skipped
    "field": {"room": (0.62, 0.92), "corridor": 2, "grass": 0.35, "skip": 0.0},
    "forest": {"room": (0.45, 0.75), "corridor": 1, "grass": 0.6, "skip": 0.2},
    "cave": {"room": (0.45, 0.8), "corridor": 1, "grass": 0.0, "skip": 0.25},
    # indoors: big rooms, straight halls, no grass (Silph Co., the Pokemon Tower, the S.S. Anne...)
    "building": {"room": (0.7, 0.95), "corridor": 2, "grass": 0.0, "skip": 0.0},
    # the open sea: you surf (the floor is water you can cross), rocks and islets between
    "sea": {"room": (0.7, 0.95), "corridor": 3, "grass": 0.25, "skip": 0.0},
}


class Room:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def center(self):
        return self.x + self.w // 2, self.y + self.h // 2

    def contains(self, x, y):
        return self.x <= x < self.x + self.w and self.y <= y < self.y + self.h

    def tiles(self):
        return [(x, y) for y in range(self.y, self.y + self.h) for x in range(self.x, self.x + self.w)]


class Decor(dict):
    """A floor's decor that keeps apart its few marked entries ("kind:x,y": stones, crates, barriers, pressed
    switches), which the live 3D view draws every frame (12-07: Paldea's whole-area routes have ~270,000 plain
    decor tiles, and scanning them all took 100 ms a frame)."""

    def _m(self):
        return self.__dict__.setdefault("marked_keys", set())   # (also before __init__: a pickled or copied floor)

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.marked_keys = {t for t, v in self.items() if isinstance(v, str) and ":" in v}

    def __setitem__(self, t, v):
        super().__setitem__(t, v)
        (self._m().add if isinstance(v, str) and ":" in v else self._m().discard)(t)

    def __delitem__(self, t):
        super().__delitem__(t)
        self._m().discard(t)

    def pop(self, t, *d):
        self._m().discard(t)
        return super().pop(t, *d)

    def popitem(self):
        t, v = super().popitem()
        self._m().discard(t)
        return t, v

    def setdefault(self, t, v=None):
        if t not in self:
            self[t] = v
        return self[t]

    def update(self, *a, **k):
        for t, v in dict(*a, **k).items():
            self[t] = v

    def clear(self):
        super().clear()
        self._m().clear()

    def marked(self):
        """The (tile, what) entries with a "kind:..." value, in the dict's own order."""
        m = self._m()
        if len(m) * 8 < len(self):
            return sorted(((t, self[t]) for t in m), key=lambda tv: tv[0][::-1])
        return [(t, v) for t, v in self.items() if t in m]


def marked_decor(decor):
    """decor's "kind:..." entries (all of a plain dict's items, for one made elsewhere)."""
    return decor.marked() if isinstance(decor, Decor) else list(decor.items())


class Floor:
    def __init__(self, w, h, style="field"):
        self.w, self.h, self.style = w, h, style
        self.tiles = [[WALL] * w for _ in range(h)]
        self.rooms = []
        self.start = (1, 1)
        self.exits = {}      # (x, y) -> an area key, or STAIRS
        self.items = {}      # (x, y) -> item key
        self.tm_spots = {}   # (x, y) -> TM spot id (fixed spots; the TM inside is picked per save)
        self.movers = []     # wild Pokemon and trainers
        self.seen = set()    # tiles the player has seen (the mini-map and the fog)
        self.decor = Decor()  # (x, y) -> what stands on that wall tile (a drawn place's slot machines)
        self.spots = {}      # figure text -> (x, y): where a drawn place's figures stand
        self.ice = set()     # sheet ice: step on it and you slide till something stops you (the Ice Path)
        self.current = {}    # (x, y) -> (dx, dy): a sea current carries you that way (Routes 132-134)
        self.deep = set()    # deep sea: Dive here to the seabed floor
        self.bridge = {}     # (x, y) -> (dx, dy): a log bridge and the line it runs along (Victory Road)

    def inside(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h

    def tile(self, x, y):
        return self.tiles[y][x] if self.inside(x, y) else WALL

    def walkable(self, x, y):
        return self.tile(x, y) not in (WALL, WATER)

    def room_at(self, x, y):
        for r in self.rooms:
            if r.contains(x, y):
                return r
        return None

    def mover_at(self, x, y):
        for m in self.movers:  # (a jumbo one, size 2: a Max Raid's Pokemon, takes up 2 x 2 tiles)
            k = getattr(m, "size", 1)
            if m.x <= x < m.x + k and m.y <= y < m.y + k and not getattr(m, "through", False):   # (through: yours, out on Let's Go)
                return m
        return None

    def occupied(self, x, y):
        return ((x, y) in self.exits or (x, y) in self.items or (x, y) in self.tm_spots
                or self.mover_at(x, y) is not None)


class Mover:
    """A wild Pokemon ("wild"), a trainer ("trainer") or a story figure ("figure": stands still) on the map."""

    def __init__(self, kind, x, y, payload=None, facing=(0, 1)):
        self.kind, self.x, self.y, self.payload, self.facing = kind, x, y, payload, facing
        self.alert = False  # a wild one that has noticed you (it chases)
        self.temper = "chase"   # a wild one's way (11-24): "chase" comes for you, "wander" ignores you, "shy" keeps away


# ---------------------------------------------------------------- making a floor
def _carve(floor, x, y, kind=FLOOR):
    if 0 < x < floor.w - 1 and 0 < y < floor.h - 1 and floor.tiles[y][x] == WALL:
        floor.tiles[y][x] = kind


def _corridor(floor, a, b, width, rng):
    """An L-shaped path from a to b (horizontal first or vertical first, at random)."""
    (x1, y1), (x2, y2) = a, b
    legs = [((x1, y1), (x2, y1)), ((x2, y1), (x2, y2))]
    if rng.random() < 0.5:
        legs = [((x1, y1), (x1, y2)), ((x1, y2), (x2, y2))]
    for (sx, sy), (ex, ey) in legs:
        for x in range(min(sx, ex), max(sx, ex) + 1):
            for y in range(min(sy, ey), max(sy, ey) + 1):
                for k in range(width):
                    _carve(floor, x + (k if sx == ex else 0), y + (k if sy == ey else 0))


def arena(rng, w=56, h=34, style="field"):
    """One big open floor with nothing in the way of the view (Hyperspace Lumiose, Jordan 11-06): walls only
    round the edge, patches of tall grass, a few lone pillars. Its "rooms" are its four quarters (no walls
    between them), so the start and the way on still go far apart."""
    floor = Floor(w, h, style)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            floor.tiles[y][x] = FLOOR
    for _ in range(max(3, w * h // 220)):  # tall grass patches
        cx, cy, rx, ry = rng.randint(3, w - 4), rng.randint(3, h - 4), rng.randint(2, 4), rng.randint(1, 3)
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if 1 <= x < w - 1 and 1 <= y < h - 1 and ((x - cx) / (rx + .5)) ** 2 + ((y - cy) / (ry + .5)) ** 2 <= 1:
                    floor.tiles[y][x] = GRASS
    for _ in range(max(2, w * h // 400)):  # lone pillars (one tile: they never cut a way off)
        x, y = rng.randint(3, w - 4), rng.randint(3, h - 4)
        if all(floor.tiles[y + dy][x + dx] != WALL for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            floor.tiles[y][x] = WALL
    hw, hh = (w - 2) // 2, (h - 2) // 2
    floor.rooms = [Room(1 + i * hw, 1 + j * hh, hw, hh) for j in range(2) for i in range(2)]
    return floor


def generate(rng, w=44, h=30, style="field", ponds=0):
    """A floor: rooms in a grid of cells, joined by paths (every room reachable). ponds: how many rooms get
    a pond (kept off the room's middle row and column, where the paths cross, so it never cuts a way)."""
    st = STYLES.get(style, STYLES["field"])
    floor = Floor(w, h, style)
    cols, rows = max(2, w // 12), max(2, h // 10)
    cw, ch = (w - 2) // cols, (h - 2) // rows
    points = {}
    for cy in range(rows):
        for cx in range(cols):
            x0, y0 = 1 + cx * cw, 1 + cy * ch
            if rng.random() < st["skip"] and len(points) > 0:
                # no room here: a single bend in the path keeps the grid connected
                points[(cx, cy)] = (x0 + rng.randint(2, cw - 3), y0 + rng.randint(2, ch - 3))
                continue
            k = rng.uniform(*st["room"])
            rw, rh = max(4, int((cw - 2) * k)), max(4, int((ch - 2) * k))
            rx = x0 + 1 + rng.randint(0, max(0, cw - 2 - rw))
            ry = y0 + 1 + rng.randint(0, max(0, ch - 2 - rh))
            room = Room(rx, ry, rw, rh)
            floor.rooms.append(room)
            for (tx, ty) in room.tiles():
                _carve(floor, tx, ty)
            points[(cx, cy)] = room.center
    # a random spanning tree over the cells, plus a few extra links (loops make chases fun)
    cells = list(points)
    start = rng.choice(cells)
    done, edges, stack = {start}, [], [start]
    while stack:
        cur = stack[-1]
        nxt = [(cur[0] + dx, cur[1] + dy) for dx, dy in DIRS if (cur[0] + dx, cur[1] + dy) in points
               and (cur[0] + dx, cur[1] + dy) not in done]
        if not nxt:
            stack.pop()
            continue
        n = rng.choice(nxt)
        edges.append((cur, n))
        done.add(n)
        stack.append(n)
    for c in cells:
        for dx, dy in ((1, 0), (0, 1)):
            n = (c[0] + dx, c[1] + dy)
            if n in points and (c, n) not in edges and (n, c) not in edges and rng.random() < 0.25:
                edges.append((c, n))
    for a, b in edges:
        _corridor(floor, points[a], points[b], st["corridor"], rng)
    # tall grass in the rooms
    for room in floor.rooms:
        for _ in range(rng.randint(1, 3) if st["grass"] else 0):
            gw = max(2, int(room.w * rng.uniform(0.3, 0.3 + st["grass"])))
            gh = max(2, int(room.h * rng.uniform(0.3, 0.3 + st["grass"])))
            gx = room.x + rng.randint(0, max(0, room.w - gw))
            gy = room.y + rng.randint(0, max(0, room.h - gh))
            for y in range(gy, gy + gh):
                for x in range(gx, gx + gw):
                    if floor.tiles[y][x] == FLOOR:
                        floor.tiles[y][x] = GRASS
    for room in rng.sample(floor.rooms, min(ponds, len(floor.rooms))):
        _pond(floor, room, rng)
    return floor


def _pond(floor, room, rng):
    """Water in one corner of a room, clear of its middle (where the paths cross) and its edge."""
    cx, cy = room.center
    xs = [x for x in range(room.x + 1, room.x + room.w - 1) if abs(x - cx) > 1]
    ys = [y for y in range(room.y + 1, room.y + room.h - 1) if abs(y - cy) > 1]
    left, top = rng.random() < 0.5, rng.random() < 0.5
    xs = [x for x in xs if (x < cx) == left]
    ys = [y for y in ys if (y < cy) == top]
    for y in ys:
        for x in xs:
            if floor.tiles[y][x] in (FLOOR, GRASS):
                floor.tiles[y][x] = WATER


def distances(floor, start):
    """Steps from start to every walkable tile."""
    dist = {start: 0}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS:
            n = (x + dx, y + dy)
            if n not in dist and floor.walkable(*n):
                dist[n] = dist[(x, y)] + 1
                q.append(n)
    return dist


def _walk_from_ways(floor, landings):
    """Every tile you can walk to from where the floor's ways in set you down (landings: beside its stairs, pads and ways
    out, the side the game puts you on), never across one of them."""
    todo = [t for t in landings if t not in floor.exits]
    seen = set(todo)
    while todo:
        x, y = todo.pop()
        for dx, dy in DIRS:
            n = (x + dx, y + dy)
            if n not in seen and n not in floor.exits and floor.walkable(*n):
                seen.add(n)
                todo.append(n)
    return seen


def on_foot(floor, start):
    """The tiles you can walk to from start without Surf (from out on the sea: the sea too)."""
    wet = floor.tile(*start) in (SURF, WATER)
    seen, q = {start}, deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in DIRS:
            n = (x + dx, y + dy)
            if n not in seen and floor.walkable(*n) and (wet or floor.tile(*n) not in (SURF, WATER)):
                seen.add(n)
                q.append(n)
    return seen


def path(floor, start, goal, blocked=()):
    """The steps from start to goal (start left out), or [] if there's no way. blocked: tiles to go
    around (the goal itself may be one: you walk up to it and bump it)."""
    if start == goal or not floor.walkable(*goal):
        return []
    blocked = set(blocked) - {goal}
    prev = {start: None}
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur == goal:
            break
        for dx, dy in DIRS:
            n = (cur[0] + dx, cur[1] + dy)
            if n not in prev and floor.walkable(*n) and n not in blocked:
                prev[n] = cur
                q.append(n)
    if goal not in prev:
        return []
    steps, cur = [], goal
    while cur != start:
        steps.append(cur)
        cur = prev[cur]
    return steps[::-1]


_GROUND = {}   # (a floor's walkable tiles and grass, row by row: {id(floor): (floor, [[the row as it was, xs, grass xs], ...])})


def _ground_rows(floor):
    """The floor's rows as (walkable xs, grass xs), each read again only when it has changed (12-17: a whole-area map's
    600,000 tiles were looked through for every wild Pokemon that came, a third of a second)."""
    kept = _GROUND.get(id(floor))
    if not kept or kept[0] is not floor or len(kept[1]) != floor.h:
        if len(_GROUND) >= 4:
            _GROUND.pop(next(iter(_GROUND)))
        kept = _GROUND[id(floor)] = (floor, [[None, (), ()] for _ in range(floor.h)])
    for row, k in zip(floor.tiles, kept[1]):
        if row != k[0]:
            k[:] = [list(row), [x for x, c in enumerate(row) if c not in (WALL, WATER)], [x for x, c in enumerate(row) if c == GRASS]]
    return kept[1]


class _Spots:
    """Tiles in reading order, as a list would have them, kept as rows: what rng.choice asks of it."""

    def __init__(self, rows):
        self.rows, self.n = rows, sum(len(xs) for _y, xs in rows)

    def __len__(self):
        return self.n

    def __getitem__(self, i):
        for y, xs in self.rows:
            if i < len(xs):
                return (xs[i], y)
            i -= len(xs)
        raise IndexError(i)


def _far_spots(floor, rng, start, min_dist):
    """_free_tile(prefer_grass=True, far_from=start) on a big floor: the same tile from the same rng."""
    taken = set(floor.exits) | set(floor.items) | set(floor.tm_spots) | {tuple(floor.start)}
    for m in floor.movers:
        k = getattr(m, "size", 1)
        taken.update((m.x + dx, m.y + dy) for dx in range(k) for dy in range(k))
    for dy in range(-min_dist + 1, min_dist):
        r = min_dist - 1 - abs(dy)
        taken.update((start[0] + dx, start[1] + dy) for dx in range(-r, r + 1))
    off = {}
    for x, y in taken:
        off.setdefault(y, set()).add(x)
    ground = _ground_rows(floor)
    left = lambda part: _Spots([(y, [x for x in k[part] if x not in off[y]] if y in off else k[part]) for y, k in enumerate(ground) if k[part]])
    ok = left(1)
    grass = left(2)
    if len(grass) and rng.random() < 0.75:
        ok = grass
    return rng.choice(ok) if len(ok) else None


def _free_tile(floor, rng, room=None, avoid=(), prefer_grass=False, far_from=None, min_dist=0):
    if prefer_grass and far_from is not None and not room and not avoid and floor.w * floor.h >= 4000:
        return _far_spots(floor, rng, far_from, min_dist)
    # (what floor.occupied asks, gathered once: it looked through every mover for every tile - millions of checks on a
    #  big route, 11-24; the same tiles come out, in the same order, so the same rng picks the same one)
    taken = set(floor.exits) | set(floor.items) | set(floor.tm_spots)
    for m in floor.movers:
        k = getattr(m, "size", 1)
        taken.update((m.x + dx, m.y + dy) for dx in range(k) for dy in range(k))
    avoid = set(avoid)
    if "_free_base" in floor.__dict__ and not room and far_from is None and not prefer_grass:
        return _free_fast(floor, rng, taken | avoid)
    if room:
        ok = [t for t in room.tiles() if t not in taken and t not in avoid and t != floor.start and floor.walkable(*t)]
    elif floor.__dict__.get("_free_base") and far_from is not None and not prefer_grass and len(floor.__dict__["_free_base"][0]) > 4000:
        return _far_fast(floor, rng, taken | avoid, far_from, min_dist)
    elif floor.__dict__.get("_free_base"):   # (the list made once: the same tiles in the same order)
        st = floor.start
        _tl = floor.tiles
        ok = [t for t in floor.__dict__["_free_base"][0] if t not in taken and t not in avoid and t != st
              and _tl[t[1]][t[0]] not in (WALL, WATER)]
    else:   # (12-18: the grid read row by row - floor.walkable's own test, the same tiles in the same order; a whole Paldea
        bad, st = (WALL, WATER), floor.start   #  area asked walkable() a million times, 0.7 s each time you came in)
        ok = [(x, y) for y, row in enumerate(floor.tiles[:floor.h]) for x, c in enumerate(row[:floor.w])
              if c not in bad and (x, y) not in taken and (x, y) not in avoid and (x, y) != st]
    if far_from is not None:
        ok = [t for t in ok if abs(t[0] - far_from[0]) + abs(t[1] - far_from[1]) >= min_dist]
    if prefer_grass:
        grass = [t for t in ok if floor.tile(*t) == GRASS]
        if grass and rng.random() < 0.75:
            ok = grass
    return rng.choice(ok) if ok else None


OWED_FIRST, OWED_EVERY = 45, 15   # (frames)
WILD_LATER = False   # (12-18, "cut pauses": set over a seamless step - a floor's wild Pokemon come one a frame after, not at once)
_PARSED = {}   # (a drawn floor's text read once: its plan's sig -> (Floor, exits) - 12-18, Jordan "cut pauses": a route
PARSED_KEEP = 24   #  read again on every step in took 0.1 s on Galar's Wild Area; worked out ahead by the seamless world)
_SIGS = {}     # (id(plan) -> (plan, sig): the plan held so its id isn't reused)
_BASES = {}    # ((sig, floor) -> free_base, worked out ahead)
_BASE_NP = {}  # (id(a free_base list) -> (it, xs, ys): _far_fast)
_FIGS = {}     # (a route's person's spot on a drawn floor, by everything it was picked from)
_REACH = {}    # ((sig, floor, ways out) -> the tiles walked to from the ways in: Run.enter_floor's loot reach)
_KEEP_LOCK = __import__("threading").Lock()   # (the seamless world reads ahead on a worker thread)


def _keep(d, k, v):
    with _KEEP_LOCK:
        while len(d) >= PARSED_KEEP:
            d.pop(next(iter(d)))
        d[k] = v


def plan_sig(recipe, index):
    """What makes a drawn floor's text: its rows, legends and style (copies of a recipe share it)."""
    plan = recipe["layout"][index]
    got = _SIGS.get(id(plan))
    if got is not None and got[0] is plan:
        return got[1]
    sig = hash((tuple(plan["map"]), repr(recipe.get("legend")), repr(plan.get("legend")), recipe.get("style", "building")))
    with _KEEP_LOCK:
        if len(_SIGS) > 400:
            _SIGS.clear()
        _SIGS[id(plan)] = (plan, sig)
    return sig


def clone_floor(f):
    """A floor read from text, copied for its own use: the tiles row by row, every container its own (a drawn floor's own
    marks and queues are popped and changed as it's walked)."""
    out = Floor.__new__(Floor)
    for k, v in f.__dict__.items():
        if k == "tiles":
            v = [r[:] for r in v]
        elif isinstance(v, Decor):
            d = Decor.__new__(Decor)
            dict.update(d, v)
            d.__dict__["marked_keys"] = set(v._m())
            v = d
        elif isinstance(v, dict):
            v = {kk: (list(x) if isinstance(x, list) else x) for kk, x in v.items()}
        elif isinstance(v, (list, set)):
            v = type(v)(v)
        out.__dict__[k] = v
    return out


def parse_floor(recipe, index):
    """(Floor, exits) of a drawn floor's text, read once and kept (PARSED_KEEP of them): copies to use."""
    sig = (plan_sig(recipe, index), index)
    got = _PARSED.get(sig)
    if got is None:
        got = _read_floor(recipe, index)
        _keep(_PARSED, sig, got)
    return clone_floor(got[0]), dict(got[1])


def free_base(floor):
    """(every tile not wall or water, row by row; tile -> its place): _free_fast's list (worked out ahead for a drawn
    floor by the seamless world - _BASES)."""
    bad = (WALL, WATER)
    base = [(x, y) for y, row in enumerate(floor.tiles[:floor.h]) for x, c in enumerate(row[:floor.w]) if c not in bad]
    return base, {t: i for i, t in enumerate(base)}


def base_ahead(recipe, index):
    """free_base of a drawn floor's text, kept for when it's walked into (the seamless world's worker thread)."""
    key = (plan_sig(recipe, index), index)
    if key not in _BASES:
        f, _ex = parse_floor(recipe, index)
        _keep(_BASES, key, free_base(f))


def _far_fast(floor, rng, out, far_from, min_dist):
    """_free_tile's pick at least min_dist from far_from on a big floor, from its open tiles listed once (numpy: the same list,
    the same rng draw, the same tile - 12-18, Jordan "cut pauses": each of a route's people read 80,000 tiles on the step in)."""
    import numpy as np
    base, at = floor.__dict__["_free_base"]
    arr = _BASE_NP.get(id(base))
    if arr is None or arr[0] is not base:
        xy = np.array(base, "i4").reshape(-1, 2)
        arr = _BASE_NP[id(base)] = (base, xy[:, 0], xy[:, 1])
        while len(_BASE_NP) > 32:
            _BASE_NP.pop(next(iter(_BASE_NP)))
    _b, bx, by = arr
    valid = floor.__dict__.get("_free_valid")
    if valid is None:   # (the floor as it is now: a list made ahead may have tiles built over since)
        t = np.array([row[:floor.w] for row in floor.tiles[:floor.h]], "i1")
        valid = floor.__dict__["_free_valid"] = (t[by, bx] != WALL) & (t[by, bx] != WATER)
    mask = valid & (np.abs(bx - far_from[0]) + np.abs(by - far_from[1]) >= min_dist)
    for t in set(out) | {floor.start}:
        i = at.get(t)
        if i is not None:
            mask[i] = False
    ok = np.flatnonzero(mask)
    return base[int(rng.choice(ok))] if len(ok) else None


def _free_fast(floor, rng, out):
    """_free_tile's pick with no room, distance or grass asked: the same tile for the same rng, from the floor's open tiles
    listed once (floor._free_base, while Run.enter_floor places loot - 12-18, Jordan "cut pauses": up to 24 tries an item,
    each reading all 80,000 tiles of Galar's Wild Area)."""
    got = floor.__dict__.get("_free_base")
    if got is None:
        got = floor.__dict__["_free_base"] = free_base(floor)
    base, at = got
    gone = sorted(at[t] for t in set(out) | {floor.start} if t in at)
    n = len(base) - len(gone)
    if n <= 0:
        return None
    j = rng.choice(range(n))   # (as rng.choice(ok): the same draw)
    for e in gone:
        if e <= j:
            j += 1
        else:
            break
    x, y = base[j]
    if floor.tiles[y][x] in (WALL, WATER):   # (a list made ahead, the floor built on since: made again from it as it is)
        floor.__dict__["_free_base"] = free_base(floor)
        floor.__dict__.pop("_free_valid", None)
        return _free_fast(floor, rng, out)
    return base[j]


def drawn_floor(recipe, index, entrance=None, figures=()):
    """A floor drawn in text (recipe "layout": [{"map": [rows], "legend": {...}}, ...])."""
    floor, exits = parse_floor(recipe, index)
    h, w = floor.h, floor.w
    return _drawn_floor_on(recipe, index, floor, exits, w, h, entrance, figures)


def _read_floor(recipe, index):
    plan = recipe["layout"][index]
    rows = plan["map"]
    legend = dict(recipe.get("legend") or {}, **(plan.get("legend") or {}))
    h, w = len(rows), max(len(r) for r in rows)
    floor = Floor(w, h, recipe.get("style", "building"))
    floor.rooms = [Room(1, 1, max(1, w - 2), max(1, h - 2))]
    exits = {}
    for y, row in enumerate(rows):
        for x, c in enumerate(row.ljust(w, "#")):
            what = legend.get(c) or {}
            floor.tiles[y][x] = {"#": WALL, ",": GRASS, "~": WATER, "o": SURF}.get(
                c, WALL if what.get("decor") else SURF if what.get("surf") else FLOOR)
            if c == "@":
                floor.start = (x, y)
            if c == "%":
                floor.ice.add((x, y))
            if what.get("current"):
                floor.current[(x, y)] = tuple(what["current"])
            if what.get("deep"):
                floor.deep.add((x, y))
            if what.get("bridge"):
                floor.bridge[(x, y)] = tuple(what["bridge"])
            if what.get("exit"):
                exits[(x, y)] = what["exit"]
            if what.get("decor"):
                floor.decor[(x, y)] = what["decor"]
            for fig in (what["figure"] if isinstance(what.get("figure"), list) else [what["figure"]] if what.get("figure") else []):
                if fig not in floor.spots:   # (a list: several people for one spot, one at a time: Route 20's Hiker Jerome)
                    floor.spots[fig] = (x, y)
                floor.__dict__.setdefault("spot_queue", {}).setdefault(fig, []).append((x, y))   # (several trainers of one name: each its own spot, in reading order)
            for _w in what.get("who") or ():
                floor.__dict__.setdefault("spot_who", []).append((_w, (x, y)))
    if floor.start == (1, 1) and not floor.walkable(1, 1):
        floor._middle = _middle(floor, exits)
    return floor, exits


def _middle(floor, exits):
    """A map with no "@": its middle, on open ground."""
    w, h = floor.w, floor.h
    cx, cy = w // 2, h // 2
    return min(((x, y) for y in range(h) for x in range(w) if floor.walkable(x, y) and (x, y) not in exits),
               key=lambda t: abs(t[0] - cx) + abs(t[1] - cy), default=(1, 1))


def _drawn_floor_on(recipe, index, floor, exits, w, h, entrance=None, figures=()):
    plan = recipe["layout"][index]
    _fb = _BASES.get((plan_sig(recipe, index), index))
    if _fb is not None and "_free_base" not in floor.__dict__:   # (its open tiles listed ahead: the figures placed below)
        floor.__dict__["_free_base"] = _fb
    for t in map(tuple, plan.get("exit_order") or ()):  # (several mouths to one place that pair up out of reading order: these come last, in this order: Mt. Mortar's four)
        if t in exits:
            exits[t] = exits.pop(t)
    floor.exits.update(exits)
    if entrance:  # you come in beside the way you came
        doors = [t for t, target in exits.items() if target == entrance]  # (several the same way: the matching one)
        global ENTRANCE_INDEX, ENTRANCE_COUNT
        at = ENTRANCE_INDEX
        global ENTRANCE_SPREAD
        spread, ENTRANCE_SPREAD = ENTRANCE_SPREAD, False
        if (ENTRANCE_COUNT > 2 and len(doors) > 2 and ENTRANCE_COUNT != len(doors)) or (spread and ENTRANCE_COUNT > 1 and len(doors) > ENTRANCE_COUNT):
            # (two long edges of different lengths, rocks taken out of each: the same way along, not the same count in)
            at = round(ENTRANCE_INDEX * (len(doors) - 1) / (ENTRANCE_COUNT - 1))
        door = doors[min(at, len(doors) - 1)] if doors else None
        ENTRANCE_INDEX = ENTRANCE_COUNT = 0

        def inward(d):  # (a way in on the map's edge: the tile straight in from it, if you can stand there)
            step = (1, 0) if d[0] == 0 else (-1, 0) if d[0] == w - 1 else (0, 1) if d[1] == 0 else (0, -1) if d[1] == h - 1 else None
            t = (d[0] + step[0], d[1] + step[1]) if step else None
            return t if t and floor.walkable(*t) and t not in exits else None

        def beside(d):   # (a door inside the map: its sides in beside_order - never into a small dead-end nook while
            #  open ground lies on another side: Hisui's door-landing card, 12-06 - Jagged Pass into Magma Hideout, Route 214's
            #  Maniac Tunnel, Alola's Route 9 into Diglett's Tunnel came out in a one-tile nook north of the door)
            return next(((d[0] + dx, d[1] + dy) for dx, dy in beside_order(floor, d)
                         if (d[0] + dx, d[1] + dy) not in exits), None)
        if door:
            on_edge = door[0] in (0, w - 1) or door[1] in (0, h - 1)
            if on_edge and len(doors) > 1 and not inward(door):
                # (that tile of the edge has rock straight in from it: come in by the nearest tile that's open,
                # never sideways into a pocket walled off by the edge itself: Route 124 from Lilycove)
                door = min((d for d in doors if inward(d)), key=lambda d: abs(d[0] - door[0]) + abs(d[1] - door[1]), default=door)
            if not (inward(door) or beside(door)):
                door = min((d for d in doors if beside(d)), key=lambda d: abs(d[0] - door[0]) + abs(d[1] - door[1]), default=door)
            floor.start = inward(door) or beside(door) or floor.start
    if floor.start == (1, 1) and not floor.walkable(1, 1):  # (no "@": a real map's middle, on open ground - worked out
        mid = floor.__dict__.pop("_middle", None)              #  once with the text: _read_floor)
        if mid is None:
            mid = _middle(floor, exits)
        floor.start = mid
    floor.__dict__.pop("_middle", None)
    _who = getattr(floor, "spot_who", None) or []
    for payload in figures:
        _key = payload.get("text") if isinstance(payload, dict) else payload
        spot = floor.spots.get(_key)
        if isinstance(payload, dict) and len({xy for w, xy in _who if w.get("text") == _key}) > 1:   # (several people of one
            _me = {k: v for k, v in payload.items() if k != "_floor"}   #  name - Verdant Cavern's two dens, two Poke Balls: each
            spot = next((xy for w, xy in _who if w == _me), spot)       #  on its own tile, not all on the first; Alola 12-01)
        if spot is None and (recipe.get("image") or recipe.get("art")):  # (the route's people: on open ground)
            name = payload.get("text") if isinstance(payload, dict) else str(payload)
            fk = (plan_sig(recipe, index), index, recipe.get("seed"), name, floor.start, frozenset(floor.exits),
                  frozenset(floor.items), frozenset(floor.tm_spots), tuple((m.x, m.y, getattr(m, "size", 1)) for m in floor.movers))
            if fk in _FIGS:   # (the same floor, the same people before: the same spot - worked out by the seamless world's
                spot = _FIGS[fk]   # worker as it made the floor ahead; 12-18, each took 15 ms on Galar's Wild Area)
            else:
                spot = _free_tile(floor, random.Random(f"{recipe.get('seed')}:{name}"), far_from=floor.start, min_dist=4)
                with _KEEP_LOCK:
                    if len(_FIGS) > 4000:
                        _FIGS.clear()
                    _FIGS[fk] = spot
        if spot:
            floor.movers.append(Mover("figure", spot[0], spot[1], payload))
    floor.seen = set()
    return floor


def _edge_gate(floor, side):
    """An opening in the floor's east or west edge, a path to it from the nearest room: its tile."""
    room = (max if side == "east" else min)(floor.rooms, key=lambda r: r.center[0])
    cx, cy = room.center
    xs = range(cx, floor.w) if side == "east" else range(cx, -1, -1)
    for x in xs:
        if floor.tiles[cy][x] == WALL or floor.tiles[cy][x] == WATER:
            floor.tiles[cy][x] = FLOOR
    return (floor.w - 1, cy) if side == "east" else (0, cy)


def build_floor(rng, recipe, index, entrance=None, forwards=(), last=True, figures=(), here=None):
    """One floor of an area. entrance: the area you came from (its exit is beside you). forwards: the
    other ways out (in the rooms farthest from you); a floor before the last has STAIRS there too, and
    a floor after the first STAIRS_UP beside you. here: (entrance, forwards) for this floor alone, where
    the area's ways out are on different floors (a building's floors). figures: payloads of the story
    figures standing on this floor (in the far rooms, after the ways out)."""
    w, h = recipe.get("size", (44, 30))
    style = recipe.get("style", "field")
    ponds = int(recipe.get("ponds", 0) or 0)
    floor = arena(rng, w, h, style) if recipe.get("arena") else generate(rng, w, h, style, ponds)
    for _ in range(20 if not recipe.get("arena") else 0):  # at least two rooms: a start and somewhere to head for
        if len(floor.rooms) >= 2:
            break
        floor = generate(rng, w, h, style, ponds)
    start_room = rng.choice(floor.rooms)
    floor.start = start_room.center
    dist = distances(floor, floor.start)
    if here is not None:
        entrance, forwards = here
    elif index:
        entrance = None
    open_ = bool(recipe.get("open"))
    if open_ and index > 0:  # the way back: an opening in the west edge (you come in beside it)
        gate = _edge_gate(floor, "west")
        floor.exits[gate] = STAIRS_UP
        floor.start = (gate[0] + 1, gate[1])
    beside = [STAIRS_UP] if index > 0 and not open_ and not recipe.get("no_return") else []  # ("no_return": no way back down, as in a Mystery Dungeon)
    if entrance:
        beside.append(entrance)
    for target in beside:
        spot = _free_tile(floor, rng, start_room, far_from=floor.start, min_dist=1)
        floor.exits[spot or floor.start] = target
    # the rooms farthest from the start hold the way on, then the figures
    rooms = sorted((r for r in floor.rooms if r is not start_room),
                   key=lambda r: -dist.get(r.center, 0)) or [start_room]
    targets = ([] if not last and here is None else list(forwards)) + ([] if last or open_ else [STAIRS])
    if open_ and not last:  # the way on: an opening in the east edge
        floor.exits[_edge_gate(floor, "east")] = STAIRS
    for i, target in enumerate(targets):
        spot = _free_tile(floor, rng, rooms[i % len(rooms)])
        if spot:
            floor.exits[spot] = target
    for j, payload in enumerate(figures):
        spot = _free_tile(floor, rng, rooms[(len(targets) + j) % len(rooms)])
        if spot is None:
            spot = _free_tile(floor, rng, far_from=floor.start, min_dist=4)
        if spot:
            floor.movers.append(Mover("figure", spot[0], spot[1], payload))
    floor.seen = set()
    return floor


# ---------------------------------------------------------------- loot and TMs
def weighted(rng, table):
    keys = [k for k, wt in table.items() if wt > 0]
    return rng.choices(keys, weights=[table[k] for k in keys])[0] if keys else None


def roll_loot(rng, loot):
    """The loose items on one floor: loot = {"per_floor": [lo, hi], "items": {item: weight}}."""
    lo, hi = (loot.get("per_floor") or [2, 4])[:2]
    table = loot.get("items") or {}
    if not table:
        return []
    return [weighted(rng, table) for _ in range(rng.randint(lo, hi))]


def pick_tm(seed, spot_id, tm_table, owned, badges):
    """The TM at a fixed spot: picked from this save's seed (so reloading can't change it), among the
    TMs not owned yet, up to one tier above the region's badges. None if every TM is owned."""
    rng = random.Random(f"{seed}:{spot_id}")
    cap = min(8, badges + 1)
    pool = sorted(k for k, d in tm_table.items() if k not in owned and d.get("tier", 8) <= cap and not d.get("gift"))
    if not pool:
        pool = sorted(k for k, d in tm_table.items() if k not in owned and not d.get("gift"))  # (story gifts: only ever given)
    return rng.choice(pool) if pool else None


# ---------------------------------------------------------------- a walk through an area
NOOK = 8   # (tiles: a side of a passage this small, with no other way out of it, is a dead end - beside_order)


def beside_order(floor, spot):
    """The sides of a passage you come out on, in the order tried: north, east, south, west, but a dead-end nook - at most
    NOOK tiles whose only way on is back through the passage - after the open sides, the bigger nook first (Mt. Silver
    2F's mouth at (38,20) has one to its north: you come out on the side the path goes on from, as in SoulSilver; 11-22.
    12-06, Hisui's door-landing card: a nook of a few tiles too - Cerulean Cave 2F's ladder at (5,6), Magma Hideout's
    passage at (20,21) set you in a 3-tile corner you could only leave by going back; every region's 2013 passage landings
    and 1950 inner doors scanned, only such nooks changed). Run._beside, core's doors and the guide's search use it."""
    def nook(t):   # (its size if it's a dead end: walked from t without the passage, no way out and at most NOOK tiles)
        seen, todo = {t}, [t]
        while todo:
            x, y = todo.pop()
            for ex, ey in DIRS:
                n = (x + ex, y + ey)
                if n == spot or n in seen or not floor.walkable(*n):
                    continue
                if n in floor.exits:
                    return 0
                seen.add(n)
                todo.append(n)
                if len(seen) > NOOK:
                    return 0
        return len(seen)
    sides = [d for d in DIRS if floor.walkable(spot[0] + d[0], spot[1] + d[1])]
    size = {d: nook((spot[0] + d[0], spot[1] + d[1])) for d in sides}
    return [d for d in sides if not size[d]] + sorted((d for d in sides if size[d]), key=lambda d: -size[d])


class Run:
    """You walking through one area. make_wild(rng) -> a payload for a new wild Pokemon (the
    screen's own object); trainers: [(index, payload)] still to beat; spots: TM spot ids not taken."""

    SIGHT = 6           # how far a wild Pokemon notices you
    TRAINER_SIGHT = 4   # how far a trainer looks ahead
    RESPAWN_TURNS = 12  # a new wild Pokemon wanders in this often, up to the floor's usual number
    RESPAWN_FAR = 14    # tiles: never near you (or a friend, in co-op: "others")
    others = ()

    def __init__(self, recipe, rng=None, entrance=None, forwards=(), make_wild=None, trainers=(),
                 loot_for=None, tm_spots=(), figures=(), floor_of=None, exits_by_floor=None, start_floor=0):
        """figures: [(floor, payload)] story figures; floor_of(trainer payload) -> its floor (or None: the
        trainers are spread over the floors); exits_by_floor {floor: (entrance, [forwards])} where the ways
        out are on different floors; start_floor: the floor you arrive on."""
        self.recipe = recipe
        self.rng = rng or random.Random()
        self.n_floors = max(1, int(recipe.get("floors", 1)))
        if recipe.get("layout"):   # (a drawn map has only the floors it draws: Mirage Island, Route 130's Mirage-day map, counted more; 11-24)
            self.n_floors = min(self.n_floors, len(recipe["layout"])) or 1
        self.entrance, self.forwards = entrance, list(forwards)
        self.make_wild = make_wild or (lambda rng: None)
        try:  # make_wild(rng, spot): it's told where the Pokemon will stand (which area of a wide floor)
            self._wild_at = len(inspect.signature(self.make_wild).parameters) >= 2
        except (TypeError, ValueError):
            self._wild_at = False
        self.loot_for = loot_for or (lambda rng: [])
        self.trainers = list(trainers)
        self.tm_spots = list(tm_spots)
        self.figures = list(figures)
        self.floor_of = floor_of or (lambda payload: None)
        self.exits_by_floor = exits_by_floor
        self.floors = []
        self.index = -1
        self.turn = 0
        self.player = (0, 0)
        self.fog = recipe.get("fog", True)
        while len(self.floors) <= start_floor:  # (the floors below the one you start on are made first)
            self.enter_floor(len(self.floors))

    @property
    def floor(self):
        return self.floors[self.index]

    @property
    def fog(self):
        """Fog on this floor: the place's fog, only on its "fog_floors" when the recipe lists them (Platinum's Lost Tower:
        3F-5F, the zones whose weather is fog; 11-23)."""
        ff = (self.recipe or {}).get("fog_floors")
        return self._fog and (ff is None or self.index in ff)

    @staticmethod
    def _lit_room(f, room):
        """The room that lights up whole as you stand in it - none when it is the whole map (a drawn map is one room:
        its fog, a dark cave's or the Lost Tower's, would show nothing; 11-24)."""
        if room is None or (room.w >= f.w - 2 and room.h >= f.h - 2):
            return None
        return room

    def _clear(self, x, y):
        """Out of the fog's box (recipe "fog_box": [[x0, y0, x1, y1], ...], the fog on part of a map only: Platinum's
        Route 210, whose north half R210B is foggy; 11-24): always seen."""
        boxes = (self.recipe or {}).get("fog_box")
        return bool(boxes) and not any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for b in boxes)

    @fog.setter
    def fog(self, on):
        self._fog = on

    @staticmethod
    def _ladder(floor, kind, nth=0):
        """The nth STAIRS (or STAIRS_UP) tile of a floor in reading order (else the first): ladders pair up
        between floors in order (Jordan, 11-07: Cerulean Cave's 1F ladders each lead to their own part of 2F)."""
        tiles = sorted((t for t, target in floor.exits.items() if target == kind), key=lambda t: (t[1], t[0]))
        return (tiles[nth] if nth < len(tiles) else tiles[0]) if tiles else None

    def _nth_here(self, kind):
        """Which of this floor's STAIRS (or STAIRS_UP) you're standing on, in reading order (0 if none)."""
        tiles = sorted((t for t, target in self.floor.exits.items() if target == kind), key=lambda t: (t[1], t[0]))
        return tiles.index(self.player) if self.player in tiles else 0

    def enter_floor(self, index, arrive=None, nth=0):
        """Go to a floor: one made before is as you left it (arrive: beside its STAIRS or STAIRS_UP, the nth)."""
        global CURRENT_FLOOR
        CURRENT_FLOOR = index
        self.deck = True
        if index < len(self.floors):
            self.index = index
            floor = self.floors[index]
            spot = self._ladder(floor, arrive, nth) if arrive else None
            self.player = self._beside(floor, spot) if spot else floor.start
            self.reveal()
            return
        last = index == self.n_floors - 1
        here = None
        if self.exits_by_floor is not None:
            here = self.exits_by_floor.get(index, (None, []))
        figures = [p for i, p in self.figures if i == index]
        # a fixed place: its floors (and where its trainers stand) from its own seed, the same every visit
        fixed = random.Random(f"{self.recipe.get('seed', '')}:{index}") if self.recipe.get("fixed") else None
        if self.recipe.get("layout"):  # (the way you came in may be on any of its floors: Mt. Moon's last)
            floor = drawn_floor(self.recipe, index, self.entrance, figures)
        else:
            floor = build_floor(fixed or self.rng, self.recipe, index, self.entrance, self.forwards, last, figures, here)
        self.floors.append(floor)
        self.index = index
        self.player = floor.start
        if arrive and self.recipe.get("layout"):  # (down a ladder: beside the one back up, the nth)
            spot = self._ladder(floor, arrive, nth)
            if spot:
                self.player = floor.start = self._beside(floor, spot)
        start_room = floor.room_at(*floor.start)
        # trainers on their floor (each keeps its index in the area's trainer list), else spread over them
        spread = [t for t in self.trainers if self.floor_of(t[1]) is None]
        mine = [t for t in self.trainers if self.floor_of(t[1]) == index] + \
            [t for i, t in enumerate(spread) if i % self.n_floors == index]
        place = fixed or self.rng
        for idx, payload in mine:
            _q = floor.__dict__.get("spot_queue", {})
            _k = next((k for k in (f"trainer:{payload.get('spot_name')}", f"trainer:{payload.get('name')}") if _q.get(k)), None) if isinstance(payload, dict) else None
            own = _q[_k].pop(0) if _k else ((floor.spots.get(f"trainer:{payload.get('spot_name')}") or floor.spots.get(f"trainer:{payload.get('name')}"))                 if isinstance(payload, dict) else None)  # (spot_name first: a villain renamed for the version keeps its own spot, even with others now named alike)
            spot = own
            if not own:  # (anywhere, but somewhere you can walk to from the way in: never across water you can't cross yet)
                afoot = on_foot(floor, floor.start) if self.recipe.get("layout") else None
                for _try in range(24 if afoot else 1):
                    spot = _free_tile(floor, place, avoid=start_room.tiles() if start_room and not self.recipe.get("layout") else (),
                                      far_from=floor.start, min_dist=8 if not self.recipe.get("layout") else 3)
                    if not afoot or spot in afoot:
                        break
            if spot and own:  # (its own spot: it looks across the way, a bridge's other lane: the Nugget Bridge)
                facing = next((d for d in ((1, 0), (-1, 0)) if floor.walkable(spot[0] + d[0], spot[1] + d[1])
                               and not floor.walkable(spot[0] - d[0], spot[1] - d[1])), (0, 1))
            elif spot:
                facing = place.choice([d for d in DIRS if floor.walkable(spot[0] + d[0], spot[1] + d[1])]
                                      or [(0, 1)])
            if spot:
                floor.movers.append(Mover("trainer", spot[0], spot[1], (idx, payload), facing))
        lo, hi = (self.recipe.get("wild") or [4, 6])[:2]
        indoors = self._indoors(index)  # (a room on a route map: nothing wild, nothing lying about. The Safari Zone's rest houses)
        if indoors and not (self.recipe.get("layout") or [])[index].get("wild_tables"):   # (unless the room has its own wild
            lo = hi = 0                                                                    #  Pokemon: Relic Castle's Baltoy rooms)
        _n = self.rng.randint(lo, hi)
        if WILD_LATER and self.recipe.get("layout"):   # (a seamless step: they wander in one a frame, out of sight - owed_wild)
            floor.__dict__["wild_owed"] = _n
            _n = 0
        for _ in range(_n):  # (a drawn map is one room: away from you is enough)
            self._spawn_wild(floor, None if self.recipe.get("layout") else start_room)
        if not (self.recipe.get("layout") and floor.exits):   # (12-18: only where it's used - a drawn floor's is below)
            reach = distances(floor, floor.start)  # (loot lands where you can walk to it from here: never out on the water)
        if self.recipe.get("layout") and floor.exits:
            # (a drawn floor: where you can walk from the side its ways in set you down, never through a pad. A floor made
            #  before you get there - the Journal's marker plans over every floor - starts at a corner that may be out past
            #  the walls: Relic Cave's inner cave, Citadark's Dome 2F; Orre R6 11-29)
            rk = (plan_sig(self.recipe, index), index, tuple(sorted(floor.exits)))
            reach = _REACH.get(rk)   # (the same text, the same ways out: the same reach - 12-18, kept)
            if reach is None:
                lands = [next(((e[0] + dx, e[1] + dy) for dx, dy in beside_order(floor, e) if floor.walkable(e[0] + dx, e[1] + dy)), None)
                         for e in floor.exits]
                reach = _walk_from_ways(floor, [t for t in lands if t])
                _keep(_REACH, rk, reach)
        _fb = _BASES.get((plan_sig(self.recipe, index), index)) if self.recipe.get("layout") else None
        floor.__dict__.pop("_free_valid", None)
        floor.__dict__["_free_base"] = _fb   # (the open tiles listed once for all
        #  the loot and TMs below - _free_tile; worked out ahead over a seamless edge: base_ahead)
        for item in ([] if indoors else self.loot_for(self.rng)):
            spot = next((s for s in (_free_tile(floor, self.rng) for _ in range(24)) if s in reach
                         and not any((s[0] + dx, s[1] + dy) in floor.exits for dx, dy in DIRS)), None)   # (never beside a ladder or pad: you'd come out on its wrong side, the Pokemon Tower's 5F; 11-17)
            if spot and item:
                floor.items[spot] = item
        for spot_id in [s for i, s in enumerate(self.tm_spots) if i % self.n_floors == index]:
            spot = _free_tile(floor, self.rng, far_from=floor.start, min_dist=6)
            if spot:
                floor.tm_spots[spot] = spot_id
        floor.__dict__.pop("_free_base", None)
        floor.__dict__.pop("_free_valid", None)
        self.reveal()

    def _indoors(self, index):
        """A drawn floor marked "indoors": a room (a house on a route, the Safari Zone's rest houses)."""
        lay = self.recipe.get("layout") or []
        return bool(index < len(lay) and isinstance(lay[index], dict) and lay[index].get("indoors"))

    def owed_wild(self):
        """Once a frame: a wild Pokemon owed to this floor since a seamless step (WILD_LATER) wanders in, away from you."""
        f = self.floor
        n = f.__dict__.get("wild_owed")
        if n:
            t = f.__dict__["wild_wait"] = f.__dict__.get("wild_wait", OWED_FIRST) - 1
            if t <= 0:   # (one every OWED_EVERY frames, the first a little after the step: not on top of the step's own work)
                f.wild_wait = OWED_EVERY
                f.wild_owed = n - 1
                self._spawn_wild(f, far=True)

    def _spawn_wild(self, floor, avoid_room=None, far=False, at=None):
        spot = at or _free_tile(floor, self.rng, avoid=avoid_room.tiles() if avoid_room else (), prefer_grass=True,
                          far_from=self.player if far else floor.start, min_dist=self.RESPAWN_FAR if far else 5)
        if spot is None:
            return None
        global CURRENT_TILE
        CURRENT_TILE = floor.tile(*spot)
        try:
            payload = self.make_wild(self.rng, spot) if self._wild_at else self.make_wild(self.rng)
        finally:
            CURRENT_TILE = None
        if payload is None:
            return None
        m = Mover("wild", spot[0], spot[1], payload)
        m.temper = self._temper(payload)
        floor.movers.append(m)
        return m

    lead_level = None   # (your lead's level, set by the map screen: wild ones above it chase more, ones well below are shyer)

    def _temper(self, payload):
        """Not every wild Pokemon comes for you (Jordan 11-24): about 4 in 10 chase, 4 wander, 2 keep away - one well above
        your lead's level more likely to chase, one well below it shyer."""
        chase, shy = 0.4, 0.2
        lv, lead = getattr(payload, "level", None), self.lead_level
        if isinstance(lv, (int, float)) and isinstance(lead, (int, float)):
            d = lv - lead
            chase = min(0.75, max(0.15, 0.4 + 0.05 * d))
            shy = min(0.45, max(0.05, 0.2 - 0.04 * d))
        r = self.rng.random()
        return "chase" if r < chase else "shy" if r < chase + shy else "wander"

    # ---- what you can see
    explore = False    # (a first visit: the map clears as you walk it; set by the map screen)
    EXPLORE_RADIUS = 7

    def reveal(self, radius=2):
        f, (px, py) = self.floor, self.player
        if self.explore:
            r = self.EXPLORE_RADIUS
            f.seen.update((x, y) for y in range(py - r, py + r + 1) for x in range(px - r, px + r + 1)
                          if f.inside(x, y) and (x - px) ** 2 + (y - py) ** 2 <= r * r + 1)
            return
        if not self.fog:  # the whole floor, at once
            if len(f.seen) < f.w * f.h:
                f.seen = {(x, y) for y in range(f.h) for x in range(f.w)}
            return
        if (self.recipe or {}).get("fog_box") and not getattr(f, "_clear_seen", False):   # (out of the fog's box: seen at once)
            f.seen |= {(x, y) for y in range(f.h) for x in range(f.w) if self._clear(x, y)}
            f._clear_seen = True
        for y in range(py - radius, py + radius + 1):
            for x in range(px - radius, px + radius + 1):
                if f.inside(x, y):
                    f.seen.add((x, y))
        room = self._lit_room(f, f.room_at(px, py))
        if room:  # a room lights up whole, with its edge
            for y in range(room.y - 1, room.y + room.h + 1):
                for x in range(room.x - 1, room.x + room.w + 1):
                    if f.inside(x, y):
                        f.seen.add((x, y))

    def reveal_at(self, px, py):
        """A friend's view clears the fog too."""
        f, r = self.floor, self.EXPLORE_RADIUS
        f.seen.update((x, y) for y in range(py - r, py + r + 1) for x in range(px - r, px + r + 1)
                      if f.inside(x, y) and (x - px) ** 2 + (y - py) ** 2 <= r * r + 1)

    def visible(self, x, y):
        """Can you see this tile right now (same room, or close by; anywhere, without fog)?"""
        if self.explore:
            return (x, y) in self.floor.seen
        if not self.fog or self._clear(x, y):
            return True
        px, py = self.player
        room = self._lit_room(self.floor, self.floor.room_at(px, py))
        if room and room.x - 1 <= x <= room.x + room.w and room.y - 1 <= y <= room.y + room.h:
            return True
        return abs(x - px) <= 2 and abs(y - py) <= 2

    deck = True  # on a log bridge: up on its deck (True), or passing underneath it (False)

    def made(self, index):
        """A floor, made if it wasn't yet, without going there (what lies under a Dive spot)."""
        global CURRENT_FLOOR
        at = (self.index, self.player, CURRENT_FLOOR, self.deck)
        while len(self.floors) <= index:
            self.enter_floor(len(self.floors))
        self.index, self.player, CURRENT_FLOOR, self.deck = at
        return self.floors[index]

    def jump_floor(self, index, spot):
        """Straight to a tile of another floor (Dive, and back up to the surface)."""
        global CURRENT_FLOOR
        self.made(index)
        self.index, self.player, CURRENT_FLOOR, self.deck = index, spot, index, True
        self.reveal()

    def _bridge_bars(self, here, to, dx, dy):
        """A log bridge has two levels: its deck, crossed along its length, and the floor under it, crossed
        along its width. You're on the one you stepped onto it by, and can't swap in the middle."""
        b = self.floor.bridge
        if here in b and to not in b:
            along = (abs(dx), abs(dy)) == b[here]
            return along != self.deck
        return False

    # ---- a turn
    def _art_char(self, x, y):
        """The drawn map's letter at (x, y) on this floor ("" for a made-up floor)."""
        art = self.recipe.get("art") or {}
        here = (art.get("floors") or [art])[self.index] if art.get("floors") and self.index < len(art["floors"]) else art
        rows = here.get("art") or []
        return rows[y][x] if 0 <= y < len(rows) and 0 <= x < len(rows[y]) else ""

    def step(self, dx, dy):
        """You try to step (dx, dy). Returns a list of events, in order:
        ("blocked",), ("bump", mover), ("moved",), ("item", key), ("tm", spot_id), ("exit", target),
        ("stairs",), ("stairs_up",), ("ambush", mover) (a wild Pokemon reached you), ("spotted", trainer)."""
        f = self.floor
        x, y = self.player[0] + dx, self.player[1] + dy
        if not f.walkable(x, y) or self._bridge_bars(self.player, (x, y), dx, dy):
            if self._art_char(x, y) == "m":   # (a counter: you talk to whoever stands behind it - the Radio Tower's quiz desk, a Center's nurse)
                behind = f.mover_at(x + dx, y + dy)
                if behind is not None and behind.kind == "figure":
                    return [("bump", behind)]
            return [("blocked",)]
        m = f.mover_at(x, y)
        if m is not None:
            return [("bump", m)]
        if (x, y) in f.bridge and self.player not in f.bridge:
            self.deck = (abs(dx), abs(dy)) == f.bridge[(x, y)]
        elif (x, y) not in f.bridge:
            self.deck = True
        self.player = (x, y)
        self.turn += 1
        self.reveal()
        events = [("moved",)]
        if (x, y) in f.items:
            events.append(("item", f.items.pop((x, y))))
        if (x, y) in f.tm_spots:
            events.append(("tm", f.tm_spots.pop((x, y))))
        if (x, y) in f.exits:
            target = f.exits[(x, y)]
            events.append(("stairs",) if target == STAIRS else ("stairs_up",) if target == STAIRS_UP
                          else ("warp", target) if str(target).startswith("WARP:") else ("exit", target))
            return events  # nothing else moves while you leave
        events += self.others_act()
        return events

    def wait(self):
        """Stay put for a turn (the others still move)."""
        self.turn += 1
        return self.others_act()

    def _beside(self, floor, spot):
        for dx, dy in beside_order(floor, spot):
            t = (spot[0] + dx, spot[1] + dy)
            if not floor.walkable(*t):
                continue
            m = floor.mover_at(*t)
            if m is not None and m.kind == "wild" and getattr(m, "size", 1) == 1 and t not in floor.exits and t not in floor.items and t not in floor.tm_spots:
                # (a wild Pokemon on the landing spot steps aside: you always come out on the same side of a passage, the one
                #  the Journal's marker plans for - Mt. Ember's Ruby Path, 11-17)
                aside = next(((t[0] + ex, t[1] + ey) for ex, ey in DIRS if floor.walkable(t[0] + ex, t[1] + ey)
                              and not floor.occupied(t[0] + ex, t[1] + ey) and (t[0] + ex, t[1] + ey) != spot), None)
                if aside is None:
                    floor.movers.remove(m)
                else:
                    m.x, m.y = aside
                return t
            if not floor.occupied(*t):
                return t
        return floor.start

    def warp(self, index, x, y, land=False):
        """Through a passage to any floor (a map's "links": Mt. Coronet's branching rooms): beside its far end; land:
        onto that very spot, when it's plain floor (falling through a hole: Mt. Pyre's)."""
        index = max(0, min(self.n_floors - 1, index))
        while len(self.floors) <= index:  # (floors are made in order: the ones on the way too)
            self.enter_floor(len(self.floors))
        self.enter_floor(index)
        floor = self.floors[index]
        for _ in range(len(floor.movers) if land else 0):
            # (every wild Pokemon on the landing spot steps aside: you always come down on the very spot, as in FireRed. It made
            #  Icefall Cave's thin-ice check land you a tile off now and then: the wild ones are placed at random; 11-18;
            #  two on the one spot, 11-23)
            m = floor.mover_at(x, y)
            if m is None or m.kind != "wild" or getattr(m, "size", 1) != 1:
                break
            aside = next(((x + dx, y + dy) for dx, dy in DIRS if floor.walkable(x + dx, y + dy)
                          and not floor.occupied(x + dx, y + dy)), None)
            if aside is None:
                floor.movers.remove(m)
            else:
                m.x, m.y = aside
        for spots in ((floor.items, floor.tm_spots) if land else ()):   # (and anything lying there - random loot, a TM - moves
            if (x, y) in spots:                                          #  aside too: Icefall Cave's thin-ice landing; Kanto 11-24)
                aside = next(((x + dx, y + dy) for dx, dy in DIRS if floor.walkable(x + dx, y + dy)
                              and not floor.occupied(x + dx, y + dy)), None)
                what = spots.pop((x, y))
                if aside is not None:
                    spots[aside] = what
        land = land and (x, y) not in floor.exits and floor.walkable(x, y) and not floor.occupied(x, y)   # (a plain spot, not a passage: a hole's landing)
        self.player = (x, y) if land else self._beside(floor, (x, y))
        self.reveal()

    def _ladders(self, index):
        """A floor's own ladder order, if its map gives one ("ladders": its STAIRS in reading order, each the
        number of the next floor's STAIRS_UP it leads to: Rock Tunnel's, whose ladders don't pair in order)."""
        floors = (self.recipe.get("art") or {}).get("floors") or []
        return floors[index].get("ladders") if 0 <= index < len(floors) else None

    def descend(self):
        """On to the next floor (STAIRS): beside its matching STAIRS_UP (the same place in reading order)."""
        nth, order = self._nth_here(STAIRS), self._ladders(self.index)
        self.enter_floor(self.index + 1, arrive=STAIRS_UP, nth=order[nth] if order and nth < len(order) else nth)

    def ascend(self):
        """Back to the floor before (STAIRS_UP): beside its matching STAIRS."""
        nth, order = self._nth_here(STAIRS_UP), self._ladders(self.index - 1)
        if order and nth in order:
            nth = order.index(nth)
        self.enter_floor(max(0, self.index - 1), arrive=STAIRS, nth=nth)

    def add_figure(self, index, payload):
        """A story figure that turns up later (a boss once its story step is done), on its floor."""
        if (index, payload) in self.figures:
            return
        self.figures.append((index, payload))
        if index < len(self.floors):
            f = self.floors[index]
            spot = f.spots.get(payload.get("text") if isinstance(payload, dict) else payload)
            if isinstance(payload, dict):   # (several people of one name: this one's own tile - Brooklet Hill's two Lanas, 12-01)
                _me = {k: v for k, v in payload.items() if k != "_floor"}
                spot = next((xy for w, xy in (getattr(f, "spot_who", None) or ()) if w == _me), spot)
            if spot is not None and f.occupied(*spot):   # (a wild Pokemon wandered onto its own spot: it moves, not the figure.
                wild = next((m for m in f.movers if m.kind == "wild" and (m.x, m.y) == tuple(spot)), None)   # Mt. Moon's fossils)
                if wild is not None:
                    f.movers.remove(wild)
                if tuple(spot) in f.items:   # (11-19: a dropped item lay on it - 1 visit in 20 the Helix Fossil went elsewhere)
                    to = _free_tile(f, self.rng)
                    item = f.items.pop(tuple(spot))
                    if to:
                        f.items[to] = item
                other = next((m for m in f.movers if m.kind not in ("figure", "wild") and (m.x, m.y) == tuple(spot)), None)
                to = _free_tile(f, self.rng) if other is not None else None
                if other is not None and to:
                    other.x, other.y = to
            if spot is None or f.occupied(*spot):
                spot = _free_tile(f, self.rng, far_from=f.start, min_dist=6) or _free_tile(f, self.rng)
            if spot:
                f.movers.append(Mover("figure", spot[0], spot[1], payload))

    def drop_figure(self, payload):
        """A figure whose story step is done (a beaten boss, a fossil taken) leaves every floor."""
        self.figures = [(i, p) for i, p in self.figures if p is not payload]
        for f in self.floors:
            f.movers = [m for m in f.movers if not (m.kind == "figure" and m.payload is payload)]

    def remove(self, mover):
        if mover in self.floor.movers:
            self.floor.movers.remove(mover)

    def others_act(self):
        f, events = self.floor, []
        px, py = self.player
        for m in list(f.movers):
            if m.kind in ("figure", "escort", "walkup"):   # (an escort only moves with its leader: src/world/escorts.py; a
                #  "walkup" one is walking up to you or running off: src/states/overworld/wild_walkup.py moves it)
                continue
            if m.kind == "trainer":
                if self._sees(m):
                    events.append(("spotted", m))
                    return events
                continue
            d = abs(m.x - px) + abs(m.y - py)
            temper = getattr(m, "temper", "chase")
            if temper == "shy" and d <= self.SIGHT and self.visible(m.x, m.y):   # (keeps away: the step that puts it furthest off)
                blocked = {(o.x, o.y) for o in f.movers if o is not m} | set(f.exits) | {(px, py)}
                best = max(((m.x + dx, m.y + dy) for dx, dy in DIRS if f.walkable(m.x + dx, m.y + dy) and (m.x + dx, m.y + dy) not in blocked),
                           key=lambda t: abs(t[0] - px) + abs(t[1] - py), default=None)
                if best and abs(best[0] - px) + abs(best[1] - py) > d:
                    m.x, m.y = best
                continue
            if temper != "chase":   # (wanders about, paying you no mind: walk into it to battle)
                if self.rng.random() < 0.5:
                    dx, dy = self.rng.choice(DIRS)
                    nx, ny = m.x + dx, m.y + dy
                    if f.walkable(nx, ny) and not f.occupied(nx, ny) and (nx, ny) != (px, py):
                        m.x, m.y = nx, ny
                continue
            if d == 1:  # beside you: it notices you and jumps in
                m.alert = True
            elif d <= self.SIGHT and (self.visible(m.x, m.y) or m.alert):
                m.alert = True
                blocked = {(o.x, o.y) for o in f.movers if o is not m} | set(f.exits)
                steps = path(f, (m.x, m.y), (px, py), blocked)
                if steps and steps[0] != (px, py):
                    m.x, m.y = steps[0]
            elif self.rng.random() < 0.5:
                dx, dy = self.rng.choice(DIRS)
                nx, ny = m.x + dx, m.y + dy
                if f.walkable(nx, ny) and not f.occupied(nx, ny) and (nx, ny) != (px, py):
                    m.x, m.y = nx, ny
            if m.alert and abs(m.x - px) + abs(m.y - py) == 1 and not any(e[0] == "ambush" for e in events):
                events.append(("ambush", m))
        _radio = getattr(self, "radio", None)   # (the Pokegear radio: the March brings more wild Pokemon, faster; the Lullaby fewer)
        _turns = max(1, self.RESPAWN_TURNS // 2) if _radio == "more" else self.RESPAWN_TURNS
        _ppe = getattr(self, "pp_encounter", 1.0) or 1.0   # (an Encounter Pass Power: Black 2's C-Gear, src/world/funfest.py, 12-13)
        _turns = max(1, int(round(_turns / _ppe)))
        if self.recipe.get("respawn", True) and self.turn % _turns == 0 and not self._indoors(self.index):  # (Hyperspace: none)
            most = (self.recipe.get("wild") or [4, 6])[-1]
            most = most + 2 if _radio == "more" else max(1, most // 2) if _radio == "fewer" else most
            most = max(1, int(round(most * min(_ppe, 1.5)))) if _ppe != 1.0 else most
            if sum(1 for m in f.movers if m.kind == "wild") < most:
                count = len(f.movers)
                self._spawn_wild(f, far=True)
                if len(f.movers) > count and any(abs(f.movers[-1].x - x) + abs(f.movers[-1].y - y) < self.RESPAWN_FAR for x, y in self.others):
                    f.movers.pop()
        return events

    def _sees(self, trainer):
        dx, dy = trainer.facing
        x, y = trainer.x, trainer.y
        for _ in range(self.TRAINER_SIGHT):
            x, y = x + dx, y + dy
            if not self.floor.walkable(x, y):
                return False
            if (x, y) == self.player:
                return True
            if self.floor.mover_at(x, y):
                return False
        return False

    def walk_toward(self, goal):
        """The next step (dx, dy) on the way to a tapped tile, or None."""
        f = self.floor
        # (around the other ways out: a walk to a far tile mustn't leave by a sign on the way)
        blocked = {(m.x, m.y) for m in f.movers} | set(f.exits)
        steps = path(f, self.player, goal, blocked)
        if not steps:
            return None
        nx, ny = steps[0]
        return nx - self.player[0], ny - self.player[1]
