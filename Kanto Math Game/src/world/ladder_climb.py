"""Climbing a ladder inside a building, seen through its cut-away front (12-06, Jordan: "the lighthouse climbing faces the
player and cuts away the front of the light house to show them climbing the ladder" - Poco Path's lighthouse, Scarlet).

A map's "climbs" (paldea_geo -> town_maps/paldea.py): {"x,y" of the door: {"step_on": [x, y], "ladder": [x, y],
"foot": h, "top": h, "yaw": camera yaw, "out": [x, y]}} - tiles (the feet, fractional) and heights in tiles, from the game
file's ladder_l_exit / ladder_lower / ladder_upper. In by the door: you walk to the ladder and climb it, the camera
standing back on the side you step on from and looking at you, everything between it and you cut away (live3d's "cut");
at the top the room (the lighthouse's top) comes in. Out of the room by that door: down the ladder, out of the door, and
on to "out" (clear of the beech by the door).

walk_town.py (towns) and dungeon.py / dungeon_live.py (routes: Poco Path, where the lighthouse is a floor of the area) ask
here: spec() / spec_in() at a door, start() / after_go(), tick() each frame, feet() / height() for where you are, cam()."""
import math

WALK = 36     # (frames: from the door to the foot of the ladder, and from there to the step)
CLIMB = 210   # (frames: up the ladder - about three and a half seconds, a lighthouse is tall)
CAM = {"pitch": 8.0, "dist": 9.0, "fov": 50.0, "cut_r": 9.0}


def spec(state, door):
    """The climb at this door of this town map, or None."""
    m = state.town_map if not getattr(state, "room", None) else None
    return spec_in(m, door)


def spec_in(m, door):
    return ((m or {}).get("climbs") or {}).get("%d,%d" % tuple(door))


def near_out(m, spot, reach=2):
    """(door, spec) of the climb whose door or way out is by spot (out of the room onto the route), else (None, None)."""
    for k, s in ((m or {}).get("climbs") or {}).items():
        d = tuple(int(v) for v in k.split(","))
        o = tuple(s.get("out") or d)
        if any(abs(spot[0] - t[0]) + abs(spot[1] - t[1]) <= reach for t in (d, o)):
            return d, s
    return None, None


def _h(state, x, y):
    f = getattr(state, "_live_height", None) or getattr(state, "_dl_height")
    return f(x, y)


def _path(state, s, door, down):
    """[(x, y, h, frames)] legs: the door -> the step -> the ladder's foot -> its top (or back)."""
    h0 = _h(state, *door)
    pts = [(door[0], door[1], h0, 0), (s["step_on"][0], s["step_on"][1], s["foot"], WALK),
           (s["ladder"][0], s["ladder"][1], s["foot"], WALK // 2), (s["ladder"][0], s["ladder"][1], s["top"], CLIMB)]
    if down:
        out = s.get("out") or list(door)
        legs = [(p[0], p[1], p[2]) for p in reversed(pts)]
        frames = [0] + [p[3] for p in reversed(pts[1:])] + [WALK]
        legs.append((out[0], out[1], _h(state, *out)))
        return [(x, y, h, f) for (x, y, h), f in zip(legs, frames)]
    return pts


def start(state, s, door, then=None, down=False, land=None):
    """Up (then: the room comes in at the top) or down (land(x, y): where you end, out of the door)."""
    state._climb = {"legs": _path(state, s, door, down), "n": 0, "spec": s, "then": then, "down": down,
                    "door": tuple(door), "land": land}
    state.walk_goal = None
    state.facing = (1, 0) if s.get("yaw", -90.0) == -90.0 else state.facing
    return True


def after_go(state, room, came):
    """Just out of a room by a door with a climb: down the ladder first."""
    if room is not None or not str(came).startswith("OUT:"):
        return
    door = tuple(int(v) for v in str(came)[4:].split(","))
    s = spec(state, door)
    if s:
        def land(x, y):
            state.player = state.anim_from = state.partner = state.partner_from = (x, y)
            state.anim = 0
            state._remember()
        start(state, s, door, down=True, land=land)


def _at(c):
    """(x, y, h, leg index, k in the leg) now."""
    n, legs = c["n"], c["legs"]
    for i in range(1, len(legs)):
        f = legs[i][3]
        if n < f:
            k = n / max(1, f)
            k = k if legs[i][2] != legs[i - 1][2] and legs[i][:2] == legs[i - 1][:2] else 0.5 - 0.5 * math.cos(math.pi * k)
            a, b = legs[i - 1], legs[i]
            return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, i, k
        n -= f
    x, y, h, _f = legs[-1]
    return x, y, h, len(legs) - 1, 1.0


def total(c):
    return sum(l[3] for l in c["legs"])


def feet(c):
    x, y, _h, _i, _k = _at(c)
    return x, y


def height(c):
    return _at(c)[2]


def climbing(c):
    """On the ladder itself (not walking to or from it)."""
    _x, _y, _h, i, _k = _at(c)
    a, b = c["legs"][i - 1], c["legs"][i]
    return a[:2] == b[:2] and a[2] != b[2]


def tick(state):
    c = state._climb
    c["n"] += 1
    if c["n"] < total(c):
        return
    state._climb = None
    x, y, _h, _f = c["legs"][-1]
    if c["down"]:
        state.facing = (0, -1)
        if c["land"]:
            c["land"](int(round(x)), int(round(y)))
    if c["then"]:
        c["then"]()


def cam(state, sc, live3d):
    """The camera for the climb: back on the step-on side, looking at you, the building's near side cut away."""
    c = state._climb
    x, y, h, _i, _k = _at(c)
    s = c["spec"]
    yaw = float(s.get("yaw", -90.0))
    state._dl_yaw = state._live_yaw = yaw   # (everyone drawn as this camera sees them: you, from behind on the ladder)
    px, pz = x + 0.5, sc.wz(x, y) + 0.5
    cm = live3d.follow(px, h + 1.2, pz, CAM["pitch"], CAM["dist"], yaw, CAM["fov"])
    a = math.radians(yaw)
    lx, lz = s["ladder"][0] + 0.5, sc.wz(*s["ladder"]) + 0.5
    cm["cut"] = {"c": (lx, lz), "n": (math.sin(a), math.cos(a)), "r": CAM["cut_r"], "lo": float(s["foot"]) + 0.3}
    cm["sky"] = True
    return cm
