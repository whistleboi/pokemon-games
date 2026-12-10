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


def tint_for(game, area, town_map=None, room=None):
    """(r, g, b) multipliers if this map is at night now, else None."""
    if room:
        return None
    flags = _flags(game)
    own = (town_map or {}).get("night_tint") if isinstance(town_map, dict) else None
    if isinstance(own, dict) and own.get("flag") and flags.get(own["flag"]):
        return _colour(own)
    for r in rules(game):
        if area in (r.get("maps") or ()) and r.get("flag") and flags.get(r["flag"]):
            return _colour(r)
    return None


def of_state(state):
    """tint_for a walk-town state (its area, map and room)."""
    return tint_for(state.game, getattr(state, "area_key", None), getattr(state, "town_map", None),
                    getattr(state, "room", None))


def dress(state, cam):
    """The live camera with the night on it (cam unchanged by day)."""
    t = of_state(state)
    if t and isinstance(cam, dict):
        cam["night"] = t
    return cam


def overlay(screen, rect, tint):
    """The flat map's night: rect multiplied by the tint."""
    if not tint:
        return
    s = pygame.Surface(rect.size)
    s.fill(tuple(max(0, min(255, int(round(k * 255)))) for k in tint))
    screen.blit(s, rect.topleft, special_flags=pygame.BLEND_MULT)
