# Shared by the seamless world suites (hisui_seamless, galar_seamless; 12-18): walk up to an old seam with the trial on,
# wait for the next area to stream in, step over, and check it crossed with no screen. exec()'d by a suite's body, after
# harness_head.py (g, story). The suite sets REGION and calls cross(here, there).
import os
import time

from src.core import pace
from src.dungeon import live3d
from src.states.overworld import PlayState
from src.world import seamless

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def frame():
    s = g.current_state
    db = getattr(s, "dialogue_box", None)
    if db is not None and getattr(db, "visible", False):   # (someone talking on the way - Hop at the Wild Area's north: read on)
        db.advance()
    if getattr(s, "npc_active", False):   # (a town's own talk: a yes, or on)
        import pygame
        if getattr(s, "choice_active", False) and getattr(s, "yes_btn", None):
            s.yes_btn.callback()
        else:
            s.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
    t = time.perf_counter()
    pace.busy(True)   # (as Game.run: threads working ahead wait while a frame is worked out, then the loop sleeps out
    g.current_state.update()   #  its 60th of a second and they have the rest - src/core/pace.py)
    if not g.__dict__.pop("hold_draw", False):   # (as Game._frame: a seamless step's new place drawn from the next frame)
        g.current_state.draw()
    took = time.perf_counter() - t
    pace.busy(False)
    time.sleep(max(0.0, 1 / 60 - took))
    return took


def enter(area, last):
    story.current_area_key, story.last_area_key = area, last
    story.story_flags["visited_" + area] = True
    g.walk_town_pos = None
    g.change_state(PlayState(g))
    for _ in range(3):
        frame()
    return g.current_state


def _exits(st):
    if getattr(st, "run", None) is not None:
        fl = st.run.floor
        return fl.exits, (lambda x, y: fl.walkable(x, y))
    return st.exits, (lambda x, y: st._open((x, y)) if hasattr(st, "_open") else True)


