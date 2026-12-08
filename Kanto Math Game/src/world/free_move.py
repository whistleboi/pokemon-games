"""Free movement: walking off the grid, as X and Y's circle pad does (12-07, Jordan: "add free movement to kalos"; "I will
eventually do all areas free movement" - so a shared system, switched on a region at a time in FREE_REGIONS, no toggle).

- You stand anywhere in your tile: state._fo = (tile, ox, oy), your feet's offset from the tile's middle (tiles, each
  within half a tile). It counts only while you are still on that tile - a warp, a door, a script moving you, any step
  the walker takes by itself leaves it behind, and it is dropped (no resetting needed anywhere else).
- The tile under your feet is still where you are: wild meetings, trainers' sight, triggers, doors, signs and talking all
  go by it, as before. Walking over into a plain neighbouring tile (open ground: no door, way out, sign, person, ledge,
  ice, bridge, water's edge or level edge) takes the walker's own tile step - everything a step does still happens - and
  you carry on smoothly from where you were. Toward anything else you walk up close, then the normal step is taken (a
  door opens, a ledge is hopped, a person talked to), your offset easing away over that step (feet()).
- Towns and rooms (the camera looking north, third_cam.fixed): the arrows go by the screen, two together the diagonal,
  at an even speed whichever way.
- Routes and caves (the camera behind you): smooth turning (Jordan's pick) - left / right turn you a little at a time to
  any angle, the camera swinging round behind you (third_cam.yaw follows state._fh); up walks on the way you face, down
  backs up.
- Shift (running) and the Roller Skates go twice as fast; deep snow and marsh mud half (as their tile steps do).

The walkers give it their own ways (walk_town.WalkTownState and dungeon.DungeonState, the _fm_* methods): _fm_here() the
tile you're on, _fm_plain(dx, dy) the neighbour that way walked over freely, _fm_step(dx, dy) their tile step,
_fm_fixed() the camera stays north, _fm_fast() running, _fm_keys() the arrows' map, _fm_step_frames() a step's frames. A check can hold "keys" down with
state._fm_way = (sx, sy) (a way on screen, as the arrows give)."""
import math

FREE_REGIONS = {"KALOS"}
REACH = 0.22      # (tiles: how near your middle walks to a wall or anything not walked over freely; then the normal step)
TURN_RATE = 3.5   # (degrees a frame you turn while left / right is held: about 210 a second)
BACK = 0.6        # (backing up: this much of the walking speed)


def on(state):
    """Free movement here: a region in FREE_REGIONS, on a map shown in live 3D."""
    try:
        region = str(state.game.story_manager.get_current_region()).upper()
    except AttributeError:
        return False
    if region not in FREE_REGIONS:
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
    if getattr(state, "_fh", None) is not None or getattr(state, "_fo", None):
        state._fh = state._fo = None


def gliding(state):
    """True while you're on a tile you walked onto freely (its step's frames still running for your Pokemon behind you)."""
    fo = getattr(state, "_fo", None)
    return bool(fo) and tuple(fo[0]) == tuple(state._fm_here())


def heading_face(deg):
    """A heading (degrees, third_cam's yaw: 0 north, 90 west) -> the nearest of the 8 map ways."""
    a = math.radians(deg)
    vx, vy = -math.sin(a), -math.cos(a)
    return round8(vx, vy)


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
    fixed = state._fm_fixed()
    if fixed:
        state._fh = None
    elif getattr(state, "_fh", None) is None or tuple(third_cam.face8(state)) != getattr(state, "_fh_face", None):
        state._fh = third_cam.goal(third_cam.face8(state))   # (turned some other way - a tile step, a tap, a scene: head that way)
        state._fh_face = tuple(third_cam.face8(state))
    way = keys_way(state)
    if not way:
        return False
    sx, sy = way
    speed = (2.0 if state._fm_fast() else 1.0) / float(state._fm_step_frames()) * getattr(state, "_fm_slow", 1.0)
    if fixed:   # (a town, a room: by the screen, up away from the camera)
        mx, my = third_cam.fixed_way(state, state.game, (sx, 0)) if sx else (0, 0)
        nx, ny = third_cam.fixed_way(state, state.game, (0, sy)) if sy else (0, 0)
        vx, vy = mx + nx, my + ny
        n = math.hypot(vx, vy)
        if not n:
            return True
        vx, vy = vx / n * speed, vy / n * speed
        _face(state, round8(vx, vy))
    else:   # (a route: smooth turning - left / right turn you, up walks on, down backs up)
        state._fh = (state._fh - sx * TURN_RATE + 180.0) % 360.0 - 180.0
        a = math.radians(state._fh)
        fx, fy = -math.sin(a), -math.cos(a)
        _face(state, heading_face(state._fh))
        state._fh_face = tuple(third_cam.face8(state))
        go = -sy * (1.0 if sy < 0 else BACK)
        if not go:
            return True
        vx, vy = fx * speed * go, fy * speed * go
    move(state, vx, vy)
    return True


def move(state, vx, vy):
    """Your feet moved by (vx, vy) tiles: over into the next tile where it's plain ground, up to anything else and then
    its normal step."""
    here = tuple(state._fm_here())
    ox, oy = offset(state, here)
    for axis in ((0, 1) if abs(vx) >= abs(vy) else (1, 0)):
        v = (vx, vy)[axis]
        if not v:
            continue
        s = 1 if v > 0 else -1
        d = (s, 0) if axis == 0 else (0, s)
        o = (ox, oy)[axis] + v
        if s * o > REACH:
            if state._fm_plain(*d):
                if s * o >= 0.5:
                    moved = _take(state, here, d)
                    if moved is None:   # (somewhere else now: a warp, a battle - nothing more this frame)
                        return
                    if moved:
                        here = tuple(state._fm_here())
                        o -= s
                    else:
                        o = s * REACH
            else:
                if axis == 0:
                    ox = s * REACH
                else:
                    oy = s * REACH
                state._fo = (here, ox, oy)
                moved = _take(state, here, d, free=False)
                if moved is not False:   # (stepped the normal way - a door, a ledge, a way out: the offset eases off)
                    return
                o = s * REACH
        if axis == 0:
            ox = o
        else:
            oy = o
    state._fo = (here, ox, oy)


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
