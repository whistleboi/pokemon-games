"""The camera behind your back in every live 3D place (12-06, Jordan, after playing Kalos and Hisui: "the camera does not
stay behind the player's back in a 3rd person ... if the camera needs to come down at a better angle and move further
back, that is ok"; Legends Z-A's and Legends: Arceus's over-the-shoulder views as the picture).

- The camera (live3d.play_cam, live3d.THIRD) sits low behind you and swings round, a little at a time, to the way you face.
- The arrows go by where you face, as in Kalos's Hyperspace (12-01): up walks on, left / right turn that way and walk,
  down turns round; two held together walk the diagonal between them (12-06, Jordan: "pressing left+up would move
  diagonally forward to the left") - you keep facing ahead, and never cut a wall's corner. A tapped spot is walked to.
- Everyone on the map is drawn facing the way they face as this camera sees them (facing()): you, from behind.
- In towns and indoors the camera doesn't follow your back (12-06, Jordan: "For indoors, interiors, and for towns, the
  camera perspective should not follow the player behind the shoulder. Keep it north south oriented"): it stays south of
  you looking north, and the arrows go by the screen - up is north (fixed()).
- You face 8 ways (12-06, Jordan: "could the character also turn along those 8 directions with the arrow keys?"; picked:
  face 8 ways, side sprite): a diagonal step turns you to it - the camera on a route swings behind it, the tile ahead is the
  diagonal one (face8) - while the map's facing, and the sprite, is the side view of it (turn8).
Used by walk_town (towns, Hisui's and Kalos's areas) and dungeon_live (routes and caves)."""
import math

TURN = 0.16   # (how far the camera swings toward behind you each frame)
FREE_TURN = 0.3   # (free movement's smooth turning: the camera keeps up closer behind the way you head - free_move, 12-07)


def fixed(game, area_key, indoor=False):
    """True where the camera stays looking north instead of following your back: indoors, and in a town or city."""
    if indoor:
        return True
    try:
        area = game.loader.area_data.get("STORY_PROGRESSION", {}).get(area_key) or {}
    except AttributeError:
        return False
    return area.get("area_type") in ("town", "city")


def turn8(state, dx, dy):
    """state turned to the way it steps (dx, dy): a diagonal kept as its 8-way facing, the map's facing the side of it."""
    if dx and dy:
        state.facing = (dx, 0)
        state._face8 = ((dx, dy), (dx, 0))
    elif dx or dy:
        state.facing = (dx, dy)
        state._face8 = None


def face8(state):
    """The way state faces, 8 ways: the diagonal it last stepped while its facing hasn't been turned since, else facing."""
    f8 = getattr(state, "_face8", None)
    face = tuple(getattr(state, "facing", None) or (0, 1))
    return f8[0] if f8 and face == f8[1] else face


def goal(face):
    """The camera's yaw (degrees) behind someone facing face (a map way: (0, -1) north): 0 looks north."""
    fx, fy = face if face and any(face) else (0, -1)
    return math.degrees(math.atan2(-fx, -fy))


def yaw(state, face, snap=False):
    """The camera's yaw now, swung a step from where it was toward behind face (kept on state._tp_yaw)."""
    fh = getattr(state, "_fh", None)   # (free movement on a route: the way you head, any angle - src/world/free_move.py;
    if fh is not None and tuple(face or ()) != getattr(state, "_fh_face", None):   #  turned since by a tile step: that way)
        fh = None
    g = fh if fh is not None else goal(face)
    cur = getattr(state, "_tp_yaw", None)
    cur = g if cur is None or snap else cur + ((g - cur + 540) % 360 - 180) * (FREE_TURN if fh is not None else TURN)
    state._tp_yaw = cur
    return cur