def approach(st, there, back_n=4):
    ex, ok = _exits(st)
    pts = [p for p, k in ex.items() if k == there]
    for n in range(back_n, 0, -1):   # (a narrow way in: fewer steps up to it)
        for e in pts[len(pts) // 2:] + pts[:len(pts) // 2]:
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                back = [(e[0] - dx * i, e[1] - dy * i) for i in range(1, n + 1)]
                if all(ok(*b) and b not in ex for b in back):
                    return back[-1], (dx, dy)
    return None, None


def _steps(st, p, there):
    """Steps from p up to (not onto) the way in, as approach() found it."""
    ex, _ok = _exits(st)
    for n in range(1, 5):
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            if ex.get((p[0] + dx * n, p[1] + dy * n)) == there:
                return n
    return 1


def _place(st, p):
    if getattr(st, "run", None) is not None:
        st.run.player = list(p) if isinstance(st.run.player, list) else tuple(p)
    else:
        st.player = list(p) if isinstance(st.player, list) else tuple(p)


from src.states.overworld.dungeon import DungeonState as _DS_walk


def _step_aside(self, mover):   # (12-18, the walker flake: these walks time the seams, not battles - a wild Pokemon met on
    if mover in self.run.floor.movers:   # the way steps aside instead of starting one)
        self.run.remove(mover)


_DS_walk._meet_wild = _step_aside
_change0 = g.change_state


def _no_wild(new, *a, **k):   # (and one met any other way - a roamer on the way in, a step in the grass: no battle either)
    if type(new).__name__ == "WildBattleState":
        return None
    return _change0(new, *a, **k)


g.change_state = _no_wild


def _shoo():
    if getattr(g.current_state, "mode", None) == "CHOICE" and getattr(g.current_state, "encounter", None) is not None:
        _cs = g.current_state   # (a wild Pokemon on the map walked into you: off the map, on with the walk - not what's checked)
        if _cs.encounter in _cs.run.floor.movers:
            _cs.run.remove(_cs.encounter)
        _cs.encounter, _cs.mode = None, "MAP"


def cross(here, there, shots=None):
    """Walk from here over its seam into there with the trial on. Returns the worst frame (s) or None."""
    if "_ds_init0" in globals():   # (the checks' own memory trim on a route's start - harness_head - is not the game's: not timed)
        _DS_mem.__init__ = _ds_init0
    try:
        return _cross(here, there, shots)
    finally:
        if "_ds_init_mem" in globals() and not os.environ.get("CHECKS_NO_MEMTRIM"):
            _DS_mem.__init__ = _ds_init_mem


def _cross(here, there, shots=None):
    st = g.current_state
    p, d = approach(st, there)
    check(p is not None, "%s: a way into %s with open ground behind it" % (here, there))
    if p is None:
        return None
    dx, dy = d
    _place(st, p)
    for _ in range(max(0, _steps(st, p, there) - 1)):
        st.step(dx, dy)
        for _ in range(12):
            frame()
    n, worst = 0, 0.0
    while not seamless.ready(g, there) and n < 4000:
        _shoo()   # (12-18: a wild Pokemon meeting you on the way in held the walk, so nothing streamed)
        worst = max(worst, frame())
        time.sleep(0.004)
        n += 1
    check(seamless.ready(g, there), "%s streamed in while you walk: %d frames, worst %.3f s (%s %s)" % (there, n, worst,
          type(g.current_state).__name__, getattr(g.current_state, "mode", None)))
    sc = seamless._here(g.current_state)[0]
    frame()
    nk = seamless._key(seamless.scene_name(g, there), seamless._kind(g), g)
    check(any(x[0] is live3d._SCENES.get(nk) for x in sc.neighbours), "%s drawn beside %s" % (there, here))
    if shots:
        import pygame
        pygame.image.save(g.screen, shots % ("a_" + here.lower()))
    face = getattr(st, "facing", None)
    YAWS[:] = []
    _yaw()
    fr, seen, crossed0 = [], set(), seamless.STATS["crossed"]
    for _try in range(16):   # (on toward the way in till over it: someone talking takes a step now and then)
        t0 = time.perf_counter()
        _shoo()
        if _try == 8 and g.current_state is st and story.current_area_key != there:   # (someone walked into the way: back to the start)
            _place(st, p)
        if g.current_state is st:
            st.step(dx, dy)
        fr.append(time.perf_counter() - t0)
        for _ in range(20):
            _cs = g.current_state
            seen.add(type(_cs).__name__ + ("(seamless)" if getattr(_cs, "seamless", False) else ""))
            fr.append(frame())
            _yaw()
            if story.current_area_key == there and seamless._here(g.current_state):
                break
        if story.current_area_key == there:
            break
    if story.current_area_key != there:   # (why not: what the walker is doing, where you stand)
        _cs = g.current_state
        print("   (stuck: %s mode %s at %s, way in %s)" % (type(_cs).__name__, getattr(_cs, "mode", None),
              tuple(_cs.run.player) if getattr(_cs, "run", None) is not None else getattr(_cs, "player", None), p))
    check(story.current_area_key == there and ("AreaTransitionState(seamless)" in seen or seamless.STATS["crossed"] > crossed0),   # (a quick one
          "stepped over the old seam into %s (%s)" % (there, sorted(seen)))   #  is over within the frame)
    check(not getattr(g, "_fade_left", 0), "no fade (facing %s, was %s)" % (getattr(g.current_state, "facing", None), face))
    after = []   # (12-18, Jordan "cut pauses": the frames just past the seam count too - walking on into the new area)
    ws = g.current_state
    for i in range(AFTER):
        _shoo()
        if i % 12 == 0 and g.current_state is not None and hasattr(g.current_state, "step") and story.current_area_key == there:
            try:
                g.current_state.step(dx, dy)
            except Exception:
                pass
        after.append(frame())
        _yaw()
        if shots and i == 3:
            import pygame
            pygame.image.save(g.screen, shots % ("b_" + there.lower()))
    if g.current_state is not ws and story.current_area_key == there:   # (someone's eyes met yours a step in: not what's checked)
        g.current_state = ws
    worst = max(fr + after)
    CROSSINGS.append((here, there, worst))
    print("   (arrival %.2f s; worst frame at the crossing %.0f ms; a frame as you walk on %.0f ms)" % (max(fr), worst * 1000,
          sorted(after)[len(after) // 2] * 1000))
    check(worst < LIMIT, "%s -> %s: no frame over %.0f ms stepping over the seam and on (%.0f ms)" % (here, there, LIMIT * 1000, worst * 1000))
    return worst


AFTER = 36       # (frames timed past the seam)
YAWS = []        # (the view's yaw each frame of the last crossing: yaw_jump)


def _yaw():
    from src.world import third_cam
    s = g.current_state   # (only a view drawn: not the step's own state, nor the new one before its first picture)
    if getattr(s, "_dl_yaw" if hasattr(s, "run") else "_live_yaw", None) is None:
        return
    YAWS.append(third_cam.view_yaw(s))


def yaw_jump():
    """The biggest turn of the view from one frame to the next over the last crossing (degrees): the camera never pops."""
    return max([abs((b - a + 540) % 360 - 180) for a, b in zip(YAWS, YAWS[1:])] or [0.0])
CROSSINGS = []   # ((here, there, worst frame s)) for the report
LIMIT = 0.1    # (12-18, Jordan: "basically 0 as far as a player can tell": crossings now 20-25 ms typical, worst seen 83 ms over
#   eight runs, 290-1950 ms before; 0.1 s leaves room for a busy PC so the check is not flaky)
