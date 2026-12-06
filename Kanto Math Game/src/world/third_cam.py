"""The camera behind your back in every live 3D place (12-06, Jordan, after playing Kalos and Hisui: "the camera does not
stay behind the player's back in a 3rd person ... if the camera needs to come down at a better angle and move further
back, that is ok"; Legends Z-A's and Legends: Arceus's over-the-shoulder views as the picture).

- The camera (live3d.play_cam, live3d.THIRD) sits low behind you and swings round, a little at a time, to the way you face.
- The arrows go by where you face, as in Kalos's Hyperspace (12-01): up walks on, left / right turn that way and walk,
  down turns round; two held together walk the diagonal between them (12-06, Jordan: "pressing left+up would move
  diagonally forward to the left") - you keep facing ahead, and never cut a wall's corner. A tapped spot is walked to.
- Everyone on the map is drawn facing the way they face as this camera sees them (facing()): you, from behind.
Used by walk_town (towns, Hisui's and Kalos's areas) and dungeon_live (routes and caves)."""
import math

TURN = 0.16   # (how far the camera swings toward behind you each frame)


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
