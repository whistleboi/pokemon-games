"""Stow-on-Side Gym's cup ride (Galar 12-09, "Gym puzzles next"; Shield's a_t0501_g0202 / Sword's g0102: the same halls).

Three sloped courses, each between its two goal arches (the file's Goal_<n>_1 / Goal_<n>_2): in one you ride a spinning
teacup (Shield's own model, ob0025_00_teacup Allister's / ob0024_00_teacup Bea's - kanto_handoff/galar_rom_tools/swprop.py)
that keeps sliding downhill (north, the floor falls ~1.2 m a tile) while the arrows steer it; walls and posts stop it, the
hands / gloves on springs (PushBack_00 - 14, at the file's spots) fling it the way each faces (its turn: 0 back uphill, 180
on downhill, +-90 sideways), a few tiles. A Gym Trainer waits past each course's end (Bulbapedia, Stow-on-Side Stadium).
Room key "teacup": {"courses": [[x0, y0, x1, y1], ...], "hands": [[x, y, dx, dy], ...], "prop": live3d prop name,
"cups": [[x, y], ...] (the waiting cups at each course's top)}; walk_town.py calls tick() each frame, props() for the 3D."""
SLIDE = 11      # (frames between downhill tiles)
LAUNCH = 5      # (tiles a hand flings you)
STEP = 4        # (a slid tile's frames)
COOL = 24       # (frames after a fling before a hand can catch you again)
DOWN = (0, -1)


def _cfg(state):
    t = getattr(state, "teacup", None)
    return t if isinstance(t, dict) else None


def course(state, t=None):
    c = _cfg(state)
    if not c:
        return None
    x, y = t or state.player
    for i, (x0, y0, x1, y1) in enumerate(c.get("courses") or []):
        if x0 <= x <= x1 and y0 <= y <= y1:
            return i
    return None


def _free(state, q):
    return (0 <= q[0] < state.w and 0 <= q[1] < state.h and state.rows[q[1]][q[0]] == "." and q not in state.exits
            and q not in state._people() and q not in getattr(state, "barred", {}) and q not in state.doors)


def _move(state, d):
    q = (state.player[0] + d[0], state.player[1] + d[1])
    if not _free(state, q):
        return False
    state.anim_from, state.player = state.player, q
    state.anim = STEP
    state.walk_goal = None
    return True


def tick(state):
    """Each frame. True when the cup moved you this frame (the caller takes no other moves)."""
    c = _cfg(state)
    if not c or state._busy() or state.anim > 0:
        return False
    state._tc_cool = max(0, getattr(state, "_tc_cool", 0) - 1)
    fl = getattr(state, "_tc_launch", None)
    if fl:
        d, n = fl
        if n > 0 and _move(state, d):
            state._tc_launch = (d, n - 1)
            return True
        state._tc_launch, state._tc_cool = None, COOL
    if course(state) is None:
        state._tc_t = 0
        return False
    if not state._tc_cool:
        for hx, hy, dx, dy in c.get("hands") or []:
            if max(abs(state.player[0] - hx), abs(state.player[1] - hy)) <= 1:
                state._tc_launch = ((dx, dy), LAUNCH)
                state.flash(c.get("hit") or "A hand on a spring flung the cup!", 60)
                return tick(state) or True
    state._tc_t = getattr(state, "_tc_t", 0) + 1
    if state._tc_t >= SLIDE:
        state._tc_t = 0
        return _move(state, DOWN)
    return False


def props(state, sc, h):
    """[(prop, (x, y, z), flip)]: the cup under you on a course, the waiting cups at the others' tops."""
    c = _cfg(state)
    if not c:
        return []
    from src.dungeon import live3d
    p = live3d.prop(state.game, c.get("prop") or "gl_teacup_allister")
    if p is None:
        return []
    out = []
    mine = course(state)
    if mine is not None:
        if state.anim > 0 and getattr(state, "anim_from", None):   # (between two tiles: drawn on the way)
            k = state.anim / float(STEP)
            fx = state.player[0] + (state.anim_from[0] - state.player[0]) * min(1.0, k)
            fy = state.player[1] + (state.anim_from[1] - state.player[1]) * min(1.0, k)
        else:
            fx, fy = state.player
        out.append((p, (fx + 0.5, h(*state.player) - 0.15, sc.wz(fx, fy) + 0.5), False))
    for i, (cx, cy) in enumerate(c.get("cups") or []):
        if i != mine:
            out.append((p, (cx + 0.5, h(cx, cy), sc.wz(cx, cy) + 0.5), False))
    return out
