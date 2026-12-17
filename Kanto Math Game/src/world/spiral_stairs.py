"""The past Elite Four's stairs wind round the room up to the arena (Pokemon White): step on and you are walked along them,
the camera circling with you, as the game does (12-17; the walk map went straight up through the air instead). A room's
"cocoons" entry with a path: "x,y,u": [room, x, y, face, condition or None, [[x, y, height], ...]]. Drawn in the live 3D
view by a scene's glide (scene_glide.py); walk_town ticks it."""
import math

from src.world import scene_glide as _sg

FEWEST, MOST, PACE = 120, 420, 7   # (frames for a whole climb; frames a tile between)


def start(state, c):
    gl = {"pts": [(float(p[0]), float(p[1])) for p in c[5]], "hs": [float(p[2]) for p in c[5]], "g": {}, "t": 0, "h0": 0.0, "h1": 0.0}
    gl["seg"] = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(gl["pts"], gl["pts"][1:])]
    gl["total"] = sum(gl["seg"])
    gl["n"] = int(max(FEWEST, min(MOST, gl["total"] * PACE)))
    ring = gl["pts"][3:-5]
    gl["mid"] = ((min(p[0] for p in ring) + max(p[0] for p in ring)) / 2, (min(p[1] for p in ring) + max(p[1] for p in ring)) / 2)
    state.walk_goal = None
    state._glide = gl
    state._ride = {"stairs": True, "to": (int(c[1]), int(c[2])), "face": {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}.get(c[3], (0, -1))}


def tick(state):
    gl, r = state._glide, state._ride
    gl["t"] += 1
    state.facing = _sg.way(gl)
    if gl["t"] >= gl["n"]:
        state._glide = state._ride = None
        state.player = state.anim_from = state.partner = state.partner_from = r["to"]
        state.facing = r["face"]
        state.anim = 0
        state._remember()


def yaw(state):
    """The camera's turn, degrees: always outside the stair, looking in at you and the arena; square on at both ends."""
    gl, r = getattr(state, "_glide", None), getattr(state, "_ride", None)
    if not gl or not r or not r.get("stairs"):
        return 0.0
    x, y = _sg.feet(gl)
    a = math.degrees(math.atan2(x - gl["mid"][0], y - gl["mid"][1]))
    ends = min(1.0, _sg.frac(gl) * 12, (1 - _sg.frac(gl)) * 12)
    return a * ends