def key_way(face, way):
    """An arrow, or two held together (a way on screen) -> the way to walk on the map: up on, down back round, left /
    right turned; up + left forward to the left, up + right forward to the right (12-06, the 8 ways)."""
    if not way or not any(way):
        return way
    fx, fy = face if face and any(face) else (0, -1)
    sx, sy = way
    rx, ry = -fy, fx   # (your right, facing face)
    wx, wy = fx * -sy + rx * sx, fy * -sy + ry * sx
    return (max(-1, min(1, wx)), max(-1, min(1, wy)))


def screen_way(keys_map, fallback=None):
    """The way the arrows held down point on screen, two together for a diagonal (12-06), else fallback."""
    import pygame
    try:
        pressed = pygame.key.get_pressed()
    except pygame.error:
        return fallback
    sx = sy = 0
    seen = set()
    for key, (kx, ky) in keys_map.items():
        if pressed[key] and (kx, ky) not in seen:
            seen.add((kx, ky))
            sx += kx; sy += ky
    sx, sy = max(-1, min(1, sx)), max(-1, min(1, sy))
    return (sx, sy) if (sx or sy) else fallback


def side_step(face, way):
    """A diagonal way that can't be taken -> the straight step to try instead: the one along where you face first."""
    dx, dy = way
    fx, fy = face if face and any(face) else (0, -1)
    first, second = ((dx, 0), (0, dy)) if fx else ((0, dy), (dx, 0))
    return first, second


def facing(face, yaw_deg):
    """A map facing as the camera at yaw_deg shows it, to the nearest of four (behind you: your back, (0, -1))."""
    if not face or not any(face):
        return face
    a = math.radians(yaw_deg or 0.0)
    wx, wz = face
    dx, dy = wx * math.cos(a) - wz * math.sin(a), wx * math.sin(a) + wz * math.cos(a)
    return (1 if dx > 0 else -1, 0) if abs(dx) >= abs(dy) else (0, 1 if dy > 0 else -1)


# ---------------------------------------------------------------------------------------- the camera turned N / E / S / W
# 12-06, Jordan: "have the camera able to orient along NSEW. give a button for it, this would allow the camera to swing
# when in tight corners. this camera mode should be for the open world free movement switch games. the gba/ds/3ds should
# not change." So only Legends: Arceus's Hisui and Scarlet's Paldea. The game's own camera turns freely with the right
# stick (Scarlet's field_camera: RotationTurn 90 degrees a second, kanto_handoff/paldea_rom_tools/svbfbs.py cameras); here a
# button (or C) turns it a quarter at a time, clockwise. In a town or a room (fixed()) the camera looks that way and the
# arrows go by the screen, up away from the camera; on a route it stays behind you, turned by that much more.
SWING_REGIONS = {"HISUI", "PALDEA", "GALAR"}   # (Galar added 12-10, Jordan: "add the same camera function to galar")
SWING_EASE = 0.22   # (how far the shown turn moves toward the chosen one each frame)
SWING_NAMES = {0: "N", 270: "E", 180: "S", 90: "W"}   # (a yaw of -90 looks east: goal((1, 0)))


def can_swing(game):
    """The camera can be turned here (an open-world Switch region: SWING_REGIONS)."""
    try:
        return str(game.story_manager.get_current_region()).upper() in SWING_REGIONS
    except AttributeError:
        return False


def locked(state):
    """The map's "cam_turn": a forced view, never turned by you (Stow-on-Side Gym's cup ride, Jordan 12-09)."""
    tm = getattr(state, "town_map", None) or {}
    m = ((tm.get("rooms") or {}).get(state.room) if getattr(state, "room", None) else tm) or {}
    return m.get("cam_turn") is not None


def swing(state):
    """Turn the camera a quarter, clockwise: looking north -> east -> south -> west (from a dragged angle: the next
    quarter clockwise of it)."""
    if locked(state):
        return
    s = float(getattr(state, "_cam_swing", 0) or 0)
    state._cam_swing = (math.ceil(s / 90.0 - 1e-6) * 90 - 90) % 360


