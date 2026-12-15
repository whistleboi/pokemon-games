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
    return out


def props(state, sc, h):
    if getattr(state, "room", None) != "gym":
        return []
    flags = state.game.story_manager.story_flags
    if state.area_key == "SHALOUR_CITY":
        return _shalour(state, flags)
    if state.area_key == "SNOWBELLE_CITY":
        return _snowbelle(state, flags)
    return []
