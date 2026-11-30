"""Walking on walls and ceilings (Platinum's Distortion World, 11-29).

A floor's "gravity" key marks the tiles that are a wall or a ceiling: {"x,y": "west" | "east" | "ceiling"}. Platinum's own
surfaces (fielddata/tornworld/tw_arc.narc: each floor's floating platforms, kind West Wall / East Wall / Ceiling, and the
jump points where you step from the floor onto them), laid out beside the floor they rise from as a box unfolds.

Standing on one, the whole view turns - a quarter turn for a wall, a half turn for the ceiling - so the surface you are on
is the ground and the floor you left stands up as a wall, as Platinum's camera turns with you. You stay upright on the
screen, and the arrow keys (and taps) go the way they point on the screen.

Directions are (dx, dy) on the map, y down. A turn of q quarter turns anticlockwise (pygame.transform.rotate's way) takes a
map direction d to the screen direction rot(d, q).
"""
import math

import pygame

QUARTERS = {"west": 3, "east": 1, "ceiling": 2}   # (a west wall: the floor lies east of it, so east is drawn down; an east wall the other way)
SPEED = 300.0   # (degrees a second: the turn as you step on or off)


def rot(d, q):
    """A map direction (dx, dy) seen after q quarter turns anticlockwise."""
    x, y = d
    for _ in range(q % 4):
        x, y = y, -x
    return x, y


def side_at(floor_art, tile):
    g = (floor_art or {}).get("gravity") or {}
    return g.get(f"{tile[0]},{tile[1]}")


def quarters_at(floor_art, tile):
    return QUARTERS.get(side_at(floor_art, tile), 0)


def _norm(a):
    a = (a + 180.0) % 360.0 - 180.0
    return 180.0 if a == -180.0 else a


def tick(state, q):
    """Turn the view toward q quarter turns; -> the angle now (degrees, anticlockwise). Kept on the map state."""
    now = pygame.time.get_ticks()
    last = getattr(state, "_grav_t", None)
    state._grav_t = now
    cur = getattr(state, "_grav_deg", 0.0)
    goal = _norm(90.0 * q)
    diff = _norm(goal - cur)
    if goal == 180.0 and diff == -180.0:
        diff = 180.0
    step = SPEED * (min(100, now - last) / 1000.0 if last is not None else 1.0)
    if getattr(state, "_grav_snap", False) or abs(diff) <= step:   # (a check, or a new map: no turn to watch)
        cur = goal
    else:
        cur = cur + math.copysign(step, diff)
    state._grav_deg = cur
    return cur


def screen_way(way, q):
    """The arrow pressed (a screen direction) -> the way to walk on the map."""
    return rot(way, -q) if way else way


def spin_point(p, centre, deg):
    """Where point p lands when its picture is turned deg anticlockwise about centre (screen y down)."""
    a = math.radians(deg)
    dx, dy = p[0] - centre[0], p[1] - centre[1]
    return centre[0] + dx * math.cos(a) + dy * math.sin(a), centre[1] - dx * math.sin(a) + dy * math.cos(a)
