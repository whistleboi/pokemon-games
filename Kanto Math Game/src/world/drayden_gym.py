"""Drayden's Gym, Opelucid City (Black 2; Jordan 11-30: "Rebuild levels stacked"): the four levels stand up the wall in
front of Black 2's white dragon (assets/3d/unova/121.npz, kanto_handoff/unova_map_tools/drayden_gym.py), and a black dragon
head waits under each lift pad (the room's "links"). Step on its arrow pad and the head carries you up or down to the
far pad's level, the camera riding with you, instead of the warp panel's fade.

walk_town.py asks here: props() for the heads to draw, start() when you step on a pad, tick() each frame of the ride,
feet() / height() for where you are on it."""
import math

AREA, ROOM = "OPELUCID_CITY", "gym"
PROP = "121_head"
FRAMES = 54   # (the ride, frames: about a second)


def here(state):
    """True in the Gym's room, in its live 3D view (the heads are 3D models)."""
    if getattr(state, "area_key", None) != AREA or getattr(state, "room", None) != ROOM:
        return False
    try:
        return bool(state._live())
    except Exception:
        return False


def start(state, pad, far):
    """You stepped on `pad`: ride its head to `far` (True), or False (not here: the usual warp)."""
    if not here(state):
        return False
    h0, h1 = state._live_height(*pad), state._live_height(*far)
    state._dride = {"n": 0, "pad": pad, "far": far, "h0": h0, "h1": h1}
    state.walk_goal = None
    return True


def _k(r):
    t = min(1.0, r["n"] / FRAMES)
    return 0.5 - 0.5 * math.cos(math.pi * t)   # (eased: it lifts off, glides, settles)


def feet(r):
    """Where you stand on the moving head now (grid, fractional)."""
    k = _k(r)
    (ax, ay), (bx, by) = r["pad"], r["far"]
    return ax + (bx - ax) * k, ay + (by - ay) * k


def height(r):
    k = _k(r)
    return r["h0"] + (r["h1"] - r["h0"]) * k


def tick(state):
    """One frame of the ride; at its end you stand on the far pad's level."""
    r = state._dride
    r["n"] += 1
    if r["n"] >= FRAMES:
        state._dride = None
        state.player = state.anim_from = state.partner = state.partner_from = r["far"]
        state.anim = 0
        state._remember()


def props(state, sc, h):
    """[(prop, (x, y, z), flip)]: a head under each lift pad; the one carrying you where you are."""
    if not here(state):
        return []
    from src.dungeon import live3d
    p = live3d.prop(state.game, PROP)
    if p is None:
        return []
    r = getattr(state, "_dride", None)
    out = []
    for pad in getattr(state, "links", {}):
        if r and pad == r["pad"]:
            continue
        out.append((p, (pad[0] + 0.5, h(*pad), sc.wz(*pad) + 0.5), False))
    if r:
        fx, fy = feet(r)
        out.append((p, (fx + 0.5, height(r), sc.wz(fx, fy) + 0.5), False))
    return out
