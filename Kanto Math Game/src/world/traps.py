"""The Underground's traps, as Platinum's (pret/pokeplatinum: src/underground/traps.c, trap_prices.c, vendors.c,
comm_player_manager.c, include/underground/defs.h + menus.h). Sinnoh G7 part 4, 12-14.

Trap vendors (8, at vendors.c's spots) sell traps for spheres: each shows 5 things a day (menus.h SHOP_INVENTORY_SIZE);
the first is always the Digger Drill, which digs a Secret Base - left out with the bases (Jordan 12-13), so 4 traps.
Each price is a sphere colour and a size rolled in trap_prices.c's range; the Digger Drill's colour is random. You pay
with one sphere of that colour at least that big. Selling a trap back pays a sphere of its colour, half its size.
You carry up to 40 traps (MAX_TRAP_SLOTS) and set up to 16 (MAX_PLACED_TRAPS; a 17th pushes out the first), on the tile
in front of you - they're yours, so they never catch you; take them back up the same way.
Each day the game also buries traps in the tunnels (Traps_SpawnRandomTrap's 26 kinds; at most 64). How many a day, and
where, wasn't found in the decompilation: 24 a day on random tunnel tiles is ours. Stepping on one springs it once:
  move traps slide you 27 tiles that way, hurl traps 45 (CommPlayer_StartSlide), stopping at a wall;
  a hole holds you 8 steps, a pit 18 (movementsToEscape - 2: 10 and 20);
  reverse turns your steps round, confuse sends them any way, for 30 steps (SetPlayerAlteredMovement 30);
  smoke, rock, foam, leaf and ember hold you till you clear them - 5 taps; their big ones (big smoke, rockfall,
  bubble, flower, fire) 10 (our numbers for Platinum's wipe / tap / blow - the touch screen and microphone);
  an alert trap only shows its message."""
import datetime as _dt
import random as _rnd

CARRY, PLACED_MAX, SPAWN_A_DAY = 40, 16, 24
BAG, PLACED, SPRUNG = "ug_traps", "ug_placed_traps", "ug_sprung"
# trap_prices.c: (colour, min, max)
PRICES = {
    "MOVE_UP": ("BLUE", 3, 6), "MOVE_RIGHT": ("RED", 3, 6), "MOVE_DOWN": ("BLUE", 3, 6), "MOVE_LEFT": ("RED", 3, 6),
    "HURL_UP": ("BLUE", 12, 15), "HURL_RIGHT": ("RED", 12, 15), "HURL_DOWN": ("BLUE", 12, 15), "HURL_LEFT": ("RED", 12, 15),
    "HOLE": ("PRISM", 3, 6), "PIT": ("PRISM", 12, 15), "REVERSE": ("PALE", 10, 12), "CONFUSE": ("PALE", 10, 12),
    "SMOKE": ("RED", 5, 7), "BIG_SMOKE": ("RED", 12, 16), "ROCK": ("BLUE", 3, 6), "ROCKFALL": ("BLUE", 8, 15),
    "FOAM": ("BLUE", 5, 7), "BUBBLE": ("BLUE", 12, 16), "ALERT_1": ("PALE", 5, 9), "ALERT_2": ("PALE", 5, 9),
    "ALERT_3": ("PALE", 5, 9), "ALERT_4": ("PALE", 5, 9), "LEAF": ("GREEN", 15, 19), "FLOWER": ("GREEN", 30, 40),
    "EMBER": ("RED", 5, 9), "FIRE": ("RED", 20, 30),
}
NAMES = {"MOVE_UP": "Move Trap (up)", "MOVE_RIGHT": "Move Trap (right)", "MOVE_DOWN": "Move Trap (down)",
         "MOVE_LEFT": "Move Trap (left)", "HURL_UP": "Hurl Trap (up)", "HURL_RIGHT": "Hurl Trap (right)",
         "HURL_DOWN": "Hurl Trap (down)", "HURL_LEFT": "Hurl Trap (left)", "HOLE": "Hole Trap", "PIT": "Pit Trap",
         "REVERSE": "Reverse Trap", "CONFUSE": "Confuse Trap", "SMOKE": "Smoke Trap", "BIG_SMOKE": "Big Smoke Trap",
         "ROCK": "Rock Trap", "ROCKFALL": "Rockfall Trap", "FOAM": "Foam Trap", "BUBBLE": "Bubble Trap",
         "ALERT_1": "Alert Trap 1", "ALERT_2": "Alert Trap 2", "ALERT_3": "Alert Trap 3", "ALERT_4": "Alert Trap 4",
         "LEAF": "Leaf Trap", "FLOWER": "Flower Trap", "EMBER": "Ember Trap", "FIRE": "Fire Trap"}
