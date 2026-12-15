"""day_light.py - the light through the day on walked outdoor maps (12-14, Systems 2; Dev Map DN, Jordan: "Engine + Johto
first", and a gentle cycle for regions whose games have none).

One clock (src/world/game_clock.now()); each region's light from its own game, as data in assets/data/day_light.json:
  {"JOHTO": {"keys": [[minute of the day, [r, g, b]], ...]}, "GENTLE": {...}, "KANTO": {"use": "GENTLE"}}
  or keys by season, {"UNOVA": {"seasons": {"SPRING": [...], "SUMMER": ..., "AUTUMN": ..., "WINTER": ...}}} (Black 2's
  light moves with the season; src/world/seasons.current_season picks it, as the month does for Unova's seasons).
The [r, g, b] are multipliers of the map's own picture, which is the game's midday look (1, 1, 1 = as drawn). Between keys the
light is blended, round midnight too, so it changes little by little and never jumps. A region with no entry stays as drawn.

Where it shows: outdoors only - not in a room, not in an indoor 3D scene, not in a cave or building by the area's battle look
(STORY_PROGRESSION battle_type cave / indoor / distortion). A story night (src/world/night_tint.py: Paldea's Mochi night)
wins over it. Drawn the way the story night is: live 3D multiplies the scene by it and keeps lamps and lit windows at full
(cam["night"]), the flat maps get a multiply overlay. story_manager.day_night = False -> always as drawn.

Each region's light is its own tip: Johto's from SoulSilver (kanto_handoff/johto_map_tools/j_day_light.py), Sinnoh's from
Platinum (sinnoh_map_tools/s_day_light.py, the same table), Unova's from Black 2 by season (unova_map_tools/u_day_light.py)."""
import json
import os

DATA = os.path.join("data", "day_light.json")
DAY = (1.0, 1.0, 1.0)
INSIDE = {"cave", "indoor", "inside", "distortion"}   # (STORY_PROGRESSION battle_type: under a roof or underground)
_DATA = {}   # {assets dir: the file}


def data(game=None):
    root = getattr(getattr(game, "assets", None), "assets_dir", None) or "assets"
    if root not in _DATA:
        try:
            with open(os.path.join(root, DATA), encoding="utf-8") as f:
                _DATA[root] = json.load(f)
        except (OSError, ValueError):
            _DATA[root] = {}
    return _DATA[root]


def entry(game, region):
    """The region's light (its keys), following a "use" to a shared one; None if it has none."""
    d = data(game)
    e = d.get(str(region or "").upper())
    for _ in range(3):
        if isinstance(e, dict) and e.get("use"):
            e = d.get(e["use"])
    return e if isinstance(e, dict) and (e.get("keys") or e.get("seasons")) else None


def keys_of(e, t=None, area=None):
    """An entry's keys: the area's set (an entry by area: "sets" by name, "maps" map key -> set name; Hisui's light by
    Legends: Arceus area), else its own, or (an entry by season) the season of t's date or today's."""
    s = (e.get("sets") or {}).get((e.get("maps") or {}).get(str(area or "")))
    if s:
        return s
    if e.get("seasons"):
        from src.world import seasons
        date = t.date() if hasattr(t, "date") and callable(t.date) else None
        return e["seasons"].get(seasons.current_season(date)) or next(iter(e["seasons"].values()))
    return e["keys"]


def at(keys, minute):
    """The light at a minute of the day (0-1440) from [[minute, [r, g, b]], ...], blended, wrapping round midnight."""
    ks = sorted((float(m) % 1440, tuple(float(c) for c in v)) for m, v in keys)
    if not ks:
        return DAY
    minute = float(minute) % 1440
    after = next((i for i, (m, _v) in enumerate(ks) if m > minute), 0)
    m1, v1 = ks[after]
    m0, v0 = ks[after - 1]
    span = (m1 - m0) % 1440 or 1440
    k = ((minute - m0) % 1440) / span
    return tuple(a + (b - a) * k for a, b in zip(v0, v1))


def _minute(t=None):
    from src.world import game_clock
    if isinstance(t, (int, float)):
        return float(t)
    t = t or game_clock.now()
    return t.hour * 60 + t.minute + t.second / 60


def _on(game):
    """story_manager.day_night False keeps every map as drawn (the checks' switch; no Options row yet)."""
    return getattr(getattr(game, "story_manager", None), "day_night", True) is not False


def outdoors(game, area):
    """The area is out under the sky by its battle look (not a cave or a building)."""
    try:
        sp = (game.loader.area_data.get("STORY_PROGRESSION", {}) or {}).get(area) or {}
    except AttributeError:
        sp = {}
    return str(sp.get("battle_type") or "").lower() not in INSIDE


def light(game, region, area=None, t=None):
    """(r, g, b) multipliers for an outdoor map now (or at t: a datetime or a minute of the day), None when it is as drawn."""
    if not _on(game):
        return None
    e = entry(game, region)
    if not e:
        return None
    if area is not None and not outdoors(game, area):
        return None
    c = at(keys_of(e, t, area), _minute(t))
    return None if all(abs(k - 1.0) < 0.004 for k in c) else c


def _region(game, area):
    try:
        return game.story_manager.area_region(area)
    except Exception:
        try:
            return game.story_manager.get_current_region()
        except Exception:
            return None


def of_state(state, t=None):
    """The light for a walked state (a town's or a route's): None in a room, an indoor scene, a cave or by day."""
    if getattr(state, "room", None):
        return None
    for name in ("_dl_live", "_live"):   # (the route walker's / the town walker's 3D scene: an indoor one has no sky)
        fn = getattr(state, name, None)
        if callable(fn):
            try:
                live = fn()
            except Exception:
                live = None
            if live and getattr(live[0], "indoor", False):
                return None
            break
    game = state.game
    area = getattr(state, "area_key", None) or getattr(getattr(game, "story_manager", None), "current_area_key", None)
    return light(game, _region(game, area), area, t)
