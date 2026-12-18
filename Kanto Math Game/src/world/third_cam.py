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
- The open-world regions (Hisui, Galar, Paldea, Alola, Kalos: free() below, 12-16) are different: the camera is yours everywhere, turned,
  tipped and drawn back by you and by nothing else, and the arrows go by the screen at whatever angle it stands.
- 12-17, Jordan: "could we use the real game cameras for Johto, sinnoh, unova, kalos, alola? the only modification is scroll
  wheel distance and angle control. don't do auto moving with the camera. instead do the semi-transparent view that the
  player can be seen from." and "have unova, sinnoh, routes copy the town's camera. ditch that over the shoulder deal." So
  in GAME_CAM_REGIONS the camera is each scene's own game camera (Scene.cam: its pitch, distance, field of view, look
  offset), in towns, routes and rooms alike, never behind your back, never pulled in or raised by what's in the way (you
  show through it, faint: live3d's YOU_ALPHA); turned, tipped and drawn back only by you (the same wheel, drag and button
  as free()), and kept where you leave it. Off-grid walking is its own switch (WALK_REGIONS: free_walk()).
Used by walk_town (towns, Hisui's and Kalos's areas) and dungeon_live (routes and caves)."""
import math

TURN = 0.16   # (how far the camera swings toward behind you each frame)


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
    g = goal(face)
    cur = getattr(state, "_tp_yaw", None)
    cur = g if cur is None or snap else cur + ((g - cur + 540) % 360 - 180) * TURN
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
WALK_REGIONS = {"HISUI", "PALDEA", "GALAR", "ALOLA", "KALOS"}   # (off-grid walking, a region at a time: free_move.on.
#  Galar 12-10, Jordan: "add the same camera function to galar"; 12-16: "Do that camera for alola too", "Yes kalos free camera")
GAME_CAM_REGIONS = {"JOHTO", "SINNOH", "UNOVA", "KALOS", "ALOLA"}   # (12-17: the game's own camera, yours to turn, tip and draw back)
SWING_REGIONS = WALK_REGIONS | GAME_CAM_REGIONS   # (the camera is yours: turned, tipped and drawn back by you)
SWING_EASE = 0.22   # (how far the shown turn moves toward the chosen one each frame)
SWING_NAMES = {0: "N", 270: "E", 180: "S", 90: "W"}   # (a yaw of -90 looks east: goal((1, 0)))


def region(game):
    try:
        return str(game.story_manager.get_current_region()).upper()
    except AttributeError:
        return ""


def can_swing(game):
    """The camera can be turned here (SWING_REGIONS: the open-world regions, and the game-camera ones)."""
    return region(game) in SWING_REGIONS


def game_cam(game):
    """The scene's own game camera here (GAME_CAM_REGIONS, 12-17): never behind your back, never moved by itself. Alola's
    open-world pilot (12-18, seamless.on) lifts it: the camera is free there, as in Hisui, Galar and Paldea."""
    r = region(game)
    if r == "ALOLA" and __import__("src.world.seamless", fromlist=["on"]).on(game):
        return False
    return r in GAME_CAM_REGIONS


def free_walk(state):
    """Off-grid walking here (WALK_REGIONS), where the camera is yours (no forced view)."""
    return region(getattr(state, "game", None)) in WALK_REGIONS and not locked(state)


# 12-16, Jordan: "moving on routes is almost impossible on open world game routes ... have free camera control in all
# locations, add mouse scroll to control distance. is there a way to free the movement from the tile grid? so moving doesn't
# feel like a game of snake?" In SWING_REGIONS the camera no longer swings round behind you: its angle (_cam_swing, now the
# whole yaw: 0 looks north), its tip (_cam_tilt) and its distance (_cam_far, times the place's own) are where you left them,
# kept from place to place on game._cam_mem while you play. A room starts from its own view, looking in as it was framed, and
# outside again the camera is as it was out there.
WHEEL = 1.12             # (one notch of the mouse wheel: this much nearer or further)
FAR_RANGE = (0.45, 2.2)  # (nearest and furthest outdoors, times the place's own distance)
DISTANCES = (1.0, 1.5, 2.2, 0.6)   # (a controller's, one press of R3 to the next)
FAR_ROOM = (0.45, 1.5)   # (in a room: further back it stands outside the walls)


def free(state, game=None):
    """The camera is the player's own here: an open-world region, on a map without a forced view."""
    return can_swing(game or getattr(state, "game", None)) and not locked(state)


def _place(state):
    """"out", or the room you're in: the camera's angle is kept apart for each."""
    if getattr(state, "room", None):
        return (getattr(state, "area_key", None), state.room)
    live = getattr(state, "_dl_live", None) if hasattr(state, "run") else None
    got = live() if callable(live) else None
    m = getattr(state, "_live_map", None) or {}
    if got and getattr(got[0], "indoor", False) and m.get("floors"):
        return (getattr(state, "area_key", None), state.run.index)
    return "out"


