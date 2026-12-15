"""A scene's "you" step may glide (12-14, first for Kalos's rides: the vines, the grind rails, the bike drops, the ice
slide): {"you": [[x, y], ...], "glide": {...}} carries you smoothly through the stops in the live 3D view - straight
from stop to stop (over gaps, diagonally), at a height of its own - instead of a step at a time. On the flat map the
steps are as before. src/dungeon/npc.py starts it; walk_town / dungeon hold it (npc_glide, npc_glide_at, npc_glide_end)
and ask here for your feet and height.

The glide's keys:
  "pace":  frames a tile (default 4).
  "lift":  tiles above the ground (a grind rail's top).
  "span":  true - the height runs straight from the start's ground to the end's, whatever lies under the way (a vine
           over a drop, a slide over the pit); else the ground under you all the way (a rail, a hill).
  "arc":   tiles added at the middle, falling away to the ends (a vine's swing: negative dips, positive leaps).
  "top":   a height (tiles) to hold the whole way (a bridge whose top the ground below doesn't have).
  "rail":  true - on the highest surface the scene has at each stop's tile (a grind rail's top, sloping as it does),
           blended between stops."""
import math


def start(state, me, stops, g, ground, top=None):
    """Begin a glide from me through stops; ground(fx, fy) the ground's height there, top(x, y) the scene's highest
    surface on a tile (None: none). The frames it takes."""
    pts = [(float(me[0]), float(me[1]))] + [(float(s[0]), float(s[1])) for s in stops]
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    if total <= 0:
        return 0
    n = max(1, int(round(total * float(g.get("pace") or 4))))
    state._glide = {"pts": pts, "seg": seg, "total": total, "n": n, "t": 0, "g": dict(g),
                    "h0": ground(*pts[0]), "h1": ground(*pts[-1]), "ground": ground}
    if g.get("rail"):
        hs = []
        for p in pts:
            v = top(int(round(p[0])), int(round(p[1]))) if top else None
            hs.append(ground(*p) if v is None else v)
        state._glide["hs"] = hs
    return n


def frac(gl):
    return min(1.0, gl["t"] / float(gl["n"]))


def feet(gl):
    """(fx, fy) now."""
    d = frac(gl) * gl["total"]
    pts = gl["pts"]
    for (a, b), s in zip(zip(pts, pts[1:]), gl["seg"]):
        if d <= s or b == pts[-1]:
            u = min(1.0, d / s) if s else 1.0
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        d -= s
    return pts[-1]


def way(gl):
    """The way you face now (dx, dy), from the leg you're on."""
    d = frac(gl) * gl["total"]
    pts = gl["pts"]
    for (a, b), s in zip(zip(pts, pts[1:]), gl["seg"]):
        if d <= s or b == pts[-1]:
            dx, dy = b[0] - a[0], b[1] - a[1]
            return ((1 if dx > 0 else -1), 0) if abs(dx) >= abs(dy) else (0, (1 if dy > 0 else -1))
        d -= s
    return (0, 1)


def height(gl):
    g, f = gl["g"], frac(gl)
    if g.get("top") is not None:
        base = float(g["top"])
    elif gl.get("hs"):
        d, base = f * gl["total"], gl["hs"][-1]
        for i, s in enumerate(gl["seg"]):
            if d <= s:
                u = d / s if s else 1.0
                base = gl["hs"][i] + (gl["hs"][i + 1] - gl["hs"][i]) * u
                break
            d -= s
    elif g.get("span"):
        base = gl["h0"] + (gl["h1"] - gl["h0"]) * f
    else:
        base = gl["ground"](*feet(gl))
    return base + float(g.get("lift") or 0.0) + float(g.get("arc") or 0.0) * math.sin(math.pi * f)


def is_you(gl, fx, fy):
    f = feet(gl)
    return abs(f[0] - fx) < 1e-6 and abs(f[1] - fy) < 1e-6
