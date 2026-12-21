"""Koraidon / Miraidon's abilities in Paldea, each from its own Titan's Herba Mystica (F11, 12-12; IGN's "How to Unlock
Koraidon and Miraidon's Abilities", from Jordan's saved pages; the ride itself comes with the Treasure Hunt, pd_ceremony):

    Dash        Klawf, the Stony Cliff Titan        pd_klawf        on its back (hold Shift out in the wild) half as fast again
    Swim        Bombirdier, the Open Sky Titan      pd_bombirdier   open water (hms.RIDE_FLAGS); in Kitakami from the start,
                                                                    as in The Teal Mask (hms.RIDE_PLACES)
    High Jump   Orthworm, the Lurking Steel Titan   pd_orthworm     up (and back down) a steep face JUMP high or less
    Glide       Great Tusk / Iron Treads            pd_tusk         off a steep face of any height, down to the ground below
    Climb       the False Dragon Titan              pd_ride_climb   every steep face, up and down (hms.RIDE_FLAGS)
    Fly         Amarys, after The Indigo Disk       pd_ride_fly     Space at whatever bars the way: over it to open ground

By hand all of that starts from its jump (12-20, src/world/paldea_jump.py); a tapped path, the guide's and a step() still cross
the faces by themselves, as here.

The steep faces are the maps' "/" lines, 1-3 tiles across; their heights: assets/data/paldea_rides.json
(dev/builders/paldea_rides.py), which also marks the drops you could not walk back from - no gliding off those before the
ride climbs. In the air (state._air) your feet and your height come from feet() / height() here, not from the ground under
you. How far up it jumps and how far it flies are our own numbers (Paldea's final-pass list)."""
import json
import math
import os

FLAGS = {"dash": "pd_klawf", "swim": "pd_bombirdier", "jump": "pd_orthworm", "glide": "pd_tusk", "climb": "pd_ride_climb",
         "fly": "pd_ride_fly"}
RIDE = "pd_ceremony"        # (the Treasure Hunt's send-off: it wants you on its back)
JUMP = 2.0                  # tiles up (4 m: a tile is 2)
FLY = 40                    # tiles
OVER = 15                   # tiles (a Pokemon you're synced with, gliding over what bars the way)
HOP_FRAMES = 12
_DATA = None
_links = {}


def _flags(story):
    return getattr(story, "story_flags", None) or {}


def here(story):
    try:
        return str(story.get_current_region()).upper() == "PALDEA"
    except Exception:
        return False


def has(story, skill):
    from src.world import paldea_synchro   # (synced with your lead: what it can do, not your ride - 12-15)
    me = paldea_synchro.lead(story) if here(story) else None
    if me is not None:
        return paldea_synchro.skill(me, skill)
    return here(story) and bool(_flags(story).get(RIDE) and _flags(story).get(FLAGS[skill]))


def mount(story):
    """The picture of your ride (src/world/rides.py): koraidon / miraidon, or None before it carries you."""
    if not here(story) or not _flags(story).get(RIDE):
        return None
    from src.world import paldea_version
    return "miraidon" if paldea_version.words(story)["legend"] == "Miraidon" else "koraidon"


def crater(area):
    """The Great Crater: the ride stays in its Ball there (it would not come out in Scarlet / Violet either)."""
    return "AREA_ZERO" in str(area) or str(area).startswith("UNDERDEPTHS")


def _data():
    global _DATA
    if _DATA is None:
        try:
            with open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "paldea_rides.json"), encoding="utf-8") as f:
                _DATA = json.load(f)
        except (OSError, ValueError):
            _DATA = {}
    return _DATA


def links(story, area, art):
    """{(x, y, dx, dy): (landing, "jump" | "glide")}: the steep faces crossed from a tile, walking that way, by what the ride
    can do now. {} once it climbs (a "/" is open ground then)."""
    if crater(area) or area not in _data() or has(story, "climb"):
        return {}
    jump, glide = has(story, "jump"), has(story, "glide")
    if not jump and not glide:
        return {}
    key = (area, jump, glide)
    if key not in _links:
        out = {}
        for k, rise in _data()[area].items():
            x, y, way = k.split(",")
            x, y = int(x), int(y)
            dx, dy = (1, 0) if way[0] == "e" else (0, 1)
            near, far = (x - dx, y - dy), (x, y)
            while 0 <= far[1] < len(art) and 0 <= far[0] < len(art[far[1]]) and art[far[1]][far[0]] == "/":
                far = (far[0] + dx, far[1] + dy)
            for a, b, sx, sy, up in ((near, far, dx, dy, rise), (far, near, -dx, -dy, -rise)):
                if jump and abs(up) <= JUMP:
                    out[(a[0], a[1], sx, sy)] = (b, "jump")
                elif glide and up < 0 and not way.endswith("!"):
                    out[(a[0], a[1], sx, sy)] = (b, "glide")
        _links[key] = out
    return _links[key]


def landing(story, area, art, at, dx, dy):
    """(tile, "jump" | "glide") across the steep face beside you that way, or None."""
    if dx and dy:
        return None
    return links(story, area, art).get((at[0], at[1], dx, dy))


def fly_to(at, dx, dy, opened, size, reach=FLY):
    """Flying straight on from at: the first open tile past what's in the way (within reach tiles), or None."""
    if (dx and dy) or not (dx or dy):
        return None
    x, y = at[0] + dx, at[1] + dy
    if not (0 <= x < size[0] and 0 <= y < size[1]) or opened((x, y)):
        return None
    for _ in range(reach):
        x, y = x + dx, y + dy
        if not (0 <= x < size[0] and 0 <= y < size[1]):
            return None
        if opened((x, y)):
            return x, y
    return None


# ---------------------------------------------------------------- in the air
def take_off(state, a, b, kind, height):
    """You leave a for b (tiles): the frames it takes. height(x, y): the ground's height (tiles), or None (a flat map)."""
    far = abs(b[0] - a[0]) + abs(b[1] - a[1])
    n = HOP_FRAMES if kind == "jump" else HOP_FRAMES + 6 if kind == "glide" else min(60, HOP_FRAMES + 8 + far)
    h0, h1 = (height(*a), height(*b)) if height else (0.0, 0.0)
    arc = {"jump": 1.0, "glide": 0.6}.get(kind, 2.5 + min(5.0, far * 0.2))
    state._air = {"from": tuple(a), "to": tuple(b), "n": n, "h0": h0, "h1": h1, "arc": arc, "kind": kind}
    return n


def _where(state):
    return tuple(state.run.player) if hasattr(state, "run") else tuple(getattr(state, "player", (0, 0)))


def air(state):
    """The jump, glide or flight you're in the middle of, or None."""
    a = getattr(state, "_air", None)
    if a and (getattr(state, "anim", 0) <= 0 or _where(state) != a["to"]):
        a = state._air = None
    return a


def part(state, a=None):
    a = a or air(state)
    return max(0.0, min(1.0, 1 - state.anim / float(a["n"])))


def feet(state, a):
    if a.get("soar"):   # (gliding, steered: src/world/paldea_jump.py)
        return a["x"], a["y"]
    k = part(state, a)
    (x0, y0), (x1, y1) = a["from"], a["to"]
    return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k


def height(state, a):
    if a.get("soar"):
        return a["z"]
    k = part(state, a)
    return a["h0"] + (a["h1"] - a["h0"]) * k + a["arc"] * math.sin(math.pi * k)
