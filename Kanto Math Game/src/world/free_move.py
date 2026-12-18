"""Free movement: walking off the grid, as X and Y's circle pad does (12-07, Jordan: "add free movement to kalos"; "I will
eventually do all areas free movement" - so a shared system, switched on a region at a time: third_cam.SWING_REGIONS).

- You stand anywhere in your tile: state._fo = (tile, ox, oy), your feet's offset from the tile's middle (tiles, each
  within half a tile). It counts only while you are still on that tile - a warp, a door, a script moving you, any step
  the walker takes by itself leaves it behind, and it is dropped (no resetting needed anywhere else).
- The tile under your feet is still where you are: wild meetings, trainers' sight, triggers, doors, signs and talking all
  go by it, as before. Walking over into a plain neighbouring tile (open ground: no door, way out, sign, person, ledge,
  ice, bridge, water's edge or level edge) takes the walker's own tile step - everything a step does still happens - and
  you carry on smoothly from where you were. Toward anything else you walk up close, then the normal step is taken (a
  door opens, a ledge is hopped, a person talked to), your offset easing away over that step (feet()).
- The camera stands where the player put it (third_cam.free, 12-16), and the arrows go by the screen at that angle, any
  angle: up away from the camera, left / right across it, two together the diagonal, at an even speed whichever way. (Kalos's
  routes turned you smoothly with left / right till then, the camera swinging round behind: "a game of snake".)
- You slide along what's in the way: a door, a person or a ledge is only taken when you walk at it, not when you brush past
  (AT_IT).
- Shift (running) and the Roller Skates go twice as fast; deep snow and marsh mud half (as their tile steps do).

The walkers give it their own ways (walk_town.WalkTownState and dungeon.DungeonState, the _fm_* methods): _fm_here() the
tile you're on, _fm_plain(dx, dy) the neighbour that way walked over freely, _fm_step(dx, dy) their tile step,
_fm_fast() running, _fm_pace() how many of a step's frames go by in one, _fm_busy() a
battle, a talk or a menu has begun, _fm_keys() the arrows' map, _fm_step_frames() a step's frames. A check can hold "keys" down with
state._fm_way = (sx, sy) (a way on screen, as the arrows give)."""
import math

REACH = 0.22      # (tiles: how near your middle walks to a wall or anything not walked over freely; then the normal step)
AT_IT = 0.6       # (the share of your way that must point at a door, a person, a ledge to take it)


def on(state):
    """Free movement here: a region in third_cam.WALK_REGIONS, no forced view - Stow-on-Side Gym's cups take their own
    steps - on a map shown in live 3D. (12-17: the game-camera regions turn the camera too, but walk the grid.)"""
    from src.world import third_cam
    if not third_cam.free_walk(state):
        return False
    live = getattr(state, "_live", None) if not hasattr(state, "run") else getattr(state, "_dl_live", None)
    try:
        return bool(live and live())
    except Exception:
        return False


def offset(state, tile=None):
    """Your feet's offset (ox, oy) from the middle of the tile you're on, (0, 0) when there's none."""
    fo = getattr(state, "_fo", None)
    here = tuple(tile) if tile is not None else tuple(state._fm_here())
    if fo and tuple(fo[0]) == here:
        return fo[1], fo[2]
    return 0.0, 0.0


def feet(state, x, y, tile, anim, anim_from, step_frames):
    """Where to draw you: (x, y) - the walker's own spot, mid-step too - moved by your free offset. On a tile you came to
    freely, the tile plus the offset; mid-way through a normal step taken from a free spot, the offset easing away."""
    fo = getattr(state, "_fo", None)
    if not fo:
        return x, y
    if tuple(fo[0]) == tuple(tile):
        return tile[0] + fo[1], tile[1] + fo[2]
    if anim > 0 and anim_from is not None and tuple(anim_from) == tuple(fo[0]):
        f = min(1.0, anim / float(step_frames))
        return x + fo[1] * f, y + fo[2] * f
    if anim <= 0:
        state._fo = None   # (done with: you've left that tile)
    return x, y


def off(state):
    """Not free here (another region, a flat map): nothing left over from it."""
    if getattr(state, "_fo", None):
        state._fo = None


