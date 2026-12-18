"""One-way drops between two maps (12-18, Jordan on Paldea's held crossings: "Drop down, can't climb").

Where two maps meet a cliff apart (both of Scarlet's scenes draw both levels there), you may hop down off the high side's
edge to the lower map, as in Scarlet; walking up from below is shut - go round by the path, or climb on Koraidon /
Miraidon once it can (hms HM_ROCK_CLIMB: pd_ride_climb). The list is written by dev/tools/paldea_seam_fix.py drops,
measured by dev/tools/paldea_lockdown.py: assets/3d/paldea/_cliffs.json "_seams" [[high map, x, y, low map, x, y, metres]]
(town-map keys, each map's own edge tile; beside the drops inside one scene, [x, y, dx, dy, metres] per scene).
"""
import json

FILES = {"PALDEA": "assets/3d/paldea/_cliffs.json"}
_UP = {}   # region -> {(low map, x, y): (high map, x, y, metres)}


def _ups(region):
    if region not in _UP:
        up = {}
        try:
            for r in json.load(open(FILES[region], encoding="utf-8")).get("_seams", []):
                up[(r[3], int(r[4]), int(r[5]))] = (r[0], int(r[1]), int(r[2]), float(r[6]))
        except (KeyError, OSError, ValueError):
            pass
        _UP[region] = up
    return _UP[region]


def climb(story, area_key, at, target, to=None):
    """(high map, x, y, metres) when leaving area_key by its edge tile at toward target climbs a cliff, else None.
    to: the edge tile's partner on target (its "edge_to"); a crossing that lands elsewhere is not this one."""
    region = str(story.get_current_region()).upper()
    if region not in FILES:
        return None
    hit = _ups(region).get((area_key, int(at[0]), int(at[1])))
    if hit is None or hit[0] != target or (to is not None and tuple(to) != hit[1:3]):
        return None
    return hit


def shut(story, area_key, at, target, to=None):
    """Words to say when the way up is shut, or None (not a cliff, or your ride climbs it)."""
    if climb(story, area_key, at, target, to) is None:
        return None
    from src.world import hms
    if hms.usable(story, "HM_ROCK_CLIMB"):
        return None
    return "It's too steep to climb here. Go round, or find a way up."
