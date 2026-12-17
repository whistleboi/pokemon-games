"""night_tint.py - a story night over outdoor maps (12-10, region-paldea: the Mochi Mayhem epilogue's one night in Kitakami).

Data-driven, no engine edits per region:
  assets/data/night_tint.json   {"rules": [{"flag": "pd_mochi_night", "maps": [area keys], "tint": [r, g, b]}]}
  or a map entry's own key       "night_tint": {"flag": "...", "tint": [r, g, b]}
("tint" is optional: three 0-1 multipliers, NIGHT by default.) While the story flag is set, the map draws at night when
you are outdoors on it (never in its rooms):
  - live 3D: the camera carries cam["night"]; live3d.Scene.render multiplies the ground, models, people and sky (and any
    fog) by it, and leaves lamp glows and window panes at full brightness, so they read as lit;
  - flat: the map's frame gets a multiply overlay of the same colour (overlay()).
Flag not set, map not listed, or in a room: nothing changes. The region's story sets and clears the flag.

By the clock (12-14, the game-wide day / night, src/world/game_clock.py): a rule or map entry may name parts of the day
instead of, or as well as, a flag - "parts": ["evening", "night", "late_night"] - and tints the map then (with a flag
too: only while both hold). No region's rules use it yet; each region chooses its own maps and colours.

Rooms (12-14, Paldea: Penny's schoolyard battle at night): a rule or map entry may list rooms of its maps that take the
tint too - "rooms": ["schoolyard"] (room keys of the map's "rooms"). Every room not listed stays as it is.

Another air (12-17, Paldea's rift: the other timeline's Area Zero, the mist at the Crystal Pool): a rule may hold by
"when": [conditions] (flags, "not:flag", "world:..." - all of them) instead of a flag, and may carry, in the live view,
  "haze": {"color": [r, g, b], "near": t, "far": t, "land": 0-1, "sky": 0-1}   the air's colour, over the land from near
          to far (tiles) up to "land" of it, and over the sky by "sky"
  "fog": {"color", "near", "far"}                     in place of the map's own "fog3d" (a cave's dark in another colour)
  "around": [x, y, full, out]                         the haze only round this spot: whole within full tiles, none past out.
A rule with a haze or a fog and no "tint" leaves the light of the hour alone.
"""
import json
import os

import pygame

NIGHT = (0.36, 0.43, 0.74)   # (a dark blue: the green and red go first, as by moonlight)
DATA = os.path.join("data", "night_tint.json")
_RULES = {}   # {assets dir: [rule, ...]}


def rules(game=None):
    """The file's rules (cached per assets folder; [] if there is no file)."""
    root = getattr(getattr(game, "assets", None), "assets_dir", None) or "assets"
    if root not in _RULES:
        try:
            with open(os.path.join(root, DATA), encoding="utf-8") as f:
                _RULES[root] = list(json.load(f).get("rules") or [])
        except (OSError, ValueError):
            _RULES[root] = []
    return _RULES[root]


def _flags(game):
    return getattr(getattr(game, "story_manager", None), "story_flags", None) or {}


def _colour(rule):
    t = rule.get("tint")
    return tuple(float(k) for k in t[:3]) if t and len(t) >= 3 else NIGHT


def _holds(rule, flags, story=None):
    """The rule is on now: its flag set and / or the clock in one of its parts (it needs at least one of the two)."""
    flag, parts, when = rule.get("flag"), rule.get("parts"), rule.get("when")
    if not flag and not parts and not when:
        return False
    if when and (story is None or not story._boss_variant_met(when)):
        return False
    if flag and not flags.get(flag):
        return False
    if parts:
        from src.world import game_clock
        return game_clock.part() in parts
    return True


def tint_for(game, area, town_map=None, room=None):
    """(r, g, b) multipliers if this map (or, when listed in the rule's "rooms", this room of it) is at night now, else None."""
    r = rule_for(game, area, town_map, room, lambda r: r.get("tint") or not (r.get("haze") or r.get("fog")))
    return _colour(r) if r else None


def rule_for(game, area, town_map=None, room=None, want=lambda r: True):
    """The rule on now for this map (or room) that want() takes, else None."""
    flags, story = _flags(game), getattr(game, "story_manager", None)
    own = (town_map or {}).get("night_tint") if isinstance(town_map, dict) else None
    if isinstance(own, dict) and _here(own, room) and _holds(own, flags, story) and want(own):
        return own
    for r in rules(game):
        if area in (r.get("maps") or ()) and _here(r, room) and _holds(r, flags, story) and want(r):
            return r
    return None


def _room_of(state):
    """The room you are in (a town's, or a route map's: its later floors), or None outdoors."""
    floor = getattr(getattr(state, "run", None), "index", 0)
    return getattr(state, "room", None) or ("floor %s" % floor if floor else None)


def _here(rule, room):
    """Outdoors always; a room only when the rule lists it."""
    return not room or room in (rule.get("rooms") or ())


def of_state(state):
    """tint_for a walked state (its area, map and room); with no story night, the light of the hour (12-14,
    src/world/day_light.py: each region's own game's day / night)."""
    t = tint_for(state.game, getattr(state, "area_key", None), getattr(state, "town_map", None), _room_of(state))
    if t:
        return t
    from src.world import day_light
    return day_light.of_state(state)


def dress(state, cam):
    """The live camera with the night on it (cam unchanged by day)."""
    t = of_state(state)
    if t and isinstance(cam, dict):
        cam["night"] = t
    if isinstance(cam, dict):
        _air(state, cam)
    return cam


def _air(state, cam):
    """A rule's haze or fog on the camera."""
    r = rule_for(state.game, getattr(state, "area_key", None), getattr(state, "town_map", None), _room_of(state),
                 lambda r: r.get("haze") or r.get("fog"))
    if not r:
        return
    f, h = r.get("fog"), r.get("haze")
    if f:
        cam["fog"] = (tuple(f["color"]), float(f["near"]), float(f["far"]))
        if "clip" in cam:
            cam["clip"] = (cam["clip"][0], float(f["far"]) + 1.0)
    if h:
        k = 1.0
        if r.get("around"):
            x, y, full, out = r["around"]
            at = cam.get("target") or (x, 0, y)
            k = max(0.0, min(1.0, (out - ((at[0] - x) ** 2 + (at[2] - y) ** 2) ** 0.5) / max(0.1, out - full)))
            k = k * k * (3 - 2 * k)
        if k > 0:
            cam["haze"] = (tuple(h["color"]), float(h["near"]), float(h["far"]), float(h.get("land", 0.6)) * k, float(h.get("sky", 0.6)) * k)


_OVER = {}   # {size: the overlay surface} (one per frame size, refilled when the colour moves)


def overlay(screen, rect, tint):
    """The flat map's night: rect multiplied by the tint."""
    if not tint:
        return
    col = tuple(max(0, min(255, int(round(k * 255)))) for k in tint)
    s, was = _OVER.get(rect.size, (None, None))
    if s is None:
        if len(_OVER) > 4:
            _OVER.clear()
        s = pygame.Surface(rect.size)
    if was != col:
        s.fill(col)
    _OVER[rect.size] = (s, col)
    screen.blit(s, rect.topleft, special_flags=pygame.BLEND_MULT)