def gliding(state):
    """True while you're on a tile you walked onto freely (its step's frames still running for your Pokemon behind you)."""
    fo = getattr(state, "_fo", None)
    return bool(fo) and tuple(fo[0]) == tuple(state._fm_here())


def round8(vx, vy):
    ang = math.atan2(vy, vx)
    o = int(round(ang / (math.pi / 4))) % 8
    return [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)][o]


def keys_way(state):
    """The way the held arrows point on screen (sx, sy), or None."""
    w = getattr(state, "_fm_way", None)
    if w is not None:
        return tuple(w) if any(w) else None
    from src.vfx import area_changes as _ac
    if _ac.ACTIVE is not None and _ac.ACTIVE.t > 0:   # (a door's wipe on screen: no one walks)
        return None
    from src.world import third_cam
    return third_cam.screen_way(state._fm_keys(), None)


def _face(state, way):
    from src.world import third_cam
    if way and any(way):
        third_cam.turn8(state, *way)


def tick(state):
    """One frame of free movement (call once a frame while you're free to walk). True if the arrows were held - the
    walker's own held-key stepping then stays out of it."""
    from src.world import third_cam
    way = keys_way(state)
    if not way:
        return False
    sx, sy = way
    n = math.hypot(sx, sy)
    speed = state._fm_pace() / float(state._fm_step_frames()) * getattr(state, "_fm_slow", 1.0)
    vx, vy = (v / n * speed for v in third_cam.by_screen((sx, sy), third_cam.view_yaw(state)))
    _face(state, round8(vx, vy))
    turned = (state.facing, getattr(state, "_face8", None))
    if slide(state, vx, vy):
        state.facing, state._face8 = turned   # (along a wall you face the way you walk, not the wall)
    return True


def slide(state, vx, vy):
    """Your feet moved by (vx, vy) tiles: over into the next tile where it's plain ground, along whatever is in the way,
    stepping at it (a door, a person, a ledge) only when most of your way points there. True when nothing but walking
    happened."""
    here = tuple(state._fm_here())
    speed = math.hypot(vx, vy)
    at = list(offset(state, here))
    for axis in (0, 1):   # (onto a tile from the side with a wall close by: eased off it as you walk, not all at once)
        s = 1 if at[axis] > 0 else -1
        if abs(at[axis]) > REACH and not state._fm_plain(*((s, 0) if axis == 0 else (0, s))):
            at[axis] = s * max(REACH, abs(at[axis]) - speed)
    for axis in ((0, 1) if abs(vx) >= abs(vy) else (1, 0)):
        v = (vx, vy)[axis]
        if not v:
            continue
        s = 1 if v > 0 else -1
        d = (s, 0) if axis == 0 else (0, s)
        was, o = at[axis], at[axis] + v
        if s * o > REACH and not state._fm_plain(*d):
            o = s * max(REACH, s * was)   # (no nearer)
            if abs(v) >= AT_IT * speed:
                at[axis] = o
                state._fo = (here, at[0], at[1])
                if _take(state, here, d, free=False) is not False or state._fm_busy():
                    return False   # (stepped the normal way, gone in at a door, or talking to them)
        elif s * o >= 0.5:
            moved = _take(state, here, d)
            if moved is None:
                return False
            if moved:
                here = tuple(state._fm_here())
                o -= s
            else:
                o = was
                if state._fm_busy():
                    return False
        at[axis] = o
        state._fo = (here, at[0], at[1])
    state._fo = (here, at[0], at[1])
    return not state._fm_busy()


def _take(state, here, d, free=True):
    """The walker's own step d from here. True: walked onto the next tile (free: carried on from where you were); False:
    still here; None: moved somewhere else (or the step is still playing out)."""
    anim = getattr(state, "anim", 0)
    state.anim = 0   # (the step's frames are only the legs and your Pokemon catching up: no waiting on them)
    state._fm_step(*d)
    now = tuple(state._fm_here())
    want = (here[0] + d[0], here[1] + d[1])
    if now == here:
        if getattr(state, "anim", 0) == 0:
            state.anim = anim
        return False
    if not free:
        return True
    if now != want:   # (somewhere else: a warp pad, a spin tile's ride)
        state._fo = None
        return None
    state._fm_slow = 0.5 if getattr(state, "anim", 0) > state._fm_step_frames() else 1.0   # (deep snow, mud)
    return True
