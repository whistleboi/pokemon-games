# [REF: Systems - the Journal's way, worked out as you walk]
"""What the map screens' _guide_spot answers (dungeon.py, walk_town.py), worked out a few milliseconds a frame (12-17): the
same search and the same answer, but no stop while you walk. While it looks, the last answer stands.

_guide_spot itself still answers at once (the checks, a door gone through): whatever was being worked out is finished first."""
import time

import pygame

from src.world import think
from src.world.think import Job

EACH, FIRST, ASKED = 3.0, 10.0, 12.0   # (ms a frame: walking; at most, nothing found here yet; the guide arrow waited for)
_LAST, _WARM = None, set()
QUIET = 12   # (tiles from a seamless edge within which the search waits, unless asked)
CALM = 1.0   # (s after a seamless step the search keeps to EACH a frame)
REST = 400                            # (ms between one answer and the next look, while you walk on)
PRESS = 25.0                          # (ms at the press of the button itself, before the last answer is taken)


def _here(state):
    run = getattr(state, "run", None)
    if run is not None:
        return (state.area_key, run.index)
    return (state.area_key, getattr(state, "room", None), id(getattr(state, "town_map", None)))   # (the map too: a town that
    #  changes to another of its maps - Shamouti's storm breaking - left a search half done on the old one's rooms, 12-20)


def _key(state):
    """When this changes it's looked at again."""
    run = getattr(state, "run", None)
    at = (tuple(run.player), len(run.floor.movers)) if run is not None else tuple(state.player)
    return (_here(state), at, pygame.time.get_ticks() // 1000)


def _stamp(state):
    """An answer is for this mission and these flags."""
    story = state.game.story_manager
    return (getattr(story, "tracked_mission", None), len(story.story_flags), sum(1 for v in story.story_flags.values() if v))


def _run(state, ms):
    """The job at hand, or the next one if something changed, ms longer."""
    global _LAST
    d = state.__dict__
    job = d.get("_look_job")
    if job is not None and d["_look_here"] != _here(state):   # (through a door, up the stairs)
        job.stop()
        job = d["_look_job"] = None
    if job is None:
        key = _key(state)
        if d.get("_look_key") == key or (ms == EACH and pygame.time.get_ticks() - d.get("_look_at", -REST) < REST):
            return
        d["_look_key"], d["_look_here"], d["_look_stamp"] = key, _here(state), _stamp(state)
        if _LAST is not None:   # (a place you've left, its search never finished: it would keep that place in memory)
            _LAST.stop()
        job = d["_look_job"] = _LAST = Job(state._guide_spot)
    try:
        ready = job.run(ms)
    except Exception:
        d["_look_job"] = None
        raise
    if ready:
        d["_look_hit"] = (d["_look_here"], d["_look_stamp"], job.value)
    if job.done:
        d["_look_job"], d["_look_at"] = None, pygame.time.get_ticks()
        if _LAST is job:
            _LAST = None


def frame(state):
    """Once a frame."""
    d = state.__dict__
    if not _WARM:   # (the Journal's table of places read once, as the first map loads: 0.4 s)
        _WARM.add(1)
        from src.world import guide
        guide.place_groups(state.game, state.area_key)
    hit = d.get("_look_hit")
    from src.world import seamless
    if not d.get("_look_ask") and (seamless.edge_near(QUIET) or
                                   time.perf_counter() - float(state.game.__dict__.get("_seam_at", -9.0)) < CALM):
        return   # (12-19: near a seamless edge and just over one, no search unless the arrow's asked for - a frame's share
        #          ran 30-55 ms over on a busy machine, the rare slow step over a seam; the last answer stands meanwhile)
    if time.perf_counter() - float(state.game.__dict__.get("_seam_at", -9.0)) < CALM:   # (just over a seamless edge: its
        _run(state, ASKED if d.get("_look_ask") else EACH)                       #  small share, the frames there are full - 12-18)
        if d.get("_look_ask"):
            _answer(state)
        return
    _run(state, ASKED if d.get("_look_ask") else EACH if hit and hit[0] == _here(state) else think.spare(EACH, FIRST))
    if d.get("_look_ask"):
        _answer(state)


def spot(state):
    """The last answer, for this floor or room: (tile, label) or None."""
    hit = state.__dict__.get("_look_hit")
    return hit[2] if hit and hit[0] == _here(state) else None


def finish(state):
    """_guide_spot asked outright, by the game itself: no half-done search under it."""
    job = state.__dict__.get("_look_job")
    if job is None or think._JOB is job:
        return
    d = state.__dict__
    d["_look_job"] = None
    if d["_look_here"] != _here(state):   # (begun in another room, or on another of the town's maps, 12-20)
        job.stop()
        return
    job.run()
    d["_look_hit"], d["_look_at"] = (d["_look_here"], d["_look_stamp"], job.value), pygame.time.get_ticks()   # (kept: Q uses it)


def ask(state):
    """The guide arrow's button: off it goes with the way as it stands, or as soon as that's found."""
    _run(state, PRESS)
    if state.__dict__.get("_look_job") is None:
        _run(state, PRESS)
    state.__dict__["_look_ask"] = pygame.time.get_ticks() or 1
    _answer(state)


def _answer(state):
    d = state.__dict__
    hit, job = d.get("_look_hit"), d.get("_look_job")
    if hit and hit[0] == _here(state) and (hit[1] == _stamp(state) or job is None):
        d["_look_ask"] = d["_look_said"] = None
        from src.world import guide_arrow
        guide_arrow.send(state, hit[2])
    elif pygame.time.get_ticks() - d["_look_ask"] > 500 and d["_look_ask"] > 1 and hasattr(state, "flash") and not d.get("_look_said"):
        d["_look_said"] = True
        state.flash("Looking for the way...")
