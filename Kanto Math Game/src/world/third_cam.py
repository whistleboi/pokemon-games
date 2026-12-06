"""The camera behind your back in every live 3D place (12-06, Jordan, after playing Kalos and Hisui: "the camera does not
stay behind the player's back in a 3rd person ... if the camera needs to come down at a better angle and move further
back, that is ok"; Legends Z-A's and Legends: Arceus's over-the-shoulder views as the picture).

- The camera (live3d.play_cam, live3d.THIRD) sits low behind you and swings round, a little at a time, to the way you face.
- The arrows go by where you face, as in Kalos's Hyperspace (12-01): up walks on, left / right turn that way and walk,
  down turns round. A tapped spot is walked to as before.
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
    """An arrow (a way on screen) -> the way to walk on the map: up on, down back round, left / right turned."""
    if not way or not any(way):
        return way
    fx, fy = face if face and any(face) else (0, -1)
    return {(0, -1): (fx, fy), (0, 1): (-fx, -fy), (-1, 0): (fy, -fx), (1, 0): (-fy, fx)}.get(tuple(way), tuple(way))


def facing(face, yaw_deg):
    """A map facing as the camera at yaw_deg shows it, to the nearest of four (behind you: your back, (0, -1))."""
    if not face or not any(face):
        return face
    a = math.radians(yaw_deg or 0.0)
    wx, wz = face
    dx, dy = wx * math.cos(a) - wz * math.sin(a), wx * math.sin(a) + wz * math.cos(a)
    return (1 if dx > 0 else -1, 0) if abs(dx) >= abs(dy) else (0, 1 if dy > 0 else -1)
