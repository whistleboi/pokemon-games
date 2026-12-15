"""Kalos's Gym puzzles' moving parts in the live 3D view (12-14, ROADMAP_KALOS gap G7): X's own models, which X keeps out
of its map blocks (kanto_handoff/kalos_map_tools/xgymparts.py: assets/3d/unova/prop_xy_<gym>_*.npz), moved as X moves them,
over the tile rules batch 15 already walks (dev/builders/town_maps/kalos.py "Gym puzzles").

- Shalour (Korrina): the rail walls stand sunk under the floor and rise, a section at a time, as the roller skaters are
  beaten - the west rail from the ring in, the k-th section once any k skaters are; the east side's and the rail to the
  entrance once all four are (the same flags as the barred tiles: gym_trainer_SHALOUR_CITY_1..4).
- Snowbelle (Wulfric): the four turntables, each turned the way its flag points (xy_snowbelle_turn_<k>), and turning half
  round when its switch is stepped on.
props(state, sc, h) -> [(prop, (x, y, z), flip[, (yaw, tilt, scale)])], walk_town's live view (as galar_teacup's)."""
from src.dungeon import live3d

RISE = 126.976 / 18.0   # (X's L / R bones sit this far down till its animation lifts them: tiles)
LIFT = 0.35             # (tiles a frame, rising)
TURN = 9.0              # (degrees a frame, turning)

# Shalour: X's Gym centre, in the room's own tiles (X's zone 175 at the room's "at" 9, 14: X's centre 40, 40)
SHALOUR_AT = (31.0, 0.0, 26.0)
SKATERS = ["gym_trainer_SHALOUR_CITY_%d" % n for n in range(1, 5)]
# (the west rail's sections from the ring in: section k is X's wall 4 - k; the east sides and the entrance's rail last)
SHALOUR_WEST = ["xy_shalour_wall04_L", "xy_shalour_wall03_L", "xy_shalour_wall02_L", "xy_shalour_wall01_L"]
SHALOUR_LAST = ["xy_shalour_wall04_R", "xy_shalour_wall03_R", "xy_shalour_wall02_R", "xy_shalour_wall01_R", "xy_shalour_wall05_sunk"]


def _ease(state, key, target, step):
    """The part's shown value moving toward its target a step a frame (its first sight: already there)."""
    now = state.__dict__.setdefault("_g7_parts", {})
    v = now.get(key, target)
    v = target if abs(target - v) <= step else v + (step if target > v else -step)
    now[key] = v
    return v


def _shalour(state, flags):
    beaten = sum(1 for f in SKATERS if flags.get(f))
    ox, oy, oz = SHALOUR_AT
    out = []
    hub = live3d.prop(state.game, "xy_shalour_hub")
    if hub is not None:
        out.append((hub, (ox, oy, oz), False))
    for name, up in [(n, beaten >= k + 1) for k, n in enumerate(SHALOUR_WEST)] + [(n, beaten >= 4) for n in SHALOUR_LAST]:
        p = live3d.prop(state.game, name)
        if p is not None:
            out.append((p, (ox, oy + _ease(state, name, RISE if up else 0.0, LIFT), oz), False))
    return out


# Snowbelle: the four turntables at their hubs (room tiles; X's zone 226 at the room's "at" 9, 0), in the order of
# batch 15's flags xy_snowbelle_turn_0..3, and the way each points with its flag down (degrees about the upright)
SNOWBELLE = [("xy_snowbelle_red", (3.5, 49.5), 0.0), ("xy_snowbelle_blue", (19.5, 49.5), 0.0),
             ("xy_snowbelle_yellow", (3.5, 37.5), 0.0), ("xy_snowbelle_green", (19.5, 37.5), 0.0)]


def _snowbelle(state, flags):
    out = []
    for k, (name, (x, z), home) in enumerate(SNOWBELLE):
        p = live3d.prop(state.game, name)
        if p is not None:
            yaw = _ease(state, name, home + (180.0 if flags.get("xy_snowbelle_turn_%d" % k) else 0.0), TURN)
            out.append((p, (x, 0.0, z), False, (yaw, 0.0, 1.0)))
    if state.game.story_manager.has_badge("ICEBERG"):   # (Wulfric beaten: the icy slide across the pit, X's own (a/1/7/4
        slide = live3d.prop(state.game, "xy_snowbelle_slide")   #  part 33, gym08_gc_hashi01), two of its 30-tile runs
        if slide is not None:                                   #  end to end down the east lane, its top at the floors' 10)
            for z0 in SLIDE_RUNS:
                out.append((slide, (SLIDE_X, SLIDE_Y, z0), False))
    return out


# (the slide: X's run, 30 tiles at X's own size - a slab 2.4 wide, its top 8.7 up - laid twice down the east lane, col 14,
#  from Wulfric's floor (row 17) to the entrance's (row 69) over the pit; its z 14.6..44.6 from the run's own origin)
SLIDE_X, SLIDE_Y = 14.5, 10.0 - 8.7
SLIDE_RUNS = [17.0 - 14.6, 39.5 - 14.6]


# Coumarine: X's rope (a/1/4/7 part 6, gym04_gc_xrope, read by kalos_map_tools/xcgfx.py), posed at 12 steps of its own
# sway (xrope_R, 60 frames): prop_xy_coumarine_rope_0..11. One hangs over each of batch 15's four vines (their two ends,
# room tiles), its top ROPE above the higher end - you swing on it (the scenes' glide "vine": k), and it tips after you.
VINES = [((63, 81), (71, 74)), ((76, 68), (77, 66)), ((78, 62), (77, 52)), ((70, 46), (57, 71))]
ROPE = 99.93 / 18.0 + 1.2   # (the rope's length, its bones', in tiles; you hang a little below its end)
ROPE_FRAMES = 12


def _coumarine(state, h):
    import math
    import pygame
    out = []
    gl = getattr(state, "_glide", None)
    k_on = gl["g"].get("vine") if gl else None
    sway = (pygame.time.get_ticks() // 83) % ROPE_FRAMES
    for k, (a, b) in enumerate(VINES):
        ax, az = (a[0] + b[0]) / 2.0 + 0.5, (a[1] + b[1]) / 2.0 + 0.55
        top = max(h(*a), h(*b)) + ROPE
        if k == k_on:   # (swinging on it: the rope tipped toward you, held still)
            from src.world import scene_glide as _sg
            fx, fy = _sg.feet(gl)
            dx, dz = fx + 0.5 - ax, fy + 0.55 - az
            d = math.hypot(dx, dz)
            drop = max(0.5, top - _sg.height(gl) - 1.0)
            yaw = math.degrees(math.atan2(-dx, -dz)) if d > 1e-6 else 0.0
            tilt = math.degrees(math.atan2(d, drop))
            p = live3d.prop(state.game, "xy_coumarine_rope_0")
            if p is not None:
                out.append((p, (ax, top, az), False, (yaw, tilt, 1.0)))
            continue
        p = live3d.prop(state.game, "xy_coumarine_rope_%d" % ((sway + 3 * k) % ROPE_FRAMES))
        if p is not None:
            out.append((p, (ax, top, az), False))
    return out


def props(state, sc, h):
    if getattr(state, "room", None) != "gym":
        return []
    flags = state.game.story_manager.story_flags
    if state.area_key == "COUMARINE_CITY":
        return _coumarine(state, h)
    if state.area_key == "SHALOUR_CITY":
        return _shalour(state, flags)
    if state.area_key == "SNOWBELLE_CITY":
        return _snowbelle(state, flags)
    return []
