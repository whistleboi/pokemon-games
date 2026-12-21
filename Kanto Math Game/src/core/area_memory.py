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


_HELD = []   # (Python's own thresholds, while its full collection is held back)


def hold_full(on):
    """The seamless world (12-18, Jordan "cut pauses"): Python's own full collection - 0.13 s at any frame, often the step over
    an old edge - held back while you walk it; it runs at a screen change instead (left), or standing still (settle)."""
    if on and not _HELD:
        t = gc.get_threshold()
        _HELD.append(t)
        gc.set_threshold(t[0], t[1], 10 ** 6)
    elif not on and _HELD:
        gc.set_threshold(*_HELD.pop())


def settle(game):
    """Standing still a moment in the seamless world: the full collection, if memory has grown a lot since the last one."""
    global collections, spent_ms
    if getattr(game, "area_gc", True) is False or not _HELD:
        return False
    m = _mem()
    if m is None or _last.get("mb") is None or m < _last["mb"] + 2 * GROW_MB:
        return False
    t = time.perf_counter()
    gc.collect()
    spent_ms += int((time.perf_counter() - t) * 1000)
    collections += 1
    _last["n"] = 0
    _last["mb"] = _mem()
    return True


def left(game, old, new):
    """A screen change: arriving in another area lets go of the last one's cycles (rate-limited)."""
    global collections, spent_ms
    if getattr(game, "area_gc", True) is False:
        return False
    here = _area_of(new)
    if getattr(new, "seamless", False):   # (the step over the edge itself, AreaTransitionState: no screen either)
        return False
    if getattr(game, "seamless_step", False):   # (12-18, Jordan "cut pauses": a step over a seamless world's old edge is no
        if here is not None and here != _last.get("area"):   # screen change - the collection waits for the next one, a
            _last["area"] = here                             # battle, a menu or a door, where a short pause doesn't show)
            _last["n"] = _last.get("n", 0) + 1
            _last["owed"] = True
        return False
    if here is None and _last.pop("owed", False):   # (owed from a seamless step: now, on the way into a screen)
        here = _last.get("area")
    elif here is None or here == _last.get("area"):
        return False
    first = "area" not in _last
    _last["area"] = here
    _last.pop("owed", None)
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