def quarter(state):
    """The camera's chosen turn to the nearest quarter (0, 90, 180, 270)."""
    return int(round(float(getattr(state, "_cam_swing", 0) or 0) / 90.0)) * 90 % 360


def swing_name(state):
    return SWING_NAMES.get(quarter(state), "N")


# 12-10, Jordan: "could you allow for middle mouse button to freely pivot the camera? the camera swapping is janky and feels
# too much like N64 era". Held middle mouse and dragged: left / right turns the camera round you any amount (the same
# _cam_swing the CAMERA button turns by quarters), up / down tips it lower or higher (_cam_tilt, degrees added to the
# camera's pitch in live3d.play_cam). Only where the camera turns at all (can_swing: Hisui, Paldea, Galar).
DRAG_YAW = 0.35    # (degrees a pixel dragged across)
DRAG_TILT = 0.25   # (degrees a pixel dragged up / down)
TILT_RANGE = (-20.0, 35.0)   # (how far below / above the camera's own angle)


def mouse(state, game, e, live=True):
    """A mouse event for the middle-button camera drag: True when it was used (the caller skips it)."""
    import pygame
    if e.type == pygame.MOUSEBUTTONDOWN and getattr(e, "button", 0) == 2:
        if live and can_swing(game) and not locked(state):
            state._cam_drag = True
            return True
        return False
    if e.type == pygame.MOUSEBUTTONUP and getattr(e, "button", 0) == 2:
        was = bool(getattr(state, "_cam_drag", False))
        state._cam_drag = False
        return was
    if e.type == pygame.MOUSEMOTION and getattr(state, "_cam_drag", False):
        if not (getattr(e, "buttons", (0, 1, 0)) or (0, 1, 0))[1]:   # (let go outside the window)
            state._cam_drag = False
            return False
        dx, dy = e.rel
        state._cam_swing = (float(getattr(state, "_cam_swing", 0) or 0) - dx * DRAG_YAW) % 360
        t = float(getattr(state, "_cam_tilt", 0.0) or 0.0) + dy * DRAG_TILT
        state._cam_tilt = max(TILT_RANGE[0], min(TILT_RANGE[1], t))
        return True
    return False


def tilt(state):
    """Degrees the dragged camera is tipped by (added to its pitch), 0 where it can't turn."""
    if state is None or not can_swing(getattr(state, "game", None)) or locked(state):
        return 0.0
    return float(getattr(state, "_cam_tilt", 0.0) or 0.0)


def swung(state, game):
    """The yaw (degrees) the camera is turned by now, eased toward the chosen quarter; 0 where it can't turn."""
    goal_deg = getattr(state, "_cam_swing", 0) if can_swing(game) and not locked(state) else 0
    cur = getattr(state, "_cam_swing_shown", None)
    cur = goal_deg if cur is None else cur + ((goal_deg - cur + 540) % 360 - 180) * SWING_EASE
    if abs((goal_deg - cur + 540) % 360 - 180) < 0.5 or getattr(state, "_cam_drag", False):   # (dragged: right under the mouse)
        cur = goal_deg
    state._cam_swing_shown = cur
    return cur


def look_face(state, game):
    """The map way the camera looks along when turned (north (0, -1) unturned): for the arrows in a town or a room."""
    s = (quarter(state) if can_swing(game) and not locked(state) else 0)   # (a dragged angle: the nearest quarter)
    tm = getattr(state, "town_map", None) or {}   # (a map's "cam_turn": its camera turned for good - Stow-on-Side Gym, 12-09)
    m = ((tm.get("rooms") or {}).get(state.room) if getattr(state, "room", None) else tm) or {}
    s = int(s + int(float(m.get("cam_turn") or 0))) % 360
    return {0: (0, -1), 270: (1, 0), 180: (0, 1), 90: (-1, 0)}.get(s, (0, -1))


def fixed_way(state, game, way):
    """An arrow (a way on screen) in a town or a room -> the map way: up is away from the camera, as it is turned."""
    return key_way(look_face(state, game), way) if way and any(way) else way
