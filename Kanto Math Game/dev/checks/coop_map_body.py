# The co-op guest's map (src/states/coop_world.py; 12-12, nothing checked it and Paldea's F10 changed its mini-map): a guest's
# screen, with a stand-in for the link to the host (no second device, no save), on an ordinary map and on Paldea's West
# Province, 815 tiles across. The mini-map fits its band, shows the ground and where everyone is, and the map itself opens.
#   bash dev/checks/run.sh coop_map
import types
import pygame
from src.coop import world as CW
from src.dungeon import art as A
from src.states.coop_world import CoopWorldState
from src.states.overworld.walk_town import custom
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


class Link:   # (the host at the other end: takes what the guest sends, says nothing)
    pid, name, lost = "me", "Guest", False

    def __getattr__(self, n):
        return lambda *a, **k: None


GROUND, EXIT, FRIEND, ME = (150, 190, 230), (250, 200, 60), (255, 170, 70), (255, 255, 255)
BIGGEST = 1.5e9   # (bytes: the host draws any bigger map a window at a time; a picture of 3 GB crashed pygame, 12-09)
asked = []        # (the size of every map picture asked for)
real = A.surface


def surface(art, kinds, tile, *a, **k):
    size = len(art) * len(art[0]) * tile * tile * 4
    asked.append(size)
    if size > BIGGEST:   # (never made here: it would take the machine's memory)
        raise MemoryError(f"a picture of {size / 1e9:.1f} GB")
    return real(art, kinds, tile, *a, **k)


def near(p, want, r=3):
    W, H = g.screen.get_size()
    return any(g.screen.get_at((x, y))[:3] == want for x in range(max(0, p[0] - r), min(W, p[0] + r + 1))
               for y in range(max(0, p[1] - r), min(H, p[1] + r + 1)))


