"""Letting go of the area you've left (12-14, the hub, from the Checks branch's find: a map's floors, art, people and
views hold each other in reference cycles that Python's own collector reached late - about 70 MB more per area, so a
long session walking area to area kept growing; on a phone that matters).

game.change_state calls left(game, old, new). When you arrive in a different area (a map or a walked town, by any
way in), a full collection frees the old one's cycles, during the screen's crossfade where a short pause doesn't show.
Rate-limited: with psutil, only once memory has grown GROW_MB since the last; without it (phones), every EVERY areas.
game.area_gc = False turns it off (the memory check measures both ways).
"""
import gc
import time

GROW_MB = 150
EVERY = 3

_last = {}          # ("area": the last area arrived in, "mb": memory after the last collection, "n": areas since)
collections = 0
spent_ms = 0


def _mem():
    try:
        import psutil
        return psutil.Process().memory_info().rss // 2**20
    except Exception:
        return None


def _area_of(state):
    """The area a walking state stands in (None for battles, menus, scenes)."""
    if state is None:
        return None
    if hasattr(state, "run") and hasattr(state, "area_key"):
        return ("map", state.area_key)
    if hasattr(state, "grid") and hasattr(state, "area_key"):
        return ("town", state.area_key)
    return None


def left(game, old, new):
    """A screen change: arriving in another area lets go of the last one's cycles (rate-limited)."""
    global collections, spent_ms
    if getattr(game, "area_gc", True) is False:
        return False
    here = _area_of(new)
    if here is None or here == _last.get("area"):
        return False
    first = "area" not in _last
    _last["area"] = here
    _last["n"] = _last.get("n", 0) + 1
    if first:
        _last["mb"] = _mem()
        return False
    m = _mem()
    if m is not None and _last.get("mb") is not None:
        if m < _last["mb"] + GROW_MB:
            return False
    elif _last["n"] < EVERY:
        return False
    t = time.perf_counter()
    gc.collect()
    spent_ms += int((time.perf_counter() - t) * 1000)
    collections += 1
    _last["n"] = 0
    _last["mb"] = _mem()
    return True