KINDS = list(PRICES)   # (the 26 Traps_SpawnRandomTrap buries)
DIRS = {"UP": (0, -1), "RIGHT": (1, 0), "DOWN": (0, 1), "LEFT": (-1, 0)}
HOLD = {"HOLE": 8, "PIT": 18, "SMOKE": 5, "BIG_SMOKE": 10, "ROCK": 5, "ROCKFALL": 10, "FOAM": 5, "BUBBLE": 10,
        "LEAF": 5, "FLOWER": 10, "EMBER": 5, "FIRE": 10}
HELD = {"HOLE": "You're down a hole! Keep moving to climb out.", "PIT": "You're down a deep pit! Keep moving to climb out.",
        "SMOKE": "Smoke everywhere! Keep moving to wave it away.", "BIG_SMOKE": "Thick smoke everywhere! Keep moving to wave it away.",
        "ROCK": "A rock fell in front of you! Keep pushing to move it.", "ROCKFALL": "Rocks fell all around! Keep pushing to clear them.",
        "FOAM": "Foam all over! Keep moving to shake it off.", "BUBBLE": "Bubbles all over! Keep moving to pop them.",
        "LEAF": "Leaves everywhere! Keep moving to brush them off.", "FLOWER": "Flowers everywhere! Keep moving to brush them off.",
        "EMBER": "Embers! Keep moving to put them out.", "FIRE": "Fire! Keep moving to put it out."}
ALERTS = {"ALERT_1": "Hello!", "ALERT_2": "Goodbye!", "ALERT_3": "Let's go to the Union Room!", "ALERT_4": "Come here!"}
TRAP_VENDORS = [(232, 87), (328, 151), (232, 215), (232, 298), (279, 328), (279, 456), (183, 392), (279, 245)]


def _day():
    return _dt.date.today().toordinal()


def name(k):
    return NAMES.get(k, k.replace("_", " ").title())


def bag(story):
    b = story.story_flags.get(BAG)
    if not isinstance(b, list):
        b = story.story_flags[BAG] = []
    return b


def placed(story):
    p = story.story_flags.get(PLACED)
    if not isinstance(p, list):
        p = story.story_flags[PLACED] = []
    return p


# ---- the trap vendors
def stock(vendor, day=None):
    """A trap vendor's day: 4 different traps, each [kind, colour, size] (the Digger Drill's slot left out)."""
    rng = _rnd.Random(f"trapvendor:{day if day is not None else _day()}:{vendor}")
    out = []
    while len(out) < 4:
        k = rng.choice(KINDS)
        if k in [o[0] for o in out]:
            continue
        c, lo, hi = PRICES[k]
        out.append([k, c, rng.randrange(lo, hi)])
    return out


def payers(story, colour, size):
    """The spheres that would pay a price: (pouch index, [colour, size])."""
    from src.world import spheres
    return [(i, s) for i, s in enumerate(spheres.pouch(story)) if s[0] == colour and s[1] >= size]


def buy(story, kind, sphere_i):
    from src.world import spheres
    if len(bag(story)) >= CARRY:
        return ["Your trap case is full."]
    c, s = spheres.pouch(story).pop(sphere_i)
    bag(story).append(kind)
    return [f"You paid with a {spheres.name(c, s)} and got a {name(kind)}."]


