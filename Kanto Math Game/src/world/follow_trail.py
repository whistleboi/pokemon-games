"""Your Pokemon behind you in a live 3D place, off the tile grid (12-17, Jordan: "my follower jumps up high when going around
the top of stairs. it seems to be near ledges. is there some following logic we could enact to prevent that?" and "can
followers have the same free movement outside of the tiles like the character?" - Kalos's Route 11 stairs).

Till now it was drawn on its trail tile, pushed a tile further back from you (12-06: so it never stood between you and the
camera), at the ground's height there - at a stair top or a ledge that further tile was the cliff top beside the path, so it
jumped up. Now it walks the very path you drew: each frame your feet (map tiles, any fraction) and the height you stood at are
noted (note), and it is drawn BACK tiles behind you along that path (spot), at the height you had there. So it moves as
smoothly as you, round corners as you went, and only ever stands on ground you stood on. Cleared on a new map, floor or room,
or a jump (a warp, a fall)."""
import math

BACK = 1.6     # (tiles behind you along your path: a tile and a half, as the 12-06 push had it)
KEEP = 6.0     # (tiles of path kept)
JUMP = 2.5     # (a move this long between two frames: a warp - the path starts again)
NEAR = 0.9     # (less path than this: you've only just come - it isn't drawn yet, as on arrival before)


def _where(state):
    run = getattr(state, "run", None)
    return (getattr(state, "area_key", None), getattr(state, "room", None), getattr(run, "index", None))


def note(state, x, y, z):
    """You at (x, y) (map tiles, fractions too) at height z this frame."""
    tr = state.__dict__.setdefault("_lead_path", [])
    here = _where(state)
    if state.__dict__.get("_lead_path_at") != here:
        tr.clear()
        state.__dict__["_lead_path_at"] = here
    if tr and math.hypot(x - tr[-1][0], y - tr[-1][1]) > JUMP:
        tr.clear()
    if not tr or math.hypot(x - tr[-1][0], y - tr[-1][1]) > 0.02:
        tr.append((float(x), float(y), float(z)))
    total, i = 0.0, len(tr) - 1
    while i > 0 and total < KEEP:
        total += math.hypot(tr[i][0] - tr[i - 1][0], tr[i][1] - tr[i - 1][1])
        i -= 1
    if i > 0:
        del tr[:i]


def length(state):
    tr = state.__dict__.get("_lead_path") or []
    return sum(math.hypot(tr[i][0] - tr[i - 1][0], tr[i][1] - tr[i - 1][1]) for i in range(1, len(tr)))


def spot(state, back=BACK):
    """(x, y, z, (dx, dy)) BACK tiles behind you along your path - dx, dy the way it walks there, one of four - or None
    while there's less than NEAR of path. Shorter than back: where the path begins."""
    tr = state.__dict__.get("_lead_path") or []
    if len(tr) < 2 or length(state) < NEAR:
        return None
    left = back
    for i in range(len(tr) - 1, 0, -1):
        (ax, ay, az), (bx, by, bz) = tr[i - 1], tr[i]
        seg = math.hypot(bx - ax, by - ay)
        if seg >= left and seg > 0:
            k = 1.0 - left / seg
            return (ax + (bx - ax) * k, ay + (by - ay) * k, az + (bz - az) * k, _way(bx - ax, by - ay))
        left -= seg
    (ax, ay, az), (bx, by, bz) = tr[0], tr[1]
    return (ax, ay, az, _way(bx - ax, by - ay))


def _way(dx, dy):
    if abs(dx) >= abs(dy):
        return (1 if dx > 0 else -1, 0) if dx else (0, 1)
    return (0, 1 if dy > 0 else -1)