w = CoopWorldState(g, Link(), types.SimpleNamespace(char=None))
g.current_state = w
A.surface = surface
for area, what in (("VIRIDIAN_CITY", "an ordinary map"), ("PALDEA_WEST_ONE_NORTH", "a very wide map")):
    grid = custom(g)[area]["art"]
    W, H = len(grid[0]), len(grid)
    print(f"{area}: {what}, {W} x {H} tiles")
    open_ = [(x, y) for y in range(H) for x in range(W) if A.walkable(grid, x, y) and grid[y][x] not in "ob"]
    host, friend, out = open_[len(open_) // 2], open_[len(open_) // 8], open_[-len(open_) // 8]
    asked.clear()
    try:
        w._on_host({"area": area, "floor": 0, "x": host[0], "y": host[1], "name": "Host", "f": [0, 1],
                    "others": [{"pid": "two", "name": "Friend", "at": [area, 0, friend[0], friend[1], 0, 1]}]})
        opened = None
    except (MemoryError, pygame.error) as e:
        opened = str(e)
    check(opened is None, f"the guest's map opens when the host is there {opened or ''}")
    if opened:   # (the mini-map all the same)
        w._arrive(*host)
    check(abs(w.player[0] - host[0]) + abs(w.player[1] - host[1]) <= 3, f"the guest stands beside the host {w.player} {host}")
    w._on_scene({"area": area, "floor": 0, "movers": [], "items": [], "tms": [], "boulders": [], "gates": [], "signs": [],
                 "exits": [[out[0], out[1], "Somewhere"]]})
    if not opened:
        try:
            w.draw()
            drew = None
        except (MemoryError, pygame.error) as e:
            drew = str(e)
        check(drew is None, f"the whole screen draws {drew or ''}")
        bare = [g.screen.get_at((x, y))[:3] == (10, 14, 24) for x in range(300, g.screen.get_width() - 300, 16) for y in range(120, g.screen.get_height() - 200, 16)]
        check(sum(bare) < len(bare) / 10, f"...with the map's ground on it ({sum(bare)} of {len(bare)} spots bare)")
    g.screen.fill((0, 0, 0))
    w._draw_minimap(g.screen)
    mm, s = w._minimap_rect(), w._mini_scale()
    top, rw, rh = w._mini_room()
    check(mm.w <= rw and mm.h <= rh and mm.top == top, f"the mini-map stays in its band: {mm.size} in {(rw, rh)}, {s:.2f} pixels a tile")
    check(mm.w >= min(rw, rh) // 4 and (s >= 1 or max(mm.w / rw, mm.h / rh) > .9), "...and is big enough to read")
    at = lambda t: (int(mm.x + 4 + t[0] * s + s // 2), int(mm.y + 4 + t[1] * s + s // 2))
    inside = [(x, y) for x in range(mm.x + 4, mm.right - 4) for y in range(mm.y + 4, mm.bottom - 4)]
    lit = sum(1 for p in inside if g.screen.get_at(p)[2] > 120)
    part, share = lit / len(inside), sum(A.walkable(grid, x, y) for y in range(H) for x in range(W)) / (W * H)
    check(abs(part - share) < .2, f"its ground is the map's: {part:.0%} lit, {share:.0%} of the map can be walked")
    check(near(at(w.player), ME), "you are on it, in white")
    check(near(at(friend), FRIEND), "another guest is on it, in orange")
    check(near(at(out), EXIT), "a way out is on it, in gold")
print("the host's own mini-map marks its guests on the same spot")
g.coop_host = types.SimpleNamespace(guests={1: {"cid": 1, "at": [w.area, 0, friend[0], friend[1]]}})
g.screen.fill((0, 0, 0))
CW.draw_friends_on_minimap(g, mm, w.area, 0)
check(near(at(friend), FRIEND, 1), "the friend's dot, at the mini-map's own scale")
print("a map drawn in squares looks as it would drawn whole; and a floor has its own look")
import time
from src.states import coop_world as CS


class Still(__import__("random").Random):   # (the ground's random detail held still, to compare pictures)
    def __init__(self, *a): super().__init__(1)
    def random(self): return .5
    def getrandbits(self, k): return 0


was_random, T = A.random, CS.TILE
for area in ("KALOS_ROUTE_17", "PALDEA_WEST_ONE_NORTH"):
    w._load(area, 0)
    G = w.grid
    check(len(G) * len(G[0]) > CS.BIG_TILES, f"{area} is one of them")
    ends = [(cx, cy) for cy in range(25, len(G) - 13, 16) for cx in range(20, len(G[0]) - 23, 16)]   # (screens with a seam down and across)
    spots = sorted(ends, key=lambda p: -len({(G[p[1] + j][p[0] + i]) for i in range(23) for j in range(13)}))[:4]   # (the most to see)
    A.random = types.SimpleNamespace(Random=Still)
    bad, seen = [], {}
    for cx, cy in spots:
        g.screen.fill((0, 0, 0))
        w._ground(g.screen, -cx * T, -cy * T)
        a, b = max(0, cx - 25), max(0, cy - 25)
        c, d = min(len(G[0]), cx + 48), min(len(G), cy + 38)
        r = dict(w._look[1])
        at = r["_picture"].get("at") or [0, 0]
        r["_picture"] = dict(r["_picture"], at=[at[0] + a, at[1] + b])
        whole = pygame.Surface(g.screen.get_size())
        whole.blit(real([row[a:c] for row in G[b:d]], w._look[0], T, r, w._look[2]), ((a - cx) * T, (b - cy) * T))
        for i in range(22):
            for j in range(12):   # (rock and water, which look at what is round them; grass, and what stands on it: its tufts fall where they like)
                r = (i * T, j * T, T, T)
                if G[cy + j][cx + i] in "co" and pygame.image.tobytes(whole.subsurface(r), "RGB") != pygame.image.tobytes(g.screen.subsurface(r), "RGB"):
                    bad.append((cx + i, cy + j, G[cy + j][cx + i]))
                seen[G[cy + j][cx + i]] = seen.get(G[cy + j][cx + i], 0) + 1
    A.random = was_random
    check(not bad, f"  - its busiest spots, across the squares' sides, are the same ({seen}) {len(bad)} {bad[:8]}")
asked.clear(); slow = 0
w._load("PALDEA_WEST_ONE_NORTH", 0)
for x in range(560, 660):   # (a walk of 100 tiles)
    t0 = time.time(); w._ground(g.screen, -x * T, -340 * T); slow = max(slow, time.time() - t0 if x > 560 else 0)
check(len(asked) <= 18 and len(w._squares) <= CS.SQUARES_KEPT, f"a walk of 100 tiles: {len(asked)} squares drawn, {len(w._squares)} kept ({slow * 1000:.0f} ms at most)")
first = g.screen.copy(); w._ground(g.screen, -600 * T, -340 * T); w._squares.clear(); w._ground(g.screen, -659 * T, -340 * T)
check(pygame.image.tobytes(first, "RGB") == pygame.image.tobytes(g.screen, "RGB"), "  - back again later: the same ground, its detail unchanged")
print("a fight on the map, watched by a guest")
from src.states.coop_watch import CoopWatchState
w._load("VIRIDIAN_CITY", 0)
seer = types.SimpleNamespace(back=w, view=None, view_key=None, feed={"map": {"area": "VIRIDIAN_CITY", "floor": 0, "spot": [5, 5], "mine": [5, 6], "focus": [300, 300]}})
check(CoopWatchState._map_view(seer) is not None, "the guest's own map is behind it")
w.floor = 1
check(CoopWatchState._map_view(seer) is None, "  - not on another floor")
maps = custom(g)
k, n = next((k, i) for k, m in maps.items() if isinstance(m, dict) for i, f in enumerate(m.get("floors") or []) if i and f.get("roofs") and f["roofs"] != m.get("roofs"))
w._load(k, n)
check(w._look[1] is maps[k]["floors"][n]["roofs"], f"{k}, floor {n}: the floor's own look, as the host sees it")
A.surface = real
print(f"##### {len(fails)} failures")