def sell_price(kind):
    c, lo, hi = PRICES[kind]
    return c, max(1, (lo + hi) // 4)


def sell(story, i):
    from src.world import spheres
    kind = bag(story)[i]
    c, s = sell_price(kind)
    if not spheres.add(story, c, s):
        return ["Your sphere case is full."]
    bag(story).pop(i)
    return [f"You handed over the {name(kind)} and got a {spheres.name(c, s)}."]


# ---- setting your own
def set_trap(story, t, i):
    """Bury trap i of your case on tile t (the 17th pushes the first-set one out)."""
    from src.world import spheres
    key = f"{t[0]},{t[1]}"
    if key in spheres.buried(story) or any(p[0] == key for p in placed(story)):
        return ["Something's already buried there."]
    kind = bag(story).pop(i)
    p = placed(story)
    p.append([key, kind])
    if len(p) > PLACED_MAX:
        old = p.pop(0)
        bag(story).append(old[1]) if len(bag(story)) < CARRY else None
    return [f"You set a {name(kind)}."]


def take_back(story, t):
    key = f"{t[0]},{t[1]}"
    p = placed(story)
    for i, (k, kind) in enumerate(p):
        if k == key:
            if len(bag(story)) >= CARRY:
                return ["Your trap case is full."]
            p.pop(i)
            bag(story).append(kind)
            return [f"You took back your {name(kind)}."]
    return None


def mine_at(story, t):
    key = f"{t[0]},{t[1]}"
    return next((kind for k, kind in placed(story) if k == key), None)


# ---- the day's buried traps
_SPAWN = {}


def spawned(key, art, nets_ok, day=None):
    """The day's traps {(x, y): kind}: SPAWN_A_DAY on random tunnel tiles in the big networks (nets_ok(t) -> bool)."""
    d = day if day is not None else _day()
    ck = (key, d, id(art))
    if ck not in _SPAWN:
        rng = _rnd.Random(f"{key}@{d}:traps")
        floor = [(x, y) for y in range(0, len(art), 3) for x in range(0, len(art[y]), 3) if art[y][x] == "."]
        out = {}
        while floor and len(out) < SPAWN_A_DAY:
            t = floor.pop(rng.randrange(len(floor)))
            if nets_ok(t):
                out[t] = rng.choice(KINDS)
        _SPAWN.clear()
        _SPAWN[ck] = out
    return _SPAWN[ck]


def sprung(story):
    s = story.story_flags.get(SPRUNG)
    if not isinstance(s, dict) or s.get("day") != _day():
        s = story.story_flags[SPRUNG] = {"day": _day(), "at": []}
    return s["at"]


def spring(ds, kind):
    """A trap goes off under you: lines to say; a slide, a hold or altered steps set on the map (ds._ug_trap)."""
    if kind.startswith(("MOVE_", "HURL_")):
        d = DIRS[kind.split("_")[1]]
        n = 45 if kind.startswith("HURL") else 27
        x, y = ds.run.player
        went = 0
        while went < n and ds.run.floor.walkable(x + d[0], y + d[1]) and ds.run.floor.mover_at(x + d[0], y + d[1]) is None:
            x, y = x + d[0], y + d[1]
            went += 1
        ds.run.player = (x, y)
        ds.anim_from, ds.anim = ds.run.player, 0
        return [f"It was a {name(kind)}! You were " + ("hurled" if kind.startswith("HURL") else "pushed") + f" {went} steps along!"]
    if kind in ("REVERSE", "CONFUSE"):
        ds._ug_trap = [kind, 30]
        return [f"It was a {name(kind)}! " + ("Your steps are turned around!" if kind == "REVERSE" else "You're all muddled!")]
    if kind in HOLD:
        ds._ug_trap = [kind, HOLD[kind]]
        return [f"It was a {name(kind)}!", HELD[kind]]
    if kind in ALERTS:
        return [f"It was an {name(kind)}! A voice called out: \"{ALERTS[kind]}\""]
    return []


def intercept(ds, dx, dy):
    """Before a step, while a trap has you: None (the step is spent struggling) or the step to take."""
    tr = getattr(ds, "_ug_trap", None)
    if not tr:
        return dx, dy
    kind, n = tr
    tr[1] -= 1
    if tr[1] <= 0:
        ds._ug_trap = None
    if kind == "REVERSE":
        return -dx, -dy
    if kind == "CONFUSE":
        return _rnd.choice(list(DIRS.values()))
    ds.walk_goal = None
    ds.flash("You got free!" if tr[1] <= 0 else f"{HELD[kind].split('!')[0]}! ({tr[1]} more)", 60)
    return None


def dig_up(story, t):
    """Dig up one of the day's buried traps you've found (Bulbapedia: "dug up, like the Spheres, by pressing the A
    button"): into your case, unless it's full (then it stays buried)."""
    if len(bag(story)) >= CARRY:
        return None
    sprung(story).append([t[0], t[1]])
    return True