def recall(state, game):
    """The camera as you left it (or a new place's start), put on the state; kept on the game from then on."""
    mem = game.__dict__.setdefault("_cam_mem", {})
    here = _place(state)
    if getattr(state, "_cam_place", None) != here:
        state._cam_place = here
        kind = "out" if here == "out" else "in"
        was = mem.get(kind)
        if was and was[0] == here:
            state._cam_swing, state._cam_tilt = was[1], was[2]
        elif not hasattr(state, "_cam_swing") or kind == "in" or "out" in mem:
            state._cam_swing, state._cam_tilt = home(state), 0.0
        state._cam_swing_shown = None
    mem["out" if here == "out" else "in"] = (here, getattr(state, "_cam_swing", 0.0), getattr(state, "_cam_tilt", 0.0) or 0.0)


def home(state):
    """Where the camera starts, and goes back to (the pad's L): behind you out of doors, a room's own view in one."""
    if game_cam(state.game):   # (12-17: the game's own way, looking north as its camera does)
        return 0.0
    return goal(face8(state)) % 360 if _place(state) == "out" and not fixed(state.game, getattr(state, "area_key", None)) else 0.0


def reset(state):
    """The camera put back: behind you, its own tip and distance."""
    if free(state):
        state._cam_swing, state._cam_tilt = home(state), 0.0
        state.game.__dict__["_cam_far"] = 1.0
    else:
        state._cam_swing = state._cam_tilt = 0.0


def look(state, face):
    """The camera turned at once to look along face (a run's start line)."""
    if free(state):
        recall(state, state.game)
        state._cam_swing, state._cam_swing_shown = goal(face) % 360, None


def wheel(state, notches):
    """The wheel turned: up (notches > 0) comes nearer, down goes back."""
    g = state.game.__dict__
    lo, hi = FAR_RANGE
    g["_cam_far"] = max(lo, min(hi, float(g.get("_cam_far", 1.0)) * WHEEL ** -notches))


def next_distance(state):
    """The pad's R3: the next of DISTANCES, from whichever is nearest now."""
    g = state.game.__dict__
    at = min(range(len(DISTANCES)), key=lambda i: abs(DISTANCES[i] - float(g.get("_cam_far", 1.0))))
    g["_cam_far"] = DISTANCES[(at + 1) % len(DISTANCES)]


def distance(state, indoor=False):
    """How far back the camera is drawn, times the place's own distance; eased after the wheel."""
    if state is None or not free(state):
        return 1.0
    scene = getattr(state, "_cam_focus", None)   # (a scene's own view: its own distance)
    want = 1.0 if scene else float(state.game.__dict__.get("_cam_far", 1.0))
    if indoor:
        want = min(want, FAR_ROOM[1])
    cur = getattr(state, "_cam_far_shown", None)
    cur = want if cur is None or abs(want - cur) < 0.004 else cur + (want - cur) * 0.3
    state._cam_far_shown = cur
    return cur


def view_yaw(state):
    """The yaw of the view on screen now, everything in it (a room's own turn too)."""
    y = getattr(state, "_dl_yaw", None) if hasattr(state, "run") else getattr(state, "_live_yaw", None)
    return float(y if y is not None else getattr(state, "_cam_swing", 0) or 0)


def by_screen(way, yaw_deg):
    """A way on screen (sx, sy) -> (x, z) on the map, as long: up goes away from a camera looking along yaw_deg."""
    a = math.radians(yaw_deg)
    sx, sy = way
    return sx * math.cos(a) + sy * math.sin(a), -sx * math.sin(a) + sy * math.cos(a)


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
    if e.type == pygame.MOUSEWHEEL:   # (12-16: the camera nearer or further; a pad's made-up wheel is for lists)
        if not live or getattr(e, "pad", False) or not free(state, game):
            return False
        wheel(state, float(getattr(e, "precise_y", 0) or e.y))
        return True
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
    if getattr(state, "_cam_focus", None):   # (a scene's own view)
        return 0.0
    return float(getattr(state, "_cam_tilt", 0.0) or 0.0)


def swung(state, game):
    """The yaw (degrees) the camera is turned by now, eased toward the chosen quarter; 0 where it can't turn."""
    if free(state, game):
        recall(state, game)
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
    if way and any(way) and free(state, game):   # (any angle: the nearest of the 8 ways)
        vx, vz = by_screen(way, view_yaw(state))
        k = int(round(math.atan2(vz, vx) / (math.pi / 4))) % 8
        return [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)][k]
    return key_way(look_face(state, game), way) if way and any(way) else way
